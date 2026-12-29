// SPDX-License-Identifier: GPL-2.0-only
/* Record successful transitions of these specific vendor modules.
 * The notifier never requests an insertion or affects the return value.
 */
#define pr_fmt(fmt) "cepheus-events: " fmt
#include <linux/init.h>
#include <linux/kernel.h>
#include <linux/module.h>
#include <linux/notifier.h>
#include <linux/of.h>
#include "cepheus_early.h"
#include "cepheus_watch.h"

static int cepheus_notify(struct notifier_block *observer, unsigned long state,
		      void *arg)
{
	const struct module *mod = arg;

	if (!mod || !cepheus_watch(mod->name))
		return NOTIFY_DONE;
	if (state == MODULE_STATE_LIVE)
		pr_info("live %s\n", mod->name);
	else if (state == MODULE_STATE_GOING)
		pr_info("leaving %s\n", mod->name);
	return NOTIFY_DONE;
}

static struct notifier_block cepheus_notifier = {
	.notifier_call = cepheus_notify,
};

static int __init cepheus_trace_init(void)
{
	int result;

	if (!cepheus_selected())
		return 0;

	result = register_module_notifier(&cepheus_notifier);
	if (result)
		return result;
	pr_info("observer ready\n");
	return 0;
}
device_initcall(cepheus_trace_init);
