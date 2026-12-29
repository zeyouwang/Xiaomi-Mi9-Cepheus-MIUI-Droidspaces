# 许可范围 · Licensing

本仓库包含多个来源的作品。先按文件的来源判断适用许可。以下授权只覆盖 **zeyouwang 有权授权的原创部分**，不更改上游代码、商标、固件、数据和其他第三方作品的条款。

## 原创工具与文档

| 范围 | 许可 |
| --- | --- |
| 独立编写的根目录 `build.sh`、`tools/` 中的原创程序和脚本、`source/scripts/`、`source/deploy/`、`source/tests/` 中的独立原创工具及示例代码 | [MIT](LICENSES/MIT.txt) · Copyright (c) 2026 zeyouwang |
| 原创的项目首页和译本、使用指南、实机笔记、验证报告、维护与贡献说明中的文字和原创图表 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) · © 2026 zeyouwang |

文档中可独立使用的本项目原创代码示例也采用 MIT。再利用文档时请注明作者、原文链接和许可，说明所作修改，并保留适用的声明。署名示例可写为「zeyouwang，[小米 9 上的 Debian](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，已翻译并节选」。请按实际情况写明修改。

## 内核与第三方内容

- [Linux 内核](source/kernel/COPYING)整体按 GPL-2.0-only 提供。原文件、例外、WLAN 驱动、移植代码及对应[补丁](source/patches/series)遵循各自适用条款。不得把这些代码视为本项目的 MIT 工具。
- [来源清单](source/docs/SOURCES.md)、[AVB 许可](source/third_party/avb/LICENSE)和[安装器依赖声明](tools/magisk/licenses/)保留上游信息。上表不涵盖第三方依赖包、静态库、复制或改编的上游代码、第三方许可文本和引文。
- 硬件固件与特定驱动头文件另见[公开前复核](docs/RELEASE-REVIEW.md)。能够从上游下载文件不代表项目维护者可以替其授予新许可。外部应用和系统镜像由对应项目提供。
- 此说明也明确适用于本项目在 `v1.0.0-rc1` 中随附的上述原创部分。为保证校验一致，原始归档、清单和标签保持不变。其中「许可待确认」是制作 RC1 时的状态。再分发时请带上适用的许可与声明。

## English

This repository contains works from multiple sources. **Only the original contributions that zeyouwang is entitled to license** are covered by these grants. They also cover those contributions as shipped in `v1.0.0-rc1`. The checksummed RC1 snapshots still record that a decision was pending at packaging time.

- **[MIT](LICENSES/MIT.txt)** applies to the project's independent original programs, scripts and code examples in `build.sh`, `tools/`, `source/scripts/`, `source/deploy/`, `source/tests/` and the documentation. Retain the copyright and permission notice.
- **[CC BY 4.0](LICENSES/CC-BY-4.0.txt)** applies to original documentation, translations and diagrams. Credit zeyouwang, link to the [project](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces) and [license](https://creativecommons.org/licenses/by/4.0/), indicate changes and preserve applicable notices.
- The [Linux kernel](source/kernel/COPYING) as a whole is GPL-2.0-only. Respect file-specific terms and exceptions, including those for WLAN, ports and patches. Third-party software, firmware, embedded data, dependencies and notices retain their terms. See [sources](source/docs/SOURCES.md), [AVB](source/third_party/avb/LICENSE), [installer notices](tools/magisk/licenses/) and [items under review](docs/RELEASE-REVIEW.md). No trademark or third-party rights are granted here.
