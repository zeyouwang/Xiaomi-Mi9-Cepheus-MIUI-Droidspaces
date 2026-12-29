# Review before making RC1 public

[English home](../README.en.md) · [Documentation](INDEX.md)

[English home](../README.en.md) · [Rebuild and simulation](STATUS.md) · [Upstream reconstruction](RECONSTRUCT.md) · [License scope](LICENSE.md)

**December 29, 2026 — Hold the full repository and prebuilt attachments for a redistribution review.** Consider a patch-only distribution that omits the complete upstream trees and compiled kernel. Decide on publishing source separately from calling the installer stable. Preparing or translating documentation requires no partition writes.

## Findings and next steps

| Area | What was checked | Before publication |
| --- | --- | --- |
| Original tools and documentation | Independent original tools use MIT. Original documentation and translations use CC BY 4.0. Kernel, patches and third-party code retain their terms. | Include the [license scope](LICENSE.md), applicable full texts, third-party notices and credits in the next package. Older snapshots still refer to a pending decision. |
| Files and history | A pattern scan of 70,458 distinct Git blobs in the 3 commits preceding this review found none of the selected personal paths, device identifiers, private keys or common token patterns. The contributor’s GitHub privacy address was checked. | Review final commits, branches, tags, attachments and collaboration records. The scan covers selected patterns only. |
| Provenance | Four original archives passed checks. Six patch groups covering 147 paths reproduced 70,841 kernel and 2,815 WLAN entries matching the pinned source. | Check each file’s origin, terms, modification notice and date. Preserve the [source table](SOURCES.md) and corresponding code. |
| Uploaded assets | Six sizes and SHA-256 digests matched GitHub. All four ZIP inventories passed. The unpacked Developer kit matched Git. | Keep the tag, [checksum list](../../../releases/v1.0.0-rc1/SHA256SUMS) and original attachments aligned. Preserve files behind existing download links. |
| Installer | Offline rebuild from Installer-Source and the pinned Prebuilt ZIP yielded an identical Magisk ZIP. | The short module description and preflight output differ on backup timing. Follow [the guide](MAGISK.md) and verify an external copy before the first reboot. Align the short description and retest in the next package. |
| Hardware | The maintainer confirmed that the RC1 kernel boots MIUI and works in daily use on a Mi 9. Revision 2 installer writes and rollback were tested only in simulation. | Keep the experimental label. Collect exact-version installation, cold boot, recovery and hardware regression records using the [checklist](CHECKLIST.md). |

## Build from the separate patch kit

We started from an independent patch candidate in a RAM filesystem without an existing kernel or WLAN checkout. Both GitHub archives were checked by whole-file digest. We used newly retrieved AOSP snapshots. We ran the [reconstruction tool](../../../tools/reconstruct.py), `bash build.sh check` and a full build in order without connecting a phone.

- Restored 73,648 regular files, 45 symlinks and 404 executable modes. Nine classes of invalid input were rejected as expected, covering existing directories, wrong locations, content changes, mode changes, repeated paths, links, out-of-bounds paths, modified archives and modified patches.
- With Ubuntu 22.04, Clang / LLD 14 and `JOBS=9`, the full build took 555 seconds. The digests for 34 modules and 4 indexes matched Prebuilt. Checks covered 3,243 imports, 12,744 exports, 4 DTBs and synthetic boot packaging.
- The log contained 847 occurrences of `warning:` including repeats, without deduplication or severity ratings. The driver volume and `Image-dtb` digests differed from Prebuilt. This does not prove byte-for-byte reproduction or device boot. Leave the pinned payload intact. See [build results](STATUS.md).

| Comparison | SHA-256 |
| --- | --- |
| Local patch candidate ZIP, never attached to RC1 | `7ccf88bbe7610da19c7eb288ca7a484c3cf5392a3cdb2bdac453307d04bf6a4f` |
| `Image-dtb` rebuilt from that kit | `96637b1edb36a38a454e0b8d6c8917f41895510c55b0e1f80c2f4f152718500f` |
| RC1 prebuilt `Image-dtb` | `ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8` |

## Review the patch inventory

The [147-path comparison](../../../docs/PATCHES.tsv) lists additions and modifications relative to the pinned kernel, baseline and final digests, and identical files located in other pinned projects. `kernel` means the SM8150 baseline. `dtc` and `libufdt` denote the AOSP subtrees. Other sources are MiCode Android R, MiCode audio-kernel and linux-exfat-oot in the [revision table](SOURCES.md).

| Patch group | Added | Modified | Byte-identical to another reference |
| --- | ---: | ---: | ---: |
| 01 · Build | 0 | 7 | 0 |
| 02 · Containers and filesystems | 16 | 7 | 16 |
| 03 · Audio | 32 | 17 | 33 |
| 04 · Display | 1 | 4 | 0 |
| 05 · Driver volume | 7 | 2 | 0 |
| 06 · Platform | 37 | 17 | 42 |
| Total | 93 | 54 | 91 |

- Matches compare complete final files. Some Makefiles have identical copies in several directories, so the table gives alternative paths. Lack of a match does not establish authorship. The SPDX column records the presence of an identifier only.
- Four additions have same-name or corresponding files with different contents. Review affected exFAT Kconfig, tas256x Kbuild, audio message queue and proximity sensor changes and notices. For example, [MiCode’s xlogchar.c](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/0c9888aa2373958ae38787ed84b803701f73f0a1/drivers/char/xlogchar.c) credits its author. [The local implementation](../../../source/kernel/drivers/char/xlogchar.c) differs and is marked GPL-2.0-only. Check porting history for any additional attribution owed.
- Eight remaining additions mainly relate to the driver volume, early loading and fingerprint display. Review them alongside the kernel changes. Do not classify them as standalone MIT tools.
- 2026-12-29 is the review and assembly date. Individual changes need their actual dates recorded separately.

## Files affecting distribution

These are questions about distribution terms, without a finding of infringement. Upstream is [kmou424 SM8150 `073dc077f092`](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098). The following files are identical to the original archive and unchanged by the six patch groups.

1. The [QCA6390 header](../../../source/kernel/drivers/staging/fw-api/hw/qca6390/v1/tlv_tag_def.h) opens with both permission to copy and distribute and a restriction on disclosure. The [upstream copy](https://github.com/kmou424/android_kernel_xiaomi_sm8150/blob/073dc077f092daafa947b85fd87b0a5516339098/drivers/staging/fw-api/hw/qca6390/v1/tlv_tag_def.h) also has both notices. Ask upstream which terms apply or choose a distribution excluding the file and its history. Deleting notices would not resolve the question.
2. The [touchscreen firmware directory](../../../source/kernel/firmware/) contains `st_fts_f1.ftb.ihex`, `goodix_gt9886_cfg_f11.bin.ihex` and `goodix_gt9886_fw_f11.bin.ihex`. The [build rules](../../../source/kernel/firmware/Makefile) and [configuration](../../../source/configs/cepheus.config) enable ST FTS and leave Goodix GTX8 disabled. Restoring the Intel HEX by address revealed the full 109,012-byte ST data in the shared `Image-dtb` of both Magisk and Prebuilt packages. Its SHA-256 is `d36f5b2eee2b2a5faa2720f41ba187cc42933ed88f86392f135891089dc77dc6`. Neither complete Goodix sequence was found contiguously. The original directory did not list separate distribution terms for these three files.
3. Other embedded data include the [FTS firmware array](../../../source/kernel/drivers/input/touchscreen/fts_521/fts_fw.h), [touch test data](../../../source/kernel/drivers/input/touchscreen/fts_521/fts_limits.h) and [wireless charging controller data](../../../source/kernel/drivers/power/supply/rx1618.h). Review those as well. Even a package without a MIUI ROM or personal boot image can contain hardware firmware.

Consult [kernel licensing rules](https://docs.kernel.org/process/license-rules.html) and sections 2 and 3 of [GPL version 2](https://spdx.org/licenses/GPL-2.0-only.html) when checking change notices, dates and corresponding sources and build materials. The standalone tools’ MIT grant does not extend to these upstream files. Refer to the actual terms and rights holders for any outstanding scope questions.

## Distribution options

**Start with reviewed patches and tools.** Assemble from an empty directory using a file list. Exclude existing Git history, RC1 tags, full kernel and WLAN trees, binaries and local data. Include configurations, patches, restoration tools, licenses, origins and manifests. Recipients obtain pinned upstream inputs separately and follow the [reconstruction guide](RECONSTRUCT.md). Review referenced code, terms and modification records. Inspect the final archive independently before making it public.

**For a complete repository**, establish permission to distribute the files above or assemble a new edition excluding them and their history. Repeat source and binary checks. Deleting a file from the latest commit leaves earlier history and existing attachments. Read [GitHub’s visibility guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility) before changing access.

**For a stable installer**, use the exact intended kernel and installer to document physical preflight, off-device backup, verified write and readback, cold boot, MIUI drivers, containers and external recovery. Keep the experimental warning until those tests are complete. Avoid test writes to a daily-use phone just to fill in documentation.

---

Next · [License scope](LICENSE.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
