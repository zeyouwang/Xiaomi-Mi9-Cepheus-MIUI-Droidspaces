<h1 align="center">Debian on the Xiaomi Mi 9 with MIUI</h1>

<p align="center"><strong>Xiaomi Mi 9 (cepheus) · MIUI 12.5 · Droidspaces · Debian ARM64</strong></p>

<p align="center">
  <strong>English</strong> ·
  <a href="../../README.md">简体中文</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.fr.md">Français</a>
</p>

The phone still boots into MIUI. Debian runs in the background under Droidspaces. Manage services over SSH or connect to the Chinese-language XFCE desktop over VNC. This repository includes the kernel port, early driver loading changes, patches, build tools and deployment notes.

[RC1 release](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/tag/v1.0.0-rc1) · [Installation and recovery](../../docs/MAGISK.en.md) · [Companion downloads](#companion-downloads) · [Build guide](../../source/docs/BUILD.md) · [Device notes](../../notes/README.md) · [Test results](../../docs/STATUS.md) · [Publication review](../../docs/RELEASE-REVIEW.md)

> [!WARNING]
> **RC1 is experimental.** Debian, Docker and OpenGL on the Adreno 640 ran on a prototype. The exact RC1 kernel and installer have only been tested on a computer. Boot and recovery on a physical phone remain unverified. Writing `boot` can leave the phone unable to start. Stop if you already run a custom kernel, lack a verified off-device backup or cannot recover over USB Fastboot.

## Choose a starting point

**Just want Debian?** Check kernel support in Droidspaces first. With root and a compatible kernel, go straight to [companion downloads](#companion-downloads). Most detailed engineering notes are in Simplified Chinese.

| Goal | Download or open | First step |
| --- | --- | --- |
| Install the kernel on the phone | [Magisk ZIP · 20.70 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | [Check eligibility and recovery](../../docs/MAGISK.en.md) before selecting the intact ZIP. The installer reads the phone’s own boot image. |
| Build or edit offline | [Developer ZIP · 212.45 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | Extract the outer ZIP only. Keep the source archive intact and run `bash build.sh check` in the extracted package directory. |
| Use a working Droidspaces setup | [Debian setup](../../source/docs/DEPLOY.md) · [Desktop and GPU](../../notes/docs/debian-notes.md) | Check the container and services first. |
| Prepare an image on a PC | [Windows prebuilt kit · 20.71 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | [Use your own Magisk template](../../docs/WINDOWS.md). This kit runs on a computer. |

[SHA-256 checksums](../../releases/v1.0.0-rc1/SHA256SUMS) · [Installer source ZIP](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) · [Optional Windows backup exporter](../../tools/magisk/BackupOnly.ps1) · [Download verification and tool map](../../tools/README.md)

## Magisk installer requirements

| Check | Required or expected |
| --- | --- |
| Device | Standard Xiaomi Mi 9 `cepheus`, Snapdragon 855. Excludes the 9 SE and 9 Pro 5G. |
| Firmware | China MIUI `V12.5.6.0.RFACNXM`, Android 11, ARM64, unlocked bootloader |
| Starting point | Stock kernel `4.14.180-perf-gb24d113` and a working official Magisk 31.1 installation |
| Layout | Non-A/B, 128 MiB `boot`. Verify USB Fastboot access on your own computer. |
| Result | RC1 kernel `4.14.190-perf-mi9ds`, keeping MIUI and this phone’s Magisk ramdisk |
| Supplied separately | MIUI, personal boot images, Magisk, Droidspaces, Debian rootfs and third-party APKs |

Selecting the ZIP in Magisk Modules runs checks and makes a backup. **Copy `boot-before.img` to your computer and verify its size (134217728 bytes) and SHA-256 before rebooting to activate the module.** The first tap on **Action** displays a warning. Tapping it again after 3 to 90 seconds writes `boot` if the checks pass. **Removing the module does not restore the previous kernel.** Read the [recovery guide](../../docs/MAGISK.en.md) and the [original instructions in Chinese](../../docs/MAGISK.md) first.

## Companion downloads

With working root and a compatible kernel, start with Droidspaces and one Debian image. Add AVNC for XFCE on the phone. RC1 includes none of these APKs or OS images. Project names link to source. Version numbers open the upstream release page. Under **Assets**, choose the named file. Other versions need separate testing.

| Upstream | Recorded version and file | When to use it |
| --- | --- | --- |
| [Droidspaces](https://github.com/ravindu644/Droidspaces-OSS) | [7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) · `Droidspaces-universal-v7.6.0.apk` | Manages containers on Android. Follow the [official installation guide](https://www.droidspaces.org/docs/installation-android.html) to authorize and install the backend. |
| [Droidspaces rootfs](https://github.com/Droidspaces/Droidspaces-rootfs-builder) | [20261227-045649](https://github.com/Droidspaces/Droidspaces-rootfs-builder/releases/tag/v20261227-045649) · Debian 13 XFCE ARM64 | Import once. Skip if you already have a Debian container. |
| [AVNC](https://github.com/gujjwal00/avnc) | [3.3.1](https://github.com/gujjwal00/avnc/releases/tag/v3.3.1) · `AVNC-3.3.1.apk` | Connects to TigerVNC in Debian. Optional for SSH-only use. |
| [Magisk](https://github.com/topjohnwu/Magisk) | [31.1](https://github.com/topjohnwu/Magisk/releases/tag/v31.1) · `Magisk-v31.1.apk` | The installer needs active root. Installing just the APK is insufficient. See [requirements in Chinese](../../docs/MAGISK.md). |
| [Anland](https://github.com/SuperTurtleDev/anland) | [5.24](https://github.com/SuperTurtleDev/anland/releases/tag/5.24) · `Anland-v5.24.apk` | An optional [Wayland setup](https://www.droidspaces.org/docs/anland.html). XFCE over VNC works without it. |
| [Tessera Linux](https://github.com/daryan044/tessera-linux) | [0.10.0](https://github.com/daryan044/tessera-linux/releases/tag/v0.10.0) · `tessera-v0.10.0.apk` | A separate Linux environment. Skip it to keep a single Droidspaces Debian system. |

Choose Debian 13 XFCE (`aarch64`) in **Repository** or import the file below manually. Use one method. The in-app catalog changes over time. This is the exact reference image.

```text
Debian-13-XFCE-Droidspaces-rootfs-aarch64-20261227-v20261227-045649.tar.xz
SHA-256  2166d5e4d64c6693c369c1e7b3b93b5271a3078af09d1721b6ca5da011c9c978
```

Follow [Debian setup](../../source/docs/DEPLOY.md) to configure SSH and the desktop. On a computer use [OpenSSH](https://www.openssh.com/) and [TigerVNC Viewer](https://github.com/TigerVNC/tigervnc/releases). See the [connection notes](../../notes/docs/debian-notes.md).

## Build from Git

Use Ubuntu 22.04 x86_64 or WSL 2 with Clang / LLD 14 and Python 3.10+. Install the [build dependencies](../../source/docs/BUILD.md) and allow at least 12 GiB. Work as a regular user on a Linux filesystem. The source includes symlinks and Windows-reserved names such as `aux.c`. In WSL, clone under your Linux home directory. Private repositories require authorized access.

```bash
cd "$HOME"
git clone --branch v1.0.0-rc1 --depth 1 https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces.git mi9-rc1
cd mi9-rc1
bash build.sh check
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

`check` verifies the manifest, symlinks, executable bits and dependencies. A full build compiles the kernel and separate WLAN driver, creates a driver volume, relinks and tests packaging with a synthetic ramdisk. It never connects to a phone. The output directory must be new. After local edits, choose a fresh `OUT` and use `bash build.sh edited`.

**Never flash `dist/Image-dtb` directly.** It lacks the Android boot header and your ramdisk. Inspect `dist/build.json` and `dist/SHA256SUMS`. The Developer ZIP supports `check`, `extract`, `edited` and a full build. GitHub’s automatic Source code ZIP has a different layout.

## Repository guide

| Location | Contents |
| --- | --- |
| [Kernel](../../source/kernel/) · [WLAN](../../source/wlan/) | Ported kernel and separately built Wi-Fi driver |
| [Configuration](../../source/configs/cepheus.config) · [Six patch groups](../../source/patches/series) · [Reconstruct from upstream](../../docs/RECONSTRUCT.md) | Container features, audio, display, module volume and platform changes. Already applied. |
| [Build script](../../source/scripts/build.sh) · [Volume generator](../../source/scripts/volume.py) | Compilation, symbol checks, early driver volume and device trees |
| [Deployment tools](../../source/deploy/) · [SSH example](../../source/deploy/ssh-config.example) | Desktop service, VNC, SSH forwarding and GPU checks |
| [Magisk installer](../../tools/magisk/) · [Windows tools](../../tools/windows/) · [Python tools](../../tools/portable/) | Package sources and rebuild instructions |
| [Engineering notes](../../notes/README.md) · [Validation checklist](../../notes/docs/validation.md) | From early driver compatibility to MIUI, Debian and desktop tests |

MIUI and Debian share a kernel. A read-only volume holds 34 modules and 4 indexes from the same build to preserve MIUI’s driver loading order. WLAN stays modular. IPC namespaces and POSIX message queues are enabled. System V IPC is disabled for Android compatibility. Check applications that depend on it individually.

## Licensing and feedback

[License scope](../../LICENSE.md) · [Upstream sources](../../source/docs/SOURCES.md) · [Kernel COPYING](../../source/kernel/COPYING) · [Installer dependencies](../../tools/magisk/licenses/)

The independent original tools by `zeyouwang` use [MIT](../../LICENSES/MIT.txt). Original documentation and translations use [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt). Kernel code, derivative patches and third-party components retain their own terms. See [the review](../../docs/RELEASE-REVIEW.md) for pending checks on hardware firmware and a driver header.

[Report an issue or contribute](../../CONTRIBUTING.md). Include the device codename, firmware, kernel, software versions, failing stage and a redacted error summary. Keep boot images, raw logs, passwords, private keys and device identifiers private.
