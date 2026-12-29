// SPDX-License-Identifier: GPL-2.0-only
/* Reserve a separate read-only mapper, leaving the system and vendor
 * slots free. Publish only the new fstab child after a successful export.
 * The production firmware, root mapping and SELinux policy are not edited.
 */
#define pr_fmt(fmt) "cepheus-map: " fmt
#include <linux/err.h>
#include <linux/init.h>
#include <linux/kernel.h>
#include <linux/of.h>
#include "dm.h"
#include "cepheus_early.h"

#define CEPHEUS_MAPPER_NAME "cepheusmods"
#define CEPHEUS_BLOCK "/dev/" CEPHEUS_DISK

/* OF retains this property past the init phase. Never use __initdata. */
static char cepheus_enabled[] = "okay";
static struct property cepheus_status = {
	.name = "status",
	.length = sizeof(cepheus_enabled),
	.value = cepheus_enabled,
};

static int __init cepheus_publish(void)
{
	struct device_node *mods;
	int ret;

	if (!cepheus_selected())
		return -ENODEV;
	mods = of_find_node_by_path(CEPHEUS_NODE);
	if (!mods)
		return -ENODEV;
	ret = of_update_property(mods, &cepheus_status);
	if (!ret && !of_device_is_available(mods))
		ret = -EINVAL;
	of_node_put(mods);
	return ret;
}

static int __init cepheus_map_init(void)
{
	struct mapped_device *md;
	struct dm_table *table, *prior;
	/* dm_table_add_target consumes and splits its parameter string. */
	char parameters[] = "1 " CEPHEUS_BLOCK " " CEPHEUS_BLOCK
		" 4096 4096 8192 8192 sha256 " CEPHEUS_MOD_ROOT " " CEPHEUS_MOD_SALT
		" 1 restart_on_corruption";
	int ret;

	BUILD_BUG_ON(sizeof(CEPHEUS_MOD_ROOT) != 65);
	BUILD_BUG_ON(sizeof(CEPHEUS_MOD_SALT) != 65);
	if (!cepheus_selected())
		return 0;
	if (!dm_get_dev_t(CEPHEUS_BLOCK))
		return -ENODEV;

	/* This allocates a new minor or fails. Never reuse a live device. */
	ret = dm_create(CEPHEUS_DM_MINOR, &md);
	if (ret)
		return ret;
	set_disk_ro(dm_disk(md), 1);
	ret = dm_table_create(&table, FMODE_READ, 1, md);
	if (ret)
		goto drop;

	dm_lock_md_type(md);
	ret = dm_table_add_target(table, "verity", 0, 65536, parameters);
	if (ret)
		goto failed;
	ret = dm_table_complete(table);
	if (ret)
		goto failed;
	ret = dm_suspend(md, 0);
	if (ret)
		goto failed;
	dm_set_md_type(md, dm_table_get_type(table));
	ret = dm_setup_md_queue(md, table);
	if (ret)
		goto failed;
	prior = dm_swap_table(md, table);
	if (IS_ERR(prior)) {
		ret = PTR_ERR(prior);
		goto failed;
	}
	/* The mapped device now owns the new table. */
	table = NULL;
	if (prior) {
		dm_table_destroy(prior);
		ret = -EBUSY;
		goto failed;
	}
	ret = dm_resume(md);
	if (ret)
		goto failed;
	if (get_capacity(dm_disk(md)) != 65536 || !get_disk_ro(dm_disk(md))) {
		ret = -EINVAL;
		goto failed;
	}
	ret = dm_ioctl_export(md, CEPHEUS_MAPPER_NAME, NULL);
	if (ret)
		goto failed;

	/* dm_ioctl_export owns a reference in the ioctl name index. */
	dm_unlock_md_type(md);
	dm_put(md);
	ret = cepheus_publish();
	if (ret) {
		pr_err("verified disk ready, mount not published (%d)\n", ret);
		return ret;
	}
	pr_info("dm-16 cepheusmods ready, ro=1 verity=sha256 sectors=65536\n");
	return 0;

failed:
	dm_unlock_md_type(md);
	if (table)
		dm_table_destroy(table);
drop:
	dm_put(md);
	dm_destroy(md);
	pr_err("target unavailable (%d)\n", ret);
	return ret;
}
late_initcall_sync(cepheus_map_init);
