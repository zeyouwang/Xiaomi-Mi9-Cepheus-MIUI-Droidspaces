# License scope

[English home](../README.en.md) · [Documentation](INDEX.md)

This repository contains work from multiple sources. Check the origin of each file. These grants cover **only the original contributions that zeyouwang is entitled to license**. Upstream code, trademarks, firmware, data and other third-party works retain their terms.

## Original tools and documentation

| Scope | License |
| --- | --- |
| The independent original root-level `build.sh`, original programs and scripts under `tools/`, and independent original tools and examples in `source/scripts/`, `source/deploy/` and `source/tests/` | [MIT](../../../LICENSES/MIT.txt) · Copyright (c) 2026 zeyouwang |
| Original text and diagrams in project overviews and translations, guides, field notes, validation reports, maintenance and contribution instructions | [CC BY 4.0](../../../LICENSES/CC-BY-4.0.txt) · © 2026 zeyouwang |

Independent original code examples in the documentation also use MIT. Keep the copyright and permission notice. When reusing documentation, give credit, link to the original and the license, identify changes and retain applicable notices. An example is “zeyouwang, [Debian on the Mi 9](../README.en.md), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), translated and excerpted.” Describe the changes you actually made.

## Kernel and third-party works

- The [Linux kernel](../../../source/kernel/COPYING) as a whole uses GPL-2.0-only. File-specific terms and exceptions, WLAN drivers, ports and [patches](../../../source/patches/series) retain their applicable terms. They are outside the independent MIT tools.
- The [source inventory](SOURCES.md), [AVB license](../../../source/third_party/avb/LICENSE) and [installer dependency notices](../../../tools/magisk/licenses/) retain upstream information. Third-party packages, static libraries, copied or adapted upstream code, license texts and quotations are outside the table above.
- See the [release review](REVIEW.md) for hardware firmware and certain driver headers. Availability from upstream does not grant the maintainer the right to relicense them. The respective projects supply external applications and system images.
- These terms also cover the original contributions listed above as shipped in `v1.0.0-rc1`. Original archives, manifests and tags remain unchanged for checksum consistency. A pending-license message describes the situation when RC1 was packaged. Include applicable licenses and notices when redistributing.

---

Next · [Contributing to the project](CONTRIBUTING.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
