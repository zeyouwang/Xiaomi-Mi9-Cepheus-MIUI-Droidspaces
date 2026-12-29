# RC1 test results

[English home](../README.en.md) · [Documentation](INDEX.md)

[Release files](RELEASE.md) · [Checksums](../../../releases/v1.0.0-rc1/SHA256SUMS) · [Development phone notes](FIELD.md)

**RC1 kernel tested on a Xiaomi Mi 9.** The maintainer ran `4.14.190-perf-mi9ds` on the Chinese model (`cepheus`) with MIUI `V12.5.6.0.RFACNXM`. MIUI booted normally. Fingerprint unlock, cellular reception, Wi-Fi and voice calls all worked as expected, with no issues reported in daily use.

A clean checkout builds successfully. The boot image was packaged and checked on a computer. The Magisk installer is experimental. Writes and rollback were tested in simulation only. Recovery from an external backup has not been tested on the phone.

## Rebuild results

| Item | Result |
| --- | --- |
| Source baseline | The [initial source commit](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/commit/63005fd8082f09fea0e7b992f17022c29094ad52) has `source` tree `04c7e8939c4ad2249dda894231aad4817ce750f9`. |
| Inventory | 73,648 regular files and 45 symlinks passed. Checked 404 executable modes. The manifest itself is counted separately. |
| Entry point | Ubuntu 22.04 x86_64, WSL 2, Clang 14.0.0, LLD 14. An ordinary user ran root-level `build.sh` in a fresh checkout with `JOBS=9`. |
| Kernel and drivers | `4.14.190-perf-mi9ds`, 34 selected modules, 12,744 exports and 3,243 versioned imports verified. |
| Comparison | All 34 rebuilt modules and 4 indexes matched the SHA-256 values in Prebuilt `dist/build.json`. The 4 DTBs, embedded volume and configuration passed checks. |
| Image | Second link and synthetic boot packaging passed. The overall `Image-dtb` hash differed from the prebuilt file. Byte-for-byte reproducibility remains unproven. |
| Windows | Both the supplied `Mi9Boot.exe` and one rebuilt from C# passed `--verify`. The optional USB export script had 9 offline mock-transfer tests. |
| Installer | An offline rebuild from Installer-Source and the pinned Prebuilt ZIP produced a Magisk ZIP identical byte for byte to the attachment. |

The build produced warnings. The ext4 UUID, timestamps and similar fields can change the volume, hash tree and final image digest. We checked modules, indexes, configuration and device trees without attributing every binary difference. Do not substitute a locally built kernel in the digest-pinned installer. See [source kit validation](VALIDATION.md) and the [build guide](BUILD.md).

## Magisk installer revision 2

Revision 1 incorrectly expected `4.14.190-perf` as the stock kernel, rejecting the actual factory setup. Revision 2 checks `4.14.180-perf-gb24d113` against evidence from the factory image, a matching Magisk backup and the original phone. The simulation used a version read independently from a verified stock kernel. It also covered a wrong version and an already replaced kernel. Only `versionCode=2` is distributed.

ARM64 QEMU ran without networking or device passthrough. It used a virtual GPT, simulated Android properties, synthetic ramdisk and a separate virtual data disk. The test substituted the Magisk interface and some system call entry points. It used no complete personal boot image as a simulated disk.

| Scenario | Observation |
| --- | --- |
| Normal operation | Preflight saved a backup. The first tap did not write boot. The second confirmation wrote the partition and verified a full 128 MiB readback. |
| Independent review | AOSP tools checked the unsigned internal descriptor and digest. The extracted kernel and ramdisk were inspected. Data immediately before and after the partition stayed unchanged. |
| Invalid inputs | All 16 normal-path rejection checks passed. The read-only auditor rejected 12 more damaged inputs, including bad headers, digests, payloads and truncated files. |
| Accidental activation | A marker from another boot could not confirm a write. A tap after 90 seconds only repeated the warning. An altered receipt was rejected. |
| One write error | Recovery and readback were attempted. Offline comparison matched all 128 MiB of the original and repeat writes were blocked. |
| Persistent errors | The installer reported unverified recovery, preserved state and refused another attempt. Power loss, process termination or hardware failure may still make recovery impossible. |

The device report covers normal startup and daily use. Full checks of the Magisk interface and privileges, UFS writes, hardware regressions and recovery from an external backup are still pending. No corresponding Qualcomm RTIC measurements were generated. Internal verification does not provide a vendor signature. Removing a module cannot undo the write. Read [backup and recovery](MAGISK.md).

## Development phone

On a single Mi 9, the original project kept MIUI and ran Debian, Docker and Chinese XFCE inside Droidspaces. Wi-Fi, SSH, VNC, service autostart and GPU pixel readback were verified. The owner later reported normal Bluetooth, fingerprints, camera, audio, SIM calls, mobile data and everyday stability. No comparable power, thermal or long-term data were collected under standardized loads, durations and conditions.

RC1 changes the kernel suffix, packaging and some deployment defaults. The earlier phone cannot establish that this release boots on another device. Use the [staged acceptance checklist](CHECKLIST.md) for each new phone or version.

---

Next · [RC1 source kit validation](VALIDATION.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
