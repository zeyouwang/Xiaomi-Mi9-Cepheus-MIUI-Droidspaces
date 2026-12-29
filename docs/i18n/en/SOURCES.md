# Upstream sources, patches and distribution scope

[English home](../README.en.md) · [Documentation](INDEX.md)

`kernel/` contains the integrated 4.14.190 sources including two populated build-tool subtrees. `wlan/` supplies the separately built driver. Do not apply patches to this tree again. Original authors, copyrights, upstream email addresses and license notices are preserved.

| Component | Pinned revision | Use |
| --- | --- | --- |
| [kmou424 SM8150](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) | `073dc077f092daafa947b85fd87b0a5516339098` | Kernel baseline and cepheus support |
| [AOSP dtc](https://android.googlesource.com/platform/external/dtc/+/b9548b70742ac3557a5dd3f71a18da5650c5dbed/) | `b9548b70742ac3557a5dd3f71a18da5650c5dbed` | `scripts/dtc-aosp/dtc` |
| [AOSP libufdt](https://android.googlesource.com/platform/system/libufdt/+/f8f692c41cf84097412c22ea4820b3a11f81facc/) | `f8f692c41cf84097412c22ea4820b3a11f81facc` | `scripts/ufdt/libufdt` |
| [MiCode WLAN](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | `31ccc834535a82eaa9ef7134a8ee1d9eeafe8129` | fw-api, qca-wifi-host-cmn and qcacld-3.0. Excludes the separate utils directory. |
| [MiCode Android R](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/0c9888aa2373958ae38787ed84b803701f73f0a1) | `0c9888aa2373958ae38787ed84b803701f73f0a1` | Selected Trusty, platform interface, IIO and display changes |
| [MiCode audio-kernel](https://github.com/MiCode/vendor_qcom_opensource_audio-kernel/tree/157b7d8774cd439ec1f45d02dd9c889e3c330d40) | `157b7d8774cd439ec1f45d02dd9c889e3c330d40` | Selected audio sources for the same platform |
| [linux-exfat-oot](https://github.com/namjaejeon/linux-exfat-oot/tree/68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5) | `68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5` | exFAT compatibility branch |
| [AOSP AVB](https://android.googlesource.com/platform/external/avb/) | avbtool 1.2.0 · SHA-256 `1f1fddd2764eba76dc659415406062251edcf2eb6b4e83b0f01d0224cd631281` | Optional local packaging and tests only. Original file and license retained. |

## Read the patch groups in order

The series groups the difference between a clean baseline and the final tree by directory. It does not invent historical commits or authors. A group can combine changes and may not build independently.

| Order | Entries | Main changes |
| --- | ---: | --- |
| 01 | 7 | Compiler tools, linking and build rules |
| 02 | 23 | cpuset prefix support, kernel interfaces and exFAT |
| 03 | 49 | Audio drivers and associated Kbuild files |
| 04 | 5 | DSI panel, fingerprint high brightness and display path |
| 05 | 9 | Read-only driver volume, mappings and early load observation |
| 06 | 54 | Board DTS, Trusty, sensors, platform and related changes |

The configuration is in `configs/cepheus.config`. A structured manifest lists driver names, dependencies and aliases. The scripts generate modules, the compressed volume, C headers and assembly data in the build directory for the second link.

## Licenses and distribution checks

Keep the [kernel COPYING file](../../../source/kernel/COPYING), file-specific SPDX identifiers, exceptions, author credits, third-party notices and [AVB license](../../../source/third_party/avb/LICENSE). Existing code in patches keeps its original terms. See [current licensing](LICENSE.md) for the original tools and documentation, whose terms were still pending when RC1 was packaged.

Review licenses, attribution and third-party boundaries for ports and additions. For binaries, identify the matching complete source, configuration and generation tools. Exclude personal templates, private firmware and calibration data, MIUI, Magisk, rootfs images, APKs, logs and credentials. See the [review of embedded upstream data](REVIEW.md).

The upstream sources contain their own `.gitignore` and `.gitattributes`. Check every regular file and symlink against the inventory in a clean Linux filesystem, run `scripts/verify.py` after a fresh checkout and rebuild. Never publish a development workspace directly.

---

Next · [Reconstruct RC1 sources from upstream archives](RECONSTRUCT.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
