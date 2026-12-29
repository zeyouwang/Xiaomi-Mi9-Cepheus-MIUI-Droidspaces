// SPDX-License-Identifier: GPL-2.0-only
/* Xiaomi audio event queue. Keep the public packet size, class and device
 * name. Nothing is persisted. Userspace transfers complete packets only.
 */
#include <linux/module.h>
#include <linux/cdev.h>
#include <linux/fs.h>
#include <linux/device.h>
#include <linux/mutex.h>
#include <linux/poll.h>
#include <linux/uaccess.h>
#include <linux/vmalloc.h>
#include "xlogchar.h"

static struct xlogchar_dev queue;
static struct cdev xlog_cdev;
static dev_t xlog_devno;

static ssize_t xlogchar_read(struct file *file, char __user *buf,
			     size_t count, loff_t *off)
{
	size_t len;
	int ret;

	if (count > XLOGBUF_SIZE || count % XLOGPKG_SIZE)
		return -EBADMSG;
	if (!count)
		return 0;
	for (;;) {
		ret = mutex_lock_interruptible(&queue.xlog_mutex);
		if (ret)
			return ret;
		if (XLOGBUF_SIZE - queue.free_size >= count)
			break;
		mutex_unlock(&queue.xlog_mutex);
		if (file->f_flags & O_NONBLOCK)
			return -EAGAIN;
		ret = wait_event_interruptible(queue.wait_q,
			XLOGBUF_SIZE - READ_ONCE(queue.free_size) >= count);
		if (ret)
			return ret;
	}
	len = min(count, XLOGBUF_SIZE - queue.readindex);
	if (copy_to_user(buf, queue.buf + queue.readindex, len) ||
	    (count > len && copy_to_user(buf + len, queue.buf, count - len))) {
		mutex_unlock(&queue.xlog_mutex);
		return -EFAULT;
	}
	queue.readindex = (queue.readindex + count) % XLOGBUF_SIZE;
	WRITE_ONCE(queue.free_size, queue.free_size + count);
	mutex_unlock(&queue.xlog_mutex);
	wake_up_interruptible(&queue.wait_q);
	return count;
}

static ssize_t xlogchar_write(struct file *file, const char __user *buf,
			      size_t count, loff_t *off)
{
	size_t len;
	int ret;

	if (count > XLOGBUF_SIZE || count % XLOGPKG_SIZE)
		return -EBADMSG;
	if (!count)
		return 0;
	ret = mutex_lock_interruptible(&queue.xlog_mutex);
	if (ret)
		return ret;
	if (queue.free_size < count) {
		mutex_unlock(&queue.xlog_mutex);
		return -EIO;
	}
	len = min(count, XLOGBUF_SIZE - queue.writeindex);
	if (copy_from_user(queue.buf + queue.writeindex, buf, len) ||
	    (count > len && copy_from_user(queue.buf, buf + len, count - len))) {
		mutex_unlock(&queue.xlog_mutex);
		return -EFAULT;
	}
	queue.writeindex = (queue.writeindex + count) % XLOGBUF_SIZE;
	WRITE_ONCE(queue.free_size, queue.free_size - count);
	mutex_unlock(&queue.xlog_mutex);
	wake_up_interruptible(&queue.wait_q);
	return count;
}

static unsigned int xlogchar_poll(struct file *file, poll_table *wait)
{
	size_t free_bytes;
	unsigned int mask = 0;

	poll_wait(file, &queue.wait_q, wait);
	free_bytes = READ_ONCE(queue.free_size);
	if (free_bytes >= XLOGPKG_SIZE)
		mask |= POLLOUT | POLLWRNORM;
	if (XLOGBUF_SIZE - free_bytes >= XLOGPKG_SIZE)
		mask |= POLLIN | POLLRDNORM;
	return mask;
}

static const struct file_operations xlogchar_ops = {
	.owner = THIS_MODULE,
	.read = xlogchar_read,
	.write = xlogchar_write,
	.poll = xlogchar_poll,
	.llseek = no_llseek,
};

static int __init xlogchar_init(void)
{
	int ret;

	mutex_init(&queue.xlog_mutex);
	init_waitqueue_head(&queue.wait_q);
	queue.buf = vzalloc(XLOGBUF_SIZE);
	if (!queue.buf)
		return -ENOMEM;
	queue.free_size = XLOGBUF_SIZE;
	ret = alloc_chrdev_region(&xlog_devno, 0, 1, "xlog");
	if (ret)
		goto free_buf;
	queue.xlogchar_class = class_create(THIS_MODULE, "xlog");
	if (IS_ERR(queue.xlogchar_class)) {
		ret = PTR_ERR(queue.xlogchar_class);
		goto unregister;
	}
	cdev_init(&xlog_cdev, &xlogchar_ops);
	xlog_cdev.owner = THIS_MODULE;
	ret = cdev_add(&xlog_cdev, xlog_devno, 1);
	if (ret)
		goto destroy_class;
	queue.xlog_dev = device_create(queue.xlogchar_class, NULL,
					xlog_devno, NULL, "xlog");
	if (!IS_ERR(queue.xlog_dev))
		return 0;
	ret = PTR_ERR(queue.xlog_dev);
	cdev_del(&xlog_cdev);
destroy_class:
	class_destroy(queue.xlogchar_class);
unregister:
	unregister_chrdev_region(xlog_devno, 1);
free_buf:
	vfree(queue.buf);
	return ret;
}

static void __exit xlogchar_exit(void)
{
	device_destroy(queue.xlogchar_class, xlog_devno);
	cdev_del(&xlog_cdev);
	class_destroy(queue.xlogchar_class);
	unregister_chrdev_region(xlog_devno, 1);
	vfree(queue.buf);
}

device_initcall(xlogchar_init);
module_exit(xlogchar_exit);
MODULE_DESCRIPTION("MIUI audio message queue");
MODULE_LICENSE("GPL v2");
