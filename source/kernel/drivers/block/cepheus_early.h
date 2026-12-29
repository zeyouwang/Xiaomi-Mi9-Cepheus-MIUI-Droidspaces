/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef CEPHEUS_EARLY_H
#define CEPHEUS_EARLY_H

#include <linux/init.h>
#include <linux/kernel.h>
#include <linux/of.h>
#include "cepheus_input.h"

#define CEPHEUS_FSTAB "/firmware/android/fstab/"
#define CEPHEUS_NODE CEPHEUS_FSTAB "cepheusmods"
#define CEPHEUS_DISK "cepheus_store"
#define CEPHEUS_DM_MINOR 16
#define CEPHEUS_DM_DEV "/dev/block/dm-16"

static bool __init cepheus_equal(const struct device_node *np,
				 const char *key, const char *value)
{
	const char *p;
	int bytes;

	p = of_get_property(np, key, &bytes);
	return p && bytes > 0 && (size_t)bytes == strlen(value) + 1 &&
	       !memcmp(p, value, bytes);
}

/* This is the additional, intentionally dormant child in our compiled DT.
 * Never claim a different device, an existing mapper or a stock-only tree.
 * Do not depend on the mutable /chosen command line or on CPU model numbers.
 */
static bool __init cepheus_selected(void)
{
	struct device_node *mods, *vendor;
	u32 msm, version;
	bool ok;

	if (!IS_ENABLED(CONFIG_MACH_XIAOMI_CEPHEUS) || !of_root ||
	    of_property_read_u32_index(of_root, "qcom,msm-id", 0, &msm) ||
	    of_property_read_u32_index(of_root, "qcom,msm-id", 1, &version) ||
	    (version != 0x10000 && version != 0x20000))
		return false;
	if (!((msm == 339 && of_machine_is_compatible("qcom,sm8150")) ||
	      (msm == 361 && of_machine_is_compatible("qcom,sm8150p"))))
		return false;

	vendor = of_find_node_by_path(CEPHEUS_FSTAB "vendor");
	mods = of_find_node_by_path(CEPHEUS_NODE);
	ok = vendor && mods && of_device_is_available(vendor) &&
	     cepheus_equal(vendor, "compatible", "android,vendor") &&
	     cepheus_equal(vendor, "type", "ext4") &&
	     cepheus_equal(vendor, "fsmgr_flags", "wait,avb") &&
	     cepheus_equal(mods, "status", "disabled") &&
	     cepheus_equal(mods, "compatible", "android,cepheusmods") &&
	     cepheus_equal(mods, "dev", CEPHEUS_DM_DEV) &&
	     cepheus_equal(mods, "type", "ext4") &&
	     cepheus_equal(mods, "mnt_point", "/vendor/lib/modules") &&
	     cepheus_equal(mods, "mnt_flags", "ro,nosuid,nodev,noexec") &&
	     cepheus_equal(mods, "fsmgr_flags", "wait") &&
	     cepheus_equal(mods, "xiaomi,modules-sha256", CEPHEUS_VOLUME);
	of_node_put(mods);
	of_node_put(vendor);
	return ok;
}
#endif
