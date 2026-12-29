# Debian and Docker alongside MIUI on a Xiaomi Mi 9

[English home](../README.en.md) · [Documentation](INDEX.md)

A Mi 9 with 6 GB of RAM still boots into MIUI for everyday use. Open AVNC on the phone to return to the Chinese XFCE desktop. From a computer on home Wi-Fi, use SSH to write code and run services. Debian stays up after the viewer disconnects. Compatible OpenGL applications can use the Adreno 640.

Most of the work came before Debian could start. The factory kernel lacked PID and IPC namespaces. Changing kernels broke compatibility with the factory drivers. After the drivers loaded, Android still displayed an internal device problem at boot. **Keeping POSIX message queues and IPC namespaces while disabling System V IPC** satisfied both this phone’s MIUI compatibility matrix and the Linux applications we tested.

> **Scope** — These are engineering notes from the development phone. RC1 has separate [sources and patches](SOURCE.md), [installation instructions](MAGISK.md) and [test results](STATUS.md). If your container already starts, skip to the [Debian notes](DEBIAN.md).

| Item | Environment |
| --- | --- |
| Phone | Standard Mi 9, `cepheus`, Snapdragon 855 / SM8150, Adreno 640, 6 GB RAM |
| Android | Mainland China MIUI `V12.5.6.0.RFACNXM`, Android 11, unlocked bootloader, Magisk 31.1, SELinux Enforcing |
| Kernel | Stock `4.14.180-perf-gb24d113`, then a custom build of `4.14.190-perf` with a personal suffix, ARM64, non-GKI |
| Linux | Droidspaces 7.6.0, one Debian 13.8 ARM64 container, systemd 257.13, 8 GiB sparse ext4 image |
| Programs tested | XFCE 4.20, TigerVNC 1.15, OpenSSH, OpenJDK 21, Docker 26.1.5, HardInfo 2, Fastfetch |
| Dates | December 27–29, 2026, Beijing time. One phone, several rounds of host tests, two temporary boots and one persistent `boot` write. |

## Where to begin

- **Reusing an old phone** — [Decide whether the kernel needs replacing](#preflight). Existing tools may cover command-line work.
- **Porting a kernel** — Read about [early drivers](#drivers) and the [startup warning](#vintf). The sequence matters more for another port than the final configuration alone.
- **Already running a container** — Check [services, desktop and graphics](#userspace), then review [the acceptance results](#verification).

### What runs where

```mermaid
flowchart TD
    K["One shared ARM64 Linux 4.14 kernel"] --> A["MIUI 12.5 / Android 11"]
    K --> M["Read-only volume of matching modules"]
    M --> I["MIUI init loads drivers at the original times"]
    A --> D["Magisk starts the Droidspaces backend"]
    D --> C["Debian 13 ARM64 container · systemd PID 1"]
    C --> T["XFCE + TigerVNC"]
    C --> S["OpenSSH"]
    C --> J["Java 21 / Docker"]
    V["AVNC on the phone"] -->|"Container network"| T
    P["Computer"] -->|"Home Wi-Fi / SSH"| S
    S -->|"Local port forwarding"| T
    T --> G["OpenGL applications reach Adreno 640 through Zink and Turnip"]
```

Android and Debian share the kernel. MIUI still owns the display, calls and everyday applications at boot. Droidspaces sets up the process, mount and network environment for Debian. WSL 2 on the computer builds the kernel and QEMU runs controlled comparisons. Both can be off in everyday use.

<a id="preflight"></a>

## 1. Decide whether the kernel needs replacing

We wanted to keep MIUI while gaining package management, SSH, Java and sometimes Docker. Each one requires different kernel features.

| Goal | Try first | What determines the next step |
| --- | --- | --- |
| Command-line tools, scripts, small services | Termux or a chroot where you already have the necessary privileges | Does the application need an independent PID 1, mounts or network? |
| Full distribution, systemd, independent services | Check the existing kernel with Droidspaces and try compatible ARM64 userspace | Separate missing build options, runtime permissions and container settings. |
| Docker inside the container | Test cgroups, overlay2, bridge networking and published ports | A `docker` command or running daemon alone cannot demonstrate that a workload works. |
| Direct Linux access to radio or camera hardware | Investigate drivers, firmware, Android HAL and device permissions | Changing the rootfs leaves the host kernel drivers in place. |

### The first read-only checks

Run these in an authorized Android terminal, or enter `adb shell` from the computer. Some files require root. Distinguish a permission error from a missing feature. None of these commands modifies a partition.

```sh
getprop ro.product.device
getprop ro.build.version.incremental
uname -r
su -c 'ls -1 /proc/1/ns'
su -c 'cat /proc/cgroups'
su -c 'grep -E "cgroup| /data " /proc/mounts'
su -c 'cat /proc/modules | cut -d " " -f1'
su -c 'zcat /proc/config.gz' | grep -E '^(# )?CONFIG_(NAMESPACES|PID_NS|IPC_NS|SYSVIPC|POSIX_MQUEUE|USER_NS|VETH|OVERLAY_FS|MODULES|MODVERSIONS)(=| )'
```

If `/proc/config.gz` is unavailable, find a configuration matching the running build or check the embedded one in your own boot image. Record absent options separately from explicit `# CONFIG_… is not set` lines.

Magisk already provided root, yet `/proc/1/ns` listed only `cgroup`, `mnt`, `net` and `uts`. The stock build explicitly disabled `PID_NS`, `SYSVIPC` and `POSIX_MQUEUE` and omitted `IPC_NS`. Changing root managers would leave those options unchanged. Stock already had `VETH`, `BRIDGE`, `OVERLAY_FS` and `UTS_NS`.

**We built a kernel because** independent systemd and nested Docker mattered to us and this firmware lacked essential features. If your phone passes the [Droidspaces kernel checks](https://www.droidspaces.org/docs/kernel-configuration.html) and runs your actual workload, you can skip the kernel work below.

## 2. Verify the build before adding container features

We could not find public source and a symbol version table matching this mainland Android 11 build exactly. Our starting point was a [pinned kmou424 SM8150 commit](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098), using Ubuntu 22.04 in WSL 2, Clang 14, LLD 14 and an ARM64 cross-toolchain. We built `cepheus_defconfig` first to record differences from stock separately from container changes.

Three findings changed our approach.

1. **A close reference can yield a very different build.** Only 7 options differed between the reference stock configuration and this phone. The resolved build differed by 230, counting the union of keys including omissions. Initial compatibility work reduced that to 92. This was an intermediate state before adding container features.
2. **The kernel can report the wrong configuration.** The source tree selected a different phone’s reference configuration for `cepheus`. We changed the embedded configuration to this build’s `KCONFIG_CONFIG`, extracted it from the result and compared it byte for byte with the output `.config`. That gave us reliable evidence for identifying the kernel on the phone.
3. **Overlay success can hide missing hardware descriptions.** The first build merged the factory overlay but lacked a Trusty node and a 1 MiB XBL reservation. Once restored, four intermediate base trees matched stock byte for byte. The final version added a module volume mount descriptor, so the exact match applies to the intermediate trees only.

Other fixes covered a duplicate `yylloc` definition in the old DTC, Python 3 packaging and a SELinux state object landing at the edge of the BSS zeroing range after switching linkers. Link-time assertions and a symbol-range review checked the last fix. We wanted to know what the running system actually read from the build.

<a id="drivers"></a>

## 3. Why we kept loadable drivers after ruling out the stock modules

Stock had 29 active modules after startup and 34 files on disk. With `CONFIG_MODVERSIONS` enabled, all 34 old modules had a different `module_layout` version from the candidate kernel. Restoring the old release string would not align those interfaces. The [Kbuild documentation](https://docs.kernel.org/kbuild/modules.html) explains symbol version tables.

Timing mattered just as much. We traced the requests in the actual firmware.

| MIUI trigger | What happens | Constraint |
| --- | --- | --- |
| `early-init` | 23 audio requests, 22 distinct names, 26 modules including dependencies | Have the whole set accessible before the first request. |
| `post-fs` | Loads exFAT | A replacement that waits for ordinary user storage arrives too late. |
| USB controller property becomes ready | Requests `qca_cld3_wlan.ko`, named `wlan` at runtime | Keep it modular and let MIUI choose the time. |
| Network property changes | RMNET modules can unload and reload | Testing only the first load misses this path. |

Building drivers into the kernel changed initialization timing. Per-file Magisk overlays ran into access denials under the stock policy and ordinary module mounts arrived after the first audio requests. The [Mi 9 Pro 5G crux notes in Chinese](https://github.com/Zihao-Wu/android_kernel_xiaomi_crux/blob/v3.1.1/crux-droidspaces/README.md) helped us keep WLAN modular and verify the actual running kernel after a trial boot. That phone’s Wi-Fi fix handled just one module.

### Supply matching files on MIUI’s original schedule

We built the kernel and modules with the same final configuration, then packed **34 modules and 4 indexes** into a read-only ext4 volume. The kernel carries the compressed volume and sets up a separate read-only mapping with integrity verification. Only after checking the device tree, data and mapping does Android’s early mount logic make the volume visible at `/vendor/lib/modules`. MIUI keeps its existing init and loader.

This takes kernel, device tree and packaging changes. Copying files onto a phone cannot reproduce the mechanism. The original vendor partition stays intact and the mounted directory shows the new modules at runtime. A failed mount can expose incompatible old drivers. **Automatic recovery is not guaranteed.**

We selected [MiCode WLAN sources](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) and retained `CONFIG_QCA_CLD_WLAN=m`. The branch originated on another phone but its `5.2.022.3Y` release matched the reference. We checked 429 imports and configuration search paths, then exercised Wi-Fi, SSH and package downloads. Calibration data and hardware addresses came from the phone itself.

Maintain separate checks for whether a module can load and when it becomes available. For the former inspect symbol versions, dependencies, aliases and permissions. For the latter work backwards from the first request.

## 4. Narrow the problem on the computer and reserve hardware questions for the phone

We used two ARM64 QEMU experiments and added failure controls.

| Experiment | Method | What we could assess |
| --- | --- | --- |
| Early MIUI boot | Same-version init, vendor and policy with four device trees and blank user data. Kept stock and Magisk controls. | Volume visibility, audio requests and exFAT. Every group stopped waiting for Keymaster. |
| Linux workload | Official Droidspaces ARM64 CLI running Debian, desktop, Java, SSH and nested Docker | PID 1, services, persistent volumes and dependence on disabled system calls |
| Failure controls | Reuse mismatched modules or leave the new mount conditions unmet | Whether checks detect failures. With the old drivers all 23 audio requests reported version errors. |

In the final four early-boot retests, the mount was ready about **15.3–15.9 simulated seconds** before audio loading. All four loaded 26 audio modules and exFAT. QEMU lacks this phone’s security hardware, so we could not validate user data unlock, the MIUI desktop, radio operation or power use here. The ordering held, but the exact time gap on hardware remains unknown.

### What we learned about RTIC

The factory and working Magisk images both had corresponding Qualcomm RTIC records. We lacked the same vendor tools and inputs for our build. We neither regenerated nor reused old measurements. Two temporary boots and later normal boot succeeded on this unlocked phone. That only shows a lack of boot blockage in those tests. Equivalent runtime integrity protection and behavior on other devices or bootloaders remain unproven.

<a id="vintf"></a>

## 5. Trace a startup warning to a configuration option

The first temporary boot reached MIUI with working Wi-Fi and audio services. Android still reported an internal device problem. This log line was more useful than the general warning.

```text
Vendor interface is incompatible, error=1
```

The device manifest selected framework compatibility matrix level 3. Under the matching Linux 4.14 rules, 192 of 193 applicable kernel requirements passed. The sole conflict was `CONFIG_SYSVIPC`. The firmware required it off and we had enabled it for containers. See [Android VINTF matching rules](https://source.android.com/docs/core/architecture/vintf/match-rules).

We also wanted a custom kernel suffix. To isolate the two changes, we resolved four configurations and checked them against the same MIUI manifests.

| Configuration | Original suffix | Custom suffix |
| --- | --- | --- |
| `CONFIG_SYSVIPC=y` | 192/193, offline conflict and warning on first physical trial | 192/193, offline conflict |
| `CONFIG_SYSVIPC=n` | 193/193, offline pass | 193/193, offline pass and no warning on second physical trial |

Kconfig resolved all four. Only the original suffix with SysV enabled and the custom suffix with it disabled received full builds and temporary boots. Initially, 39 XML files left the framework side incomplete and the overall check returned `-19`. We obtained the missing inputs from the full matching firmware and ran Android 11 libvintf against 14 system files and 36 vendor/ODM files. The stock configuration passed the same checks. Those 193 items cover kernel requirements only. They cannot be converted into a CTS or VTS score.

### IPC namespaces without System V IPC

Linux 4.14 [Kconfig dependencies](https://github.com/torvalds/linux/blob/v4.14/init/Kconfig#L835-L844) allow either SYSVIPC or POSIX_MQUEUE to satisfy the IPC mechanism required by IPC_NS. We ended with the following combination.

```text
CONFIG_NAMESPACES=y
CONFIG_PID_NS=y
CONFIG_IPC_NS=y
CONFIG_POSIX_MQUEUE=y
# CONFIG_SYSVIPC is not set
```

A System V shared-memory call returned `ENOSYS` in QEMU. In another control, parent and child processes in separate IPC namespaces exchanged messages independently on POSIX queues with identical names. We then started Debian and the target services. **Applications relying on SysV shared memory, semaphores or message queues may still fail.** Revisit the tradeoff if your firmware permits SYSVIPC or your workload needs it.

Changing just the suffix and IPC became four configuration changes after dependency resolution. Of 3,243 imported module symbols, 1,664 version checksums changed between trials. We regenerated the driver volume as well.

## 6. Identify the kernel running on hardware

We kept separate copies of the same-version factory `boot` and the working Magisk `boot`. On the computer we checked the files, firmware version, partition size and USB Fastboot recognition. The backups serve different recovery goals. We did not rehearse a restoration write on the device. Wireless ADB may disappear after a boot failure.

1. **Two temporary boots.** For each trial we confirmed device identity and authorization, booted the test image once, then compared `uname -r`, `/proc/config.gz` and `/sys/kernel/notes` with the corresponding build. Fastboot returning `OKAY` alone proves little about the running kernel.
2. **Everyday hardware checks.** We inspected data unlock, Magisk, SELinux, Wi-Fi, sound cards, active modules and compatibility logs. The first warning appeared after the desktop became available.
3. **Separate persistent deployment.** After the second trial we checked the tested image body, header, previous ramdisk and partition footer metadata. One write to that phone’s `boot` was followed by two full matching readbacks. The `dtbo` and `vbmeta` hashes stayed unchanged. The trial image, `Image-dtb` kernel and full partition image serve three different purposes.

This device used a 128 MiB boot partition and v1 header. Do not assume the same parameters elsewhere. The custom image has no Xiaomi signature. Android may write user data during a temporary boot. If you cannot recover independently, stop at read-only checks and computer experiments.

<a id="userspace"></a>

## 7. Start Debian on its own before adding the desktop

The phone used [Droidspaces 7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) and its [ARM64 root filesystem](https://github.com/Droidspaces/Droidspaces-rootfs-builder). We retained Magisk, followed the [official installation procedure](https://www.droidspaces.org/docs/installation-android.html) for the backend and imported a single Debian system. Other clients on the phone created no second system.

We began with NAT and an 8 GiB sparse ext4 image. Autostart, Android storage sharing and hardware access were off. After confirming systemd as PID 1, we tested package repositories, Java and Docker. Only after the desktop was stable did we add SSH forwarding, GPU-only access and autostart. Sparse images grow on writes. Track free space in both Debian and Android as Docker images accumulate.

### An old kernel meets a newer userspace

MIUI provided several cgroup v1 controllers plus a `/dev/cg2_bpf` v2 mount without a complete usable controller set. Android needed its original cpuset names. The kernel kept the unprefixed files and supplied prefixed aliases. With `force_cgroupv1=1`, Droidspaces passed `SYSTEMD_CGROUP_ENABLE_LEGACY_FORCE=1` before launching systemd.

[systemd 258 removed cgroup v1 support](https://github.com/systemd/systemd/releases/tag/v258). Check the image’s systemd version and the host hierarchy before changing images. An `export` in a later shell cannot change an already running PID 1.

### Service tests

- **Java** — A loopback-only Java 21 service returned three correct responses with counts 1 through 3. We stopped it after testing.
- **Docker** — ARM64 tasks used `overlay2` and `cgroupfs` v1. We shared a volume across tasks and sent HTTP requests through a bridge to a loopback-only published port. Temporary tasks, images and volumes all returned to zero after cleanup. Other network modes and orchestration need their own tests.
- **Autostart** — After a normal reboot, Droidspaces logged 1 container started and 0 failures. SSH, Docker and the desktop started with 0 failed systemd units. The first SSH attempt once timed out and succeeded seconds later. The desktop service waits for an address and default route in addition to `network-online.target`.

## 8. Three separate desktop issues

### Window titles still show boxes

Installing `fonts-wqy-microhei` fixed the window contents but titles still showed boxes containing hexadecimal digits. The title renderer, `xfwm4`, had started before installation. Refreshing icons and panels left that process running. We set both UI and title fonts to WenQuanYi Micro Hei, saved work and reopened the entire XFCE session. A window containing `传感器查看器` (“Sensor Viewer”) in both title and body confirmed Chinese rendering. We did not test a Chinese input method separately.

### Reach the same desktop from the phone and computer

On the development phone, AVNC reached port `5901` at Debian’s internal address. The computer needed only the phone’s LAN SSH port. We used `2222 → 22`, a dedicated public key for an ordinary account, source restrictions and disabled password and remote root login. The computer’s VNC client connected through SSH bound locally to `127.0.0.1`. We kept `5901` off the home LAN. The [release template](DEPLOY.md) uses a loopback-only server instead.

In `ssh mi9`, `mi9` is a local OpenSSH alias storing the address, port, username and key path. FinalShell can store its own session with the same name. Normal Wi-Fi use requires neither USB nor wireless ADB. Update the address if the phone’s IP changes and independently verify the host fingerprint on first use or after a change.

### Establish that the GPU actually draws

Giving the container GPU access initially made Xtigervnc auto-select a render node and delayed its listener. We separated virtual display and application rendering.

| Stage | Method | Evidence |
| --- | --- | --- |
| Virtual display | Start Xtigervnc with `-rendernode ""` and software display | `5901` listens and both AVNC and the computer show the desktop. |
| Application graphics | KGSL-capable Mesa uses Zink to translate OpenGL into Vulkan and Turnip to reach Adreno 640 | `Accelerated: yes`, renderer includes `Turnip Adreno (TM) 640` and the process opens `/dev/kgsl-3d0`. |
| Pixels | Draw triangles in two different colors in the same desktop | `glReadPixels` and X11 `XGetImage` agree at the same location in both frames. |

A device node cannot prove an app used the GPU. A visible triangle alone could have been rendered in software. We checked both the renderer and displayed results and repeated both frames after a reboot in the actual XFCE environment. **The evidence covers OpenGL applications.** VNC hardware encoding, browser video decoding and universal compatibility remain untested.

## 9. Issues found during daily use

The 27.5 MB download for `hardinfo` and `fastfetch` still had not finished after several minutes. We compared mirrors with the same phone and ARM64 package. Both Tsinghua and Alibaba delivered the correct file. Tsinghua’s regular update index was closer to the official one then. We moved main and regular updates to Tsinghua HTTPS and kept official Debian HTTPS for security updates. The security mirror was about four hours behind, in line with [Tsinghua’s synchronization notice in Chinese](https://mirrors.tuna.tsinghua.edu.cn/help/debian/).

The rootfs had a cache cleanup hook. We confirmed the installation was still downloading, waited for the lock to clear after interruption and removed only the partial package. We temporarily excluded the cache-clearing hook for the index refresh, verified that 20 complete packages were unchanged and fetched only the remaining 20.7 MB. APT recorded about two seconds for that transfer. Unpacking and setup took tens of seconds more. Speeds reflect that network at that moment.

Debian 13’s `hardinfo` is a transitional package. Launch `hardinfo2` or choose `硬件信息` (“Hardware Information”) from the Chinese menu. `fastfetch` reported the eight-core SM8150 and custom kernel. The shared kernel and container permissions determine what tools can see.

<a id="verification"></a>

## 10. What the experiment established

| Check | Status | Scope |
| --- | --- | --- |
| Coexistence | Tested | MIUI launcher and unlock, Magisk and SELinux Enforcing |
| Matching drivers | Tested | Checked 34 modules and 4 indexes. 29 active on the phone. Sound card and audio service present. Some audio paths remain untested. |
| Phone and computer | Tested | AVNC, computer VNC tunnel, Wi-Fi SSH, backup USB SSH and Wi-Fi SFTP |
| Desktop and graphics | Tested | Chinese titles, 1280 × 720 desktop, OpenGL rendering and two frames of pixel readback |
| Services and restart | Tested | Java requests, Docker tasks and bridge, automatic container and services after one normal full reboot |
| Cellular | Later owner report | No SIM on the first trial. Owner later reported SIM, calls and mobile data working. No independent measurements. |
| Long-term operation | Owner report | Temperature, power use and everyday stability reported normal. No time series, uniform duration or OTA recovery rehearsal. |
| Equivalent security and recovery | Unproven | No vendor signature or matching RTIC data, complete CTS/VTS run or physical restoration write |

Droidspaces 7.6.0 can also change Android’s background process limit and deep and light idle modes at startup. We restored prior settings after testing. They may change again next time. Android and the default privileged container share a kernel. Even with SELinux Enforcing, avoid relying on this arrangement to isolate untrusted tasks.

**Advice for another port** — Record what stock lacks, when Android needs each driver and how you will recognize a successful real workload. Those three records help you decide whether to change the kernel, adjust userspace or stop.

## Further reading

| Goal | Guide |
| --- | --- |
| Compare kernel options and inspect the driver volume | [Kernel configuration and build notes](KERNEL.md) |
| Set up Debian, SSH, VNC and GPU tests | [Debian operating notes](DEBIAN.md) |
| Port to another phone or report a comparable result | [Staged checks and troubleshooting](CHECKLIST.md) |

Both successes and failures are useful. Include the codename, firmware, kernel branch, Droidspaces and systemd versions and last successful check. Exclude full boot images, calibration files, accounts, keys, network addresses and raw logs.

---

Next · [Kernel configuration and build notes](KERNEL.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
