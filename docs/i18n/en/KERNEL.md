# Kernel configuration and build notes

[English home](../README.en.md) · [Documentation](INDEX.md)

These comparisons show which changes mattered on this `cepheus`. Use them to design your own tests. **Do not paste the tables into a defconfig.** An option can affect other options, structure layouts, module versions and Android compatibility checks.

## 59 options at four stages

| Column | Source |
| --- | --- |
| Stock | `/proc/config.gz` on MIUI `V12.5.6.0.RFACNXM`, matching the configuration embedded in that stock boot image |
| First build | First resolved `cepheus_defconfig` after Kconfig, built on a computer only |
| Trial 1 | Running configuration after the first physical temporary boot, byte-identical to the first candidate `.config` |
| Trial 2 | Running configuration after the second temporary boot, byte-identical to the final `.config`. Kernel identity was verified again after persistent deployment. |

`y` means built in, `m` a module, `n` explicitly disabled and `—` absent from the text. Stock omitted `QCA_CLD_WLAN` while the phone actually loaded `wlan`. Check external builds before treating a blank as lack of support. `SYSVIPC_COMPAT` and `SYSVIPC_SYSCTL` disappeared with their dependency in the second trial.

### Namespaces and system calls

| Option without `CONFIG_` | Stock | First build | Trial 1 | Trial 2 |
| --- | :---: | :---: | :---: | :---: |
| `NAMESPACES` | y | y | y | y |
| `PID_NS` | n | n | y | y |
| `IPC_NS` | — | — | y | y |
| `USER_NS` | n | n | y | y |
| `UTS_NS` | y | y | y | y |
| `NET_NS` | y | y | y | y |
| `POSIX_MQUEUE` | n | n | y | y |
| `SYSVIPC` | n | n | y | n |
| `SYSVIPC_COMPAT` | — | — | y | — |
| `SYSVIPC_SYSCTL` | — | — | y | — |
| `SECCOMP` | y | y | y | y |
| `SECCOMP_FILTER` | y | y | y | y |

### Control groups and resources

| Option without `CONFIG_` | Stock | First build | Trial 1 | Trial 2 |
| --- | :---: | :---: | :---: | :---: |
| `CGROUPS` | y | y | y | y |
| `CGROUP_PIDS` | n | n | y | y |
| `CGROUP_DEVICE` | n | n | y | y |
| `CGROUP_FREEZER` | y | y | y | y |
| `CGROUP_CPUACCT` | y | y | y | y |
| `CGROUP_NET_PRIO` | n | n | y | y |
| `CGROUP_BPF` | y | y | y | y |
| `CPUSETS` | y | y | y | y |
| `MEMCG` | y | y | y | y |
| `MEMCG_SWAP` | y | y | y | y |
| `CGROUP_SCHED` | y | y | y | y |
| `FAIR_GROUP_SCHED` | y | y | y | y |
| `CFS_BANDWIDTH` | — | — | — | — |
| `SCHED_WALT` | y | y | y | y |

### Storage and devices

| Option without `CONFIG_` | Stock | First build | Trial 1 | Trial 2 |
| --- | :---: | :---: | :---: | :---: |
| `BLK_DEV_LOOP` | y | y | y | y |
| `BLK_DEV_DM` | y | y | y | y |
| `DM_VERITY` | y | y | y | y |
| `EXT4_FS` | y | y | y | y |
| `OVERLAY_FS` | y | y | y | y |
| `TMPFS_XATTR` | y | y | y | y |
| `DEVTMPFS` | n | n | n | n |
| `EXFAT_FS` | — | — | m | m |
| `TRUSTY` | y | — | y | y |
| `SECURITY_SELINUX` | y | y | y | y |

### Networking and Docker

| Option without `CONFIG_` | Stock | First build | Trial 1 | Trial 2 |
| --- | :---: | :---: | :---: | :---: |
| `VETH` | y | y | y | y |
| `BRIDGE` | y | y | y | y |
| `BRIDGE_NETFILTER` | m | y | y | y |
| `NETFILTER_XT_MATCH_ADDRTYPE` | n | n | y | y |
| `NETFILTER_XT_MATCH_CONNTRACK` | y | y | y | y |
| `IP_NF_NAT` | y | y | y | y |
| `IP_NF_TARGET_MASQUERADE` | y | y | y | y |
| `NF_TABLES` | n | n | y | y |
| `IP6_NF_NAT` | n | n | y | y |
| `MACVLAN` | n | n | y | y |
| `VXLAN` | n | n | y | y |
| `TUN` | y | y | y | y |

### Modules, display and device readback

| Option without `CONFIG_` | Stock | First build | Trial 1 | Trial 2 |
| --- | :---: | :---: | :---: | :---: |
| `MODULES` | y | n | y | y |
| `MODVERSIONS` | y | — | y | y |
| `MODULE_UNLOAD` | y | — | y | y |
| `MODULE_FORCE_LOAD` | n | — | n | n |
| `MODULE_FORCE_UNLOAD` | n | — | n | n |
| `MODULE_SIG` | n | — | n | n |
| `QCA_CLD_WLAN` | — | y | m | m |
| `QCOM_KGSL` | y | y | y | y |
| `DRM_MSM` | y | y | y | y |
| `IKCONFIG` | y | y | y | y |
| `IKCONFIG_PROC` | y | y | y | y |

## Pin related inputs together

| Input | Our selection | Recheck on another phone |
| --- | --- | --- |
| Kernel | [kmou424, miui-r-base](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) `073dc077f092` | defconfig, panel, board interfaces, DTB/DTBO combinations and boot arguments |
| Wireless | [MiCode WLAN, vayu-r-oss](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) `31ccc834535a` | Platform build conditions, release, firmware requests, configuration and the phone’s own calibration data |
| Container reference | [Droidspaces v7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) `863eed3ccdef` | Run the matching CLI and record required and optional capabilities. |
| Toolchain | Ubuntu 22.04, Clang/LLD 14, GNU AArch64 and ARM cross-tools, DTC, libufdt, kmod, e2fsprogs | Host dependencies, build ID, merge scripts, patch order and independent rebuild |
| Android checks | Matching MIUI package and physical device manifests, Android 11 `android-11.0.0_r48` libvintf | Launch API, target FCM and complete system and vendor/ODM manifests |

### Resolve the configuration from source

The following **configuration example** assumes an existing Linux build environment. Work at the kernel source root in a new output directory to avoid old objects. This only resolves the baseline configuration. Building the complete port requires the rest of the project.

```bash
set -eu
out=$(mktemp -d)
export ARCH=arm64 SUBARCH=arm64
export CROSS_COMPILE=aarch64-linux-gnu-
export CROSS_COMPILE_ARM32=arm-linux-gnueabi-
export CROSS_COMPILE_COMPAT=arm-linux-gnueabi-
export CLANG_TRIPLE=aarch64-linux-gnu-
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 cepheus_defconfig
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 olddefconfig
printf 'Resolved configuration at %s/.config\n' "$out"
```

Rerun `olddefconfig` after each group of changes and compare outputs. If an option disappears, inspect `depends on` and `select` and confirm the implementation exists in this tree. The first build also required work on the old DTC, packaging scripts and model selection for embedded configuration. Keep the original tree and each stage’s differences separately so you can identify each change’s effects.

### Evaluate two non-GKI patches

The [Droidspaces configuration guide](https://www.droidspaces.org/docs/kernel-configuration.html) is a starting point. We examined two patches associated with 7.6.0.

- The `xt_qtaguid` fix targets `net/netfilter/xt_qtaguid.c`, absent from the chosen tree. We marked it inapplicable and left the implementation absent.
- Legacy Android cpusets use `noprefix`. Some clients expect `cpus` and others `cpuset.cpus`. We kept originals on the legacy hierarchy and added prefixed aliases per controller, cleaning them up on creation failure and removal. Tests included mounting, reading, unmounting and recreating them. Aliases only fix names. They cannot provide missing controllers.

The final build retained `DEVTMPFS=n`. With this release and its device node setup, the host experiment passed required Droidspaces checks. Optional features missing included devtmpfs, newer mount APIs, ID-mapped binds and CPU quotas. Do not copy this setting blindly. We did not test every resource limit.

## Why the driver volume requires two links

Embedding modules after the first build triggers another kernel link. The final kernel, matching modules and symbol table must still agree.

1. **Inventory the firmware.** Record the on-disk filename, internal name, requested name and trigger separately. For example, `qca_cld3_wlan.ko` becomes `wlan` after loading. Expand dependencies from stock scripts and indexes, including optional modules currently inactive.
2. **Build fully and check symbols.** Generate kernel and module exports with the real configuration. Match import names, providers and versions for each module. Both rounds exported 12,744 symbols, yet 8,656 version checksums changed. Names, counts or the kernel release string alone would miss this. `modules_prepare` alone cannot produce the complete version table required by MODVERSIONS. See [Kbuild’s module guide](https://docs.kernel.org/kbuild/modules.html).
3. **Assemble the filesystem.** Put 26 audio and 8 other modules in the read-only volume. Verify `modules.dep`, `modules.alias`, `modules.softdep` and `modules.load`, plus modes, owners and SELinux labels. Directory and label problems can block a load before symbol checks.
4. **Embed and relink.** Include the compressed volume, then compare exports and module files after linking. If interfaces or module contents changed, rebuild matching components. Finally repeat the check with an independent build.
5. **Work back from the packaged image.** Extract the kernel, four DTBs and ramdisk, then the volume inside the kernel. Check 8,192 data blocks, 65 hash tree blocks, 38 files and 3,243 import records. This demonstrates internal consistency of the custom volume. It provides no vendor signature.

For a local `.ko` on Linux, set `KO` to the module and `OUT` to the matching kernel output directory. The following checks only read files.

```bash
modinfo -F name "$KO"
modinfo -F vermagic "$KO"
modinfo -F depends "$KO"
modprobe --dump-modversions "$KO" | grep -w module_layout
awk '$2 == "module_layout" {print $1, $2, $3}' "$OUT/Module.symvers"
```

The last two lines are a quick screen. For empty output check `CONFIG_MODVERSIONS`, tool version and file provenance. A single symbol match still leaves all other imports and cross-module dependencies to check. See the [Debian kmod modprobe manual](https://manpages.debian.org/trixie/kmod/modprobe.8.en.html) for this read-only mode.

## Make the volume available before the first request

We added an initially disabled `/firmware/android/fstab/cepheusmods` node to each of four base trees without changing existing nodes or properties. We kept the factory DTBO. The locally generated DTBO had one entry and the factory package had 20. They are not interchangeable.

- At startup, check the platform against volume metadata. A read-only block device supplies data without loading modules.
- Create a separate read-only dm-verity mapping and check for collisions before exposing the mount entry. Mapping numbers are device-specific.
- Android early mount makes the volume available at `/vendor/lib/modules` with `ro,nosuid,nodev,noexec`. See [Android 11 fstab processing](https://android.googlesource.com/platform/system/core/+/refs/heads/android11-release/fs_mgr/fs_mgr_fstab.cpp) and [Magisk startup stages](https://topjohnwu.github.io/Magisk/guides.html) for the order.
- Record modules entering and leaving the live state. The recorder never inserts modules. Without the expected mapping the new mount stays unpublished. In the control this exposed incompatible old modules. Prepare an independent recovery route.

The final volume was about 5.17 MiB compressed and 32.25 MiB expanded, plus kernel and mapping overhead. Distinguish storage size, load memory declared by the ARM64 kernel and actual memory after boot. The size of `boot.img` covers only the first quantity.

## Read the four simulated traces

These strict retests used a fresh extraction of the final build and the same stock overlay. Serial timestamps from QEMU are meaningful only for ordering within a run.

| Base tree | Mount ready | Stock audio script | Lead | Audio / including exFAT |
| --- | ---: | ---: | ---: | ---: |
| SM8150P v1 | 14.04 s | 29.64 s | 15.60 s | 26 / 27 |
| SM8150 v1 | 14.65 s | 29.94 s | 15.29 s | 26 / 27 |
| SM8150P v2 | 14.21 s | 29.50 s | 15.29 s | 26 / 27 |
| SM8150 v2 | 14.49 s | 30.41 s | 15.92 s | 26 / 27 |

A separate dedicated loader issued 67 requests per board and left 34 distinct modules active in each case. It skipped the full MIUI trigger conditions. A phone sample had 29 active modules. These numbers count different things.

One earlier trace duplicated a first-read event. The strict check marked it as failed. We preserved the record and reran all four cases under the same conditions. Count mounts, per-module registration events and process exit codes before interpreting a duplicate line as a second module load.

## What an independent rebuild requires

These development notes alone lacked a reviewed patch series, toolchain lock information, board adaptation code, volume generation and verification tools, replaceable firmware inputs, boot packaging rules and an independent build guide. Cloning upstream and copying the table cannot recreate early mounting. See the current [RC1 source kit](SOURCE.md) and [build instructions](BUILD.md) for the materials now supplied.

Open work includes compiler warnings, differences in private MIUI scheduling interfaces, long-term amplifier and display regression tests, missing RTIC measurements and an untested physical recovery procedure.

---

Next · [Debian operating notes](DEBIAN.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
