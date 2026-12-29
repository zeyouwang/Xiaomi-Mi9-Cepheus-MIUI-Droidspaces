# Magisk installer for Xiaomi Mi 9 · RC1 revision 2

[English home](i18n/README.en.md) · [Documentation](i18n/en/INDEX.md)

[Magisk ZIP](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) · [Checksums](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS) · [Installer source](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) · [Kernel source](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) · [Test results](i18n/en/STATUS.md) · [Release review](i18n/en/REVIEW.md)

[Current English installer guide](i18n/en/MAGISK.md)

> [!WARNING]
> **The maintainer confirmed normal MIUI startup and daily use of the RC1 kernel on a Mi 9.** The Magisk installer remains experimental. Its write and rollback tests used a simulator. Only proceed if you can recover your device over USB Fastboot. If you only want Debian and your kernel already passes the Droidspaces checks, [skip kernel installation](i18n/en/DEPLOY.md). Stop if you already use a custom kernel.

## Before choosing a ZIP

All rows must match. Check them on the actual phone. Never edit properties or checksums, delete state files or weaken security settings to get past a failed check.

| Item | Required |
| --- | --- |
| Device | Standard Xiaomi Mi 9, codename `cepheus`, Snapdragon 855. The 9 SE and 9 Pro 5G are excluded. |
| Firmware | Mainland China MIUI `V12.5.6.0.RFACNXM`, Android 11, ARM64, unlocked bootloader |
| Existing boot | Stock kernel `4.14.180-perf-gb24d113` with the official Magisk 31.1 already working. Installing an APK alone does not give root access. |
| Partition | Non-A/B, 128 MiB `boot`. The device path and image layout must pass all checks. |
| Recovery | Back up personal data. Confirm the computer can identify this phone in bootloader Fastboot mode over USB. Know how to restore its own verified backup. |
| Capacity | More than 50% battery. Allow at least 1 GiB free on the data partition and 1.5 GiB on the computer for the optional exporter. |

Read the [Magisk installation guide](https://topjohnwu.github.io/Magisk/install.html) if you have yet to set up Magisk. Keep the unmodified factory boot separately. Never borrow another phone’s patched image.

Use only [Mi9-Cepheus-RC1-Magisk.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip), **revision 2** (`versionCode=2`). Revision 1 checked the wrong stock kernel. Leave the ZIP intact. Its SHA-256 must match the following value.

```text
751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99  Mi9-Cepheus-RC1-Magisk.zip
```

On Windows, run `Get-FileHash .\Mi9-Cepheus-RC1-Magisk.zip -Algorithm SHA256` in the download directory. Stop if it differs. The Developer, Prebuilt and Installer-Source ZIPs serve other purposes. Do not install them in Magisk.

## 1. Run the preflight and export the backup

1. In the Magisk app, open **Modules → Install from storage** and select the intact ZIP. Avoid MIUI Updater, recovery and the image patching screen.
2. Check for `预检通过` (preflight passed). This stage writes module files and a local backup. It has not written to the boot partition. Stop on any error.
3. **Before the first reboot**, copy the backup to your computer and verify it as described below. The module’s short description mentions exporting after restart. Follow the earlier checkpoint here and in the preflight output.
4. Only after verifying the separate copy, reboot normally to activate the module. The original kernel should still be in use. Stop if this reboot is abnormal.

The module stores files under `/data/adb/mi9-cepheus-rc1/`. Its `boot-before.img` is the original partition on this particular phone **with Magisk already present**. It is private. The archive contains no personal boot image.

- **For manual export**, use a trusted, root-capable file manager to copy `boot-before.img` and `ready.sha256` to a private, non-synced folder on the computer. The image must be **134217728 bytes**. Its SHA-256 must match the `boot-before.img` line in `ready.sha256`. The `candidate.img` line is a predicted digest. There is no candidate file to copy.
- **For the optional Windows export**, verify the separate [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1) against the [RC1 checksum list](../releases/v1.0.0-rc1/SHA256SUMS). Use a trusted local copy of [Android Platform-Tools](https://developer.android.com/tools/releases/platform-tools) and connect only this phone by USB. USB debugging and root access for the trusted shell are required. Run PowerShell from the script directory. Substitute the paths to the existing ADB executable and a private backup directory outside any synced folder. If policy blocks this unsigned script, use manual export.

```powershell
.\BackupOnly.ps1 -AdbPath 'C:\platform-tools\adb.exe' -Directory 'D:\PrivateBackups'
```

The script reads the module’s backup and metadata. It never accesses the boot block device directly. A successful export creates a new `mi9-private-…` folder with `boot-before.img` and a single-image `SHA256SUMS`. An `UNVERIFIED.part` file is unusable. Stop if you cannot verify your backup. Retain the verified image and checksum outside the phone.

## 2. Understand the action button

Read the recovery section below before proceeding. Nothing requires you to perform the write.

1. After a normal boot, find the module named `小米 9 RC1 内核` in Magisk. The first tap on `操作` (Action) displays a warning and records a confirmation for this session.
2. **A second tap 3 to 90 seconds later writes the boot partition if checks pass.** Only do this if you deliberately intend to write, have independently verified your backup and can restore it. To cancel, leave the button alone for more than 90 seconds. Never tap repeatedly. Stay powered and do not exit or restart during a write.
3. Manually reboot only on a successful return **and** the exact success message below. Check that `uname -r` reports `4.14.190-perf-mi9ds` and test Magisk, Wi-Fi, camera, cellular service and containers. Reaching the launcher alone is insufficient evidence.

## Messages and recovery

| Message or symptom | Meaning and response |
| --- | --- |
| `尚未刷写。再次操作将直接修改 boot 分区` | No write yet. Stop here to cancel. If you are certain no write was attempted, the module can be removed. Keep the backup. |
| `boot 写入和读回一致，尚未重启。` | Write and readback match. Check the module exit status before a manual reboot. |
| `写入失败。已恢复原 boot 并读回确认。` | Write failed. The installer reports a verified rollback. Stop and review the recovery options before any further action. |
| `危险：恢复未验证。`, `读回一致但关闭异常。`, interruption or unclear result | **Do not reboot normally or retry.** Keep power connected, retain the external backup and prepare for recovery over USB Fastboot. |
| Phone fails to boot or you want the old kernel back | Enter bootloader Fastboot. Check that the product is `cepheus`, the backup belongs to this exact phone and the external checksum matches. Restore only its full `boot-before.img` to its own `boot` partition. Stop if any identity, checksum or device state is uncertain. |

**Removing the module does not undo a partition write.** Do not erase transaction records, wipe data, flash the ZIP or `Image-dtb` as a partition image, change other partitions or relock the bootloader.

## What the tests cover

The installer uses the same kernel as the [Prebuilt package](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip). It reads the current boot partition, retains the phone’s Magisk ramdisk and updates the kernel, header and checksums. You do not need to extract or upload a personal image. The installer uses the [Magisk module action](https://topjohnwu.github.io/Magisk/guides.html) for confirmation. It does not automatically reboot the phone or register a boot-time write task. It does not deploy Debian or install Android applications. Tests used ARM64 QEMU, a simulated partition layout and a synthetic ramdisk. A simulated one-time failure rolled back, while repeated failures left recovery unverified. Power loss, process termination and hardware faults may prevent recovery. A verified backup is essential.

AOSP tools checked the unsigned internal descriptor, hashes, kernel and ramdisk. A full readback confirmed that the regions outside the simulated partition stayed intact. The Windows exporter used a mock transfer. These tests do not cover the actual Magisk interface, phone permissions, UFS writes, a cold boot or restoration of an external backup. There is no manufacturer signature. See [the full test results](i18n/en/STATUS.md).

---

Next · [Create a personal boot image on Windows](i18n/en/WINDOWS.md)

[English home](i18n/README.en.md) · [Documentation](i18n/en/INDEX.md)
