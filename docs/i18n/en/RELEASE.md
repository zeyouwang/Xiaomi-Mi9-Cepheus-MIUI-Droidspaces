# Choosing the right RC1 download

[English home](../README.en.md) · [Documentation](INDEX.md)

This release targets the standard Xiaomi Mi 9 (`cepheus`) with mainland China MIUI `V12.5.6.0.RFACNXM` and Android 11. The packaged kernel is `4.14.190-perf-mi9ds`.

The maintainer tested this RC1 kernel on a Mi 9. MIUI booted normally. Fingerprint unlock, cellular reception, Wi-Fi and voice calls all worked as expected, with no issues reported in daily use.

> [!WARNING]
> The Magisk installer is experimental. Writes and rollback were tested in simulation only. Recovery from an external backup has not been tested on the phone. Verify your model, firmware and off-device backup first. Do not use this installer over a custom kernel. Removing the module does not restore the original `boot` partition.

## Downloads

| File | When to use it |
| --- | --- |
| [Mi9-Cepheus-RC1-Magisk.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | On-device installer, revision 2. Requires the stock `4.14.180-perf-gb24d113` kernel and a working installation of official Magisk 31.1. Reads your boot partition directly. |
| [Mi9-Cepheus-RC1-Developer.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | Developer kit for Linux or WSL 2. Includes the full kernel, separate WLAN sources, six patch groups, deployment tools, Windows tool sources and an offline build script. |
| [Mi9-Cepheus-RC1-Prebuilt.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | Windows application and Python CLI for creating a personal image on a computer from your own Magisk template. |
| [Mi9-Cepheus-RC1-Installer-Source.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) | Installer sources and static build dependencies. Pair these with the Prebuilt ZIP to rebuild the installer. Never flash this file. |
| [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1) | Optional Windows tool to export the module’s existing backup over USB using your ADB installation. |
| [SHA256SUMS](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS) | SHA-256 digests for the five files above. A [copy is kept in Git](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/blob/v1.0.0-rc1/releases/v1.0.0-rc1/SHA256SUMS). |

## Before you start

- **On the phone**, read [installation, backup and recovery](MAGISK.md). Select only the Magisk ZIP in Modules. The initial step performs preflight checks and creates a backup. Export it, verify the independent copy and reboot to activate the module. The first tap on Action displays a warning. A second tap after 3 to 90 seconds writes boot if the checks pass.
- **For development**, unpack the outer Developer ZIP, leave the source archive intact and run `bash build.sh check`. GitHub’s automatic Source code ZIP has a different layout.
- **For Linux**, install Droidspaces, Debian and the desktop separately. See [deployment](DEPLOY.md) and the [development phone notes](FIELD.md).

[Test results](STATUS.md) · [Source and patches](SOURCE.md) · [Upstream projects and licenses](SOURCES.md) · [Original GitHub release text in Chinese](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/tag/v1.0.0-rc1)

---

Next · [Magisk installer for Xiaomi Mi 9 · RC1 revision 2](MAGISK.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
