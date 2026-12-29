/*
 * Copyright (c) 2013-2015,2017, The Linux Foundation. All rights reserved.
 *
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License version 2 and
 * only version 2 as published by the Free Software Foundation.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 */

#define pr_fmt(fmt) "cpu-boost: " fmt

#include <linux/kernel.h>
#include <linux/init.h>
#include <linux/cpufreq.h>
#include <linux/cpu.h>
#include <linux/sched.h>
#include <linux/moduleparam.h>
#include <linux/slab.h>
#include <linux/input.h>
#include <linux/time.h>

struct cpu_sync {
	int cpu;
	unsigned int input_boost_min;
	unsigned int input_boost_freq;
	unsigned int powerkey_input_boost_freq;
};

static DEFINE_PER_CPU(struct cpu_sync, sync_info);
static struct workqueue_struct *cpu_boost_wq;

static struct work_struct input_boost_work;

static bool input_boost_enabled;
static bool powerkey_input_boost_enabled;
static struct work_struct powerkey_input_boost_work;
static DEFINE_SPINLOCK(input_boost_lock);

static unsigned int input_boost_ms = 40;
module_param(input_boost_ms, uint, 0644);

static unsigned int powerkey_input_boost_ms = 400;
module_param(powerkey_input_boost_ms, uint, 0644);

static unsigned int sched_boost_on_input;
module_param(sched_boost_on_input, uint, 0644);

static bool sched_boost_on_powerkey_input = true;
module_param(sched_boost_on_powerkey_input, bool, 0644);

static bool sched_boost_active;

static struct delayed_work input_boost_rem;
static u64 last_input_time;
#define MIN_INPUT_INTERVAL (150 * USEC_PER_MSEC)

/* MIUI power key and ordinary input have independent per-CPU requests.
 * Neither set of frequencies is active until userspace configures it.
 */
static int set_input_boost_freq(const char *buf, const struct kernel_param *kp)
{
	bool power = kp->arg == &powerkey_input_boost_enabled;
	unsigned int freqs[NR_CPUS], cpu, val;
	unsigned long flags;
	char *copy, *cursor, *pair, *sep;
	bool enabled = false;
	int ret = -EINVAL;

	copy = kstrdup(buf, GFP_KERNEL);
	if (!copy)
		return -ENOMEM;
	cursor = strim(copy);
	if (!*cursor)
		goto done;
	if (!strchr(cursor, ':')) {
		if (kstrtouint(cursor, 10, &val))
			goto done;
		for_each_possible_cpu(cpu)
			freqs[cpu] = val;
	} else {
		/* Keep unspecified CPUs unchanged. Parse all pairs before commit. */
		for_each_possible_cpu(cpu) {
			struct cpu_sync *s = &per_cpu(sync_info, cpu);

			freqs[cpu] = power ? s->powerkey_input_boost_freq :
					    s->input_boost_freq;
		}
		while ((pair = strsep(&cursor, " \t")) != NULL) {
			if (!*pair)
				continue;
			sep = strchr(pair, ':');
			if (!sep)
				goto done;
			*sep++ = '\0';
			if (kstrtouint(pair, 10, &cpu) || cpu >= nr_cpu_ids ||
			    !cpu_possible(cpu) || kstrtouint(sep, 10, &val))
				goto done;
			freqs[cpu] = val;
		}
	}

	spin_lock_irqsave(&input_boost_lock, flags);
	for_each_possible_cpu(cpu) {
		struct cpu_sync *s = &per_cpu(sync_info, cpu);

		if (power)
			s->powerkey_input_boost_freq = freqs[cpu];
		else
			s->input_boost_freq = freqs[cpu];
		enabled |= freqs[cpu] != 0;
	}
	if (power)
		powerkey_input_boost_enabled = enabled;
	else
		input_boost_enabled = enabled;
	spin_unlock_irqrestore(&input_boost_lock, flags);
	ret = 0;
done:
	kfree(copy);
	return ret;
}

static int get_input_boost_freq(char *buf, const struct kernel_param *kp)
{
	bool power = kp->arg == &powerkey_input_boost_enabled;
	unsigned int cpu, cnt = 0;

	for_each_possible_cpu(cpu) {
		struct cpu_sync *s = &per_cpu(sync_info, cpu);
		unsigned int freq = power ? s->powerkey_input_boost_freq :
					    s->input_boost_freq;

		cnt += scnprintf(buf + cnt, PAGE_SIZE - cnt, "%u:%u ", cpu, freq);
	}
	return cnt + scnprintf(buf + cnt, PAGE_SIZE - cnt, "\n");
}

static const struct kernel_param_ops param_ops_input_boost_freq = {
	.set = set_input_boost_freq,
	.get = get_input_boost_freq,
};
module_param_cb(input_boost_freq, &param_ops_input_boost_freq, NULL, 0644);
module_param_cb(powerkey_input_boost_freq, &param_ops_input_boost_freq,
		&powerkey_input_boost_enabled, 0644);

/*
 * The CPUFREQ_ADJUST notifier is used to override the current policy min to
 * make sure policy min >= boost_min. The cpufreq framework then does the job
 * of enforcing the new policy.
 */
static int boost_adjust_notify(struct notifier_block *nb, unsigned long val,
				void *data)
{
	struct cpufreq_policy *policy = data;
	unsigned int cpu = policy->cpu;
	struct cpu_sync *s = &per_cpu(sync_info, cpu);
	unsigned int ib_min = READ_ONCE(s->input_boost_min);

	switch (val) {
	case CPUFREQ_ADJUST:
		if (!ib_min)
			break;

		pr_debug("CPU%u policy min before boost: %u kHz\n",
			 cpu, policy->min);
		pr_debug("CPU%u boost min: %u kHz\n", cpu, ib_min);

		cpufreq_verify_within_limits(policy, ib_min, UINT_MAX);

		pr_debug("CPU%u policy min after boost: %u kHz\n",
			 cpu, policy->min);
		break;
	}

	return NOTIFY_OK;
}

static struct notifier_block boost_adjust_nb = {
	.notifier_call = boost_adjust_notify,
};

static void update_policy_online(void)
{
	unsigned int i;

	/* Re-evaluate policy to trigger adjust notifier for online CPUs */
	get_online_cpus();
	for_each_online_cpu(i) {
		pr_debug("Updating policy for CPU%d\n", i);
		cpufreq_update_policy(i);
	}
	put_online_cpus();
}

static void do_input_boost_rem(struct work_struct *work)
{
	unsigned int i, ret;
	struct cpu_sync *i_sync_info;

	/* Reset the input_boost_min for all CPUs in the system */
	pr_debug("Resetting input boost min for all CPUs\n");
	for_each_possible_cpu(i) {
		i_sync_info = &per_cpu(sync_info, i);
		WRITE_ONCE(i_sync_info->input_boost_min, 0);
	}

	/* Update policies for all online CPUs */
	update_policy_online();

	if (sched_boost_active) {
		ret = sched_set_boost(0);
		if (ret)
			pr_err("cpu-boost: sched boost disable failed\n");
		sched_boost_active = false;
	}
}

static void do_input_boost(struct work_struct *work)
{
	bool power = work == &powerkey_input_boost_work;
	unsigned int i, ret, duration, mode;
	struct cpu_sync *i_sync_info;
	unsigned long flags;

	duration = power ? READ_ONCE(powerkey_input_boost_ms) :
			   READ_ONCE(input_boost_ms);
	mode = power ? READ_ONCE(sched_boost_on_powerkey_input) :
		       READ_ONCE(sched_boost_on_input);

	cancel_delayed_work_sync(&input_boost_rem);
	if (sched_boost_active) {
		sched_set_boost(0);
		sched_boost_active = false;
	}

	spin_lock_irqsave(&input_boost_lock, flags);
	for_each_possible_cpu(i) {
		i_sync_info = &per_cpu(sync_info, i);
		WRITE_ONCE(i_sync_info->input_boost_min,
			   power ? i_sync_info->powerkey_input_boost_freq :
				   i_sync_info->input_boost_freq);
	}
	spin_unlock_irqrestore(&input_boost_lock, flags);

	/* Update policies for all online CPUs */
	update_policy_online();

	/* Enable scheduler boost to migrate tasks to big cluster */
	if (mode) {
		ret = sched_set_boost(mode);
		if (ret)
			pr_err("cpu-boost: sched boost enable failed\n");
		else
			sched_boost_active = true;
	}

	queue_delayed_work(cpu_boost_wq, &input_boost_rem,
					msecs_to_jiffies(duration));
}

static void cpuboost_input_event(struct input_handle *handle,
		unsigned int type, unsigned int code, int value)
{
	struct work_struct *request;
	unsigned long flags;
	u64 now;

	spin_lock_irqsave(&input_boost_lock, flags);
	if (type == EV_KEY && code == KEY_POWER && powerkey_input_boost_enabled) {
		if (value != 1)
			goto out;
		request = &powerkey_input_boost_work;
	} else if (input_boost_enabled) {
		request = &input_boost_work;
	} else {
		goto out;
	}
	now = ktime_to_us(ktime_get());
	if (now - last_input_time >= MIN_INPUT_INTERVAL &&
	    queue_work(cpu_boost_wq, request))
		last_input_time = now;
out:
	spin_unlock_irqrestore(&input_boost_lock, flags);
}

static int cpuboost_input_connect(struct input_handler *handler,
		struct input_dev *dev, const struct input_device_id *id)
{
	struct input_handle *handle;
	int error;

	handle = kzalloc(sizeof(struct input_handle), GFP_KERNEL);
	if (!handle)
		return -ENOMEM;

	handle->dev = dev;
	handle->handler = handler;
	handle->name = "cpufreq";

	error = input_register_handle(handle);
	if (error)
		goto err2;

	error = input_open_device(handle);
	if (error)
		goto err1;

	return 0;
err1:
	input_unregister_handle(handle);
err2:
	kfree(handle);
	return error;
}

static void cpuboost_input_disconnect(struct input_handle *handle)
{
	input_close_device(handle);
	input_unregister_handle(handle);
	kfree(handle);
}

static const struct input_device_id cpuboost_ids[] = {
	/* multi-touch touchscreen */
	{
		.flags = INPUT_DEVICE_ID_MATCH_EVBIT |
			INPUT_DEVICE_ID_MATCH_ABSBIT,
		.evbit = { BIT_MASK(EV_ABS) },
		.absbit = { [BIT_WORD(ABS_MT_POSITION_X)] =
			BIT_MASK(ABS_MT_POSITION_X) |
			BIT_MASK(ABS_MT_POSITION_Y) },
	},
	/* touchpad */
	{
		.flags = INPUT_DEVICE_ID_MATCH_KEYBIT |
			INPUT_DEVICE_ID_MATCH_ABSBIT,
		.keybit = { [BIT_WORD(BTN_TOUCH)] = BIT_MASK(BTN_TOUCH) },
		.absbit = { [BIT_WORD(ABS_X)] =
			BIT_MASK(ABS_X) | BIT_MASK(ABS_Y) },
	},
	/* Keypad */
	{
		.flags = INPUT_DEVICE_ID_MATCH_EVBIT,
		.evbit = { BIT_MASK(EV_KEY) },
	},
	{ },
};

static struct input_handler cpuboost_input_handler = {
	.event          = cpuboost_input_event,
	.connect        = cpuboost_input_connect,
	.disconnect     = cpuboost_input_disconnect,
	.name           = "cpu-boost",
	.id_table       = cpuboost_ids,
};

static int cpu_boost_init(void)
{
	int cpu, ret;
	struct cpu_sync *s;

	cpu_boost_wq = alloc_ordered_workqueue("cpuboost_wq", WQ_HIGHPRI);
	if (!cpu_boost_wq)
		return -EFAULT;

	INIT_WORK(&input_boost_work, do_input_boost);
	INIT_WORK(&powerkey_input_boost_work, do_input_boost);
	INIT_DELAYED_WORK(&input_boost_rem, do_input_boost_rem);

	for_each_possible_cpu(cpu) {
		s = &per_cpu(sync_info, cpu);
		s->cpu = cpu;
	}
	ret = cpufreq_register_notifier(&boost_adjust_nb, CPUFREQ_POLICY_NOTIFIER);
	if (ret)
		goto destroy;

	ret = input_register_handler(&cpuboost_input_handler);
	if (!ret)
		return 0;
	cpufreq_unregister_notifier(&boost_adjust_nb, CPUFREQ_POLICY_NOTIFIER);
destroy:
	destroy_workqueue(cpu_boost_wq);
	return ret;
}
late_initcall(cpu_boost_init);
