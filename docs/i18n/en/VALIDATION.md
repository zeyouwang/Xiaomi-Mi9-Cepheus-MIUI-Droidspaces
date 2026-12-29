# RC1 source kit validation

[English home](../README.en.md) · [Documentation](INDEX.md)

| Check | Result |
| --- | --- |
| Ubuntu 22.04.5, Clang and LLD 14 | An ordinary user completed both `build.sh kernel` and `build.sh finish` and linked the kernel. |
| Configuration | `olddefconfig`, final `.config` and embedded IKCONFIG matched the supplied configuration. |
| Clean replay | Four archive digests passed. Six patch groups covered 147 entries. The kernel had 70,841 entries including 45 links, WLAN had 2,815. Contents, executable bits and link targets matched. |
| Modules | Checked 12,744 exports, 34 selected modules and 3,243 versioned imports individually. Separate WLAN release `5.2.022.3Y`. |
| Read-only driver volume | Offline ext4 check passed. Read back 38 files and checked directory modes and labels. The independently generated AOSP avbtool tree of 266,240 bytes and its root digest matched. |
| Device trees and kernel | Four DTBs, two versions each for platforms 339 and 361. The vendor `wait,avb` parameters remained intact. The new node matched the volume digest and both fingerprint high-brightness property sets were present. |
| Local packaging | Tested v1 header, renaming, padding and readback using the rebuilt kernel, simulated command line and synthetic ramdisk. Checked the unsigned AVB footer and rejected three classes of invalid templates. |
| Deployment | Python and shell syntax passed. No installation or reboot on a new phone. |

## Outstanding tests

- Upstream and ported sources emit compiler warnings. Matching Qualcomm RTIC measurements were not generated. Other boot chains may behave differently.
- Host tests cannot confirm real MIUI loading order, long standby, audio amplifiers, SIM calls and mobile data, thermal behavior, fingerprint regressions or recovery. Synthetic packaging cannot demonstrate that a real Magisk template will boot.
- The development build differs in version identifier, volume generation and deployment defaults. The release VNC template listens only on the container loopback. Users manage SSH authentication, Droidspaces authorization, autostart, rootfs and Mesa on the device.
- A separate rebuild passed. The maintainer confirmed that the released RC1 kernel boots and works normally on a Mi 9. Reproducible builds across hosts and real-device writes with the Magisk installer remain unverified.

## Privacy

The distribution covers source, configuration, patches, tools, licenses and guides. Keep development directories, WSL disks, Android logs, serial numbers, addresses, credentials, personal paths, private keys, real boot files, ramdisks and generated images out of Git. Public test certificates and third-party credits in upstream kernel sources belong to those sources. Inspect a clean checkout before submission.

---

Next · [Debian and Docker alongside MIUI on a Xiaomi Mi 9](FIELD.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
