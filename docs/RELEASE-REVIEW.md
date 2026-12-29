# RC1 公开前复核 · Release review

[中文首页](../README.md) · [English](i18n/README.en.md) · [复编和模拟测试](STATUS.md) · [上游重建](RECONSTRUCT.md) · [许可范围](../LICENSE.md)

**2026-12-29 · 建议暂缓直接公开现有完整仓库和预编译附件。** 可以先整理不含上游完整源码树和成品内核的补丁版。开源代码与把刷机包定为稳定版需要分别判断。整理代码或翻译不需要在真机写入分区。

## 逐项判断

| 范围 | 本轮核对结果 | 公开前的处理 |
| --- | --- | --- |
| 原创工具与文档 | 独立原创工具采用 MIT，原创文档和翻译采用 CC BY 4.0。内核、补丁及第三方代码按各自条款处理 | 下个发布包应随附[许可说明](../LICENSE.md)、适用许可全文、第三方声明及署名。RC1 快照中“待确认”字样见根目录说明 |
| 文件和历史 | 对本轮修改前 3 次提交的 70,458 个不同 Git 文件对象做特征扫描。未命中这次选取的个人路径、设备信息、私钥及常见令牌特征。核对了提交者的 GitHub 隐私邮箱 | 发布前再看最终提交、分支、标签、附件和协作记录。扫描只覆盖已设定特征 |
| 来源和重建 | 4 份原始归档校验通过。6 组补丁共 147 个文件条目。回放得到 70,841 个内核条目和 2,815 个 WLAN 条目，与固定源码树一致 | 确认各文件的来源、许可、改动声明及日期，保留[来源表](../source/docs/SOURCES.md)和对应源码 |
| 已上传附件 | 六个附件的字节数和 SHA-256 与 GitHub 一致。四个 ZIP 的内部清单通过。开发版解包后与 Git 版比对一致 | 保持版本标签、[校验清单](../releases/v1.0.0-rc1/SHA256SUMS)与原始附件对应。不要让旧下载链接指向改过的文件 |
| 安装器 | 用 Installer-Source ZIP 与已锁定的 Prebuilt ZIP 离线重建，Magisk ZIP 与原件逐字节相同 | 模块短描述与预检提示的备份时机不同。现在按[安装说明](MAGISK.md)在首次重启前导出并核验。下次打包应同步更新短描述并重新验证 |
| 真机 | 维护者已在小米 9 上验证 RC1 内核，MIUI 启动和日常使用正常。修订版 2 安装器的写入与回滚仅在模拟环境验证 | 直装包保留实验版提示。按[验收表](../notes/docs/validation.md)记录实际安装、冷启动、恢复和硬件回归 |

## 从补丁包重新编译

本次复核还在内存盘里从独立的补丁候选包开始，不使用现成检出的内核或 WLAN 树。两份 GitHub 归档按完整摘要核对，两份 AOSP 归档使用重新取得的快照。依次运行[还原工具](../tools/reconstruct.py)、`bash build.sh check` 和完整构建，期间没有连接手机。

- 还原后通过 73,648 个普通文件、45 个符号链接及 404 个可执行文件权限检查。另测已有目录、错误位置、内容和权限变化、重复路径、链接、越界路径、归档变动和补丁变动共 9 类异常输入，均按预期被拒绝。
- Ubuntu 22.04、Clang / LLD 14、`JOBS=9` 下完整构建阶段耗时 555 秒。34 个模块与 4 个索引逐文件摘要和 Prebuilt 一致。导入检查 3,243 项、导出 12,744 项、4 份 DTB 检查及模拟启动镜像封装自测通过。
- 编译日志中 `warning:` 出现 847 次，包含重复编译输出，未逐项去重或定级。驱动卷和 `Image-dtb` 的摘要与预编译版不同。本次结果不能证明逐字节复现，不能直接替换固定载荷，也没有验证真机启动。差异背景见[构建记录](STATUS.md)。

| 对照项 | SHA-256 |
| --- | --- |
| 本地补丁候选 ZIP，未作为 RC1 附件发布 | `7ccf88bbe7610da19c7eb288ca7a484c3cf5392a3cdb2bdac453307d04bf6a4f` |
| 由该候选包重新构建的 `Image-dtb` | `96637b1edb36a38a454e0b8d6c8917f41895510c55b0e1f80c2f4f152718500f` |
| RC1 预编译 `Image-dtb` | `ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8` |

## 审核补丁时从哪里看

[147 个文件的逐项对照表](PATCHES.tsv)列出相对于固定内核基线的新增与修改、基线和最终内容摘要，以及在其他固定上游中找到的相同文件。表中 `kernel` 表示 SM8150 基线，`dtc` 和 `libufdt` 表示补齐的两个 AOSP 子树。其他来源为[固定版本表](../source/docs/SOURCES.md)中的 MiCode Android R、MiCode audio-kernel 和 linux-exfat-oot。

| 补丁组 | 相对基线新增 | 相对基线修改 | 结果与其他参考源逐字节一致 |
| --- | ---: | ---: | ---: |
| 01 · 构建 | 0 | 7 | 0 |
| 02 · 容器与文件系统 | 16 | 7 | 16 |
| 03 · 音频 | 32 | 17 | 33 |
| 04 · 显示 | 1 | 4 | 0 |
| 05 · 驱动卷 | 7 | 2 | 0 |
| 06 · 平台 | 37 | 17 | 42 |
| 合计 | 93 | 54 | 91 |

- “一致”按最终文件完整内容比较。部分 Makefile 在多个目录有同一内容，表中并列候选路径。没有完整匹配不能据此判定原创。SPDX 列只记录是否出现标识，不作权属判断。
- 4 份新增文件在参考源中有同名或对应路径，内容不同。请复核 exFAT 的 Kconfig、tas256x 的 Kbuild、音频消息队列和接近传感器的具体改动及原有声明。例如，[MiCode 的 xlogchar.c](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/0c9888aa2373958ae38787ed84b803701f73f0a1/drivers/char/xlogchar.c)有原作者声明，[本项目同名文件](../source/kernel/drivers/char/xlogchar.c)采用不同实现并标有 GPL-2.0-only。应根据移植记录确认是否需要额外保留上游署名。
- 其余 8 个相对基线新增的文件主要用于驱动卷、早期加载和指纹显示。应与内核改动一起审查。不要把这些文件归入独立 MIT 工具。
- 2026-12-29 是这次核对及 RC1 组装日期。它不能替代每个文件实际改动日期的记录。

## 影响公开范围的具体文件

这些是需要进一步确认的分发条件，不构成侵权判断。上游版本为 [kmou424 SM8150 `073dc077f092`](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098)。下列文件和原始归档逐字节一致，六组移植补丁没有修改它们。

1. [QCA6390 头文件](../source/kernel/drivers/staging/fw-api/hw/qca6390/v1/tlv_tag_def.h)的文件开头同时含有允许复制分发的文字和限制披露的声明。[上游文件](https://github.com/kmou424/android_kernel_xiaomi_sm8150/blob/073dc077f092daafa947b85fd87b0a5516339098/drivers/staging/fw-api/hw/qca6390/v1/tlv_tag_def.h)也保留两段文字。建议向上游确认适用条款，或选择不再分发该文件及其历史的方式。不能仅靠删除声明来解决。
2. [触控固件目录](../source/kernel/firmware/)含 `st_fts_f1.ftb.ihex`、`goodix_gt9886_cfg_f11.bin.ihex` 和 `goodix_gt9886_fw_f11.bin.ihex`。对应[构建规则](../source/kernel/firmware/Makefile)和[配置](../source/configs/cepheus.config)启用了 ST FTS，未启用 Goodix GTX8。将 Intel HEX 按地址还原后，在 Magisk 和 Prebuilt 两包相同的 `Image-dtb` 中均找到完整的 109,012 字节 ST 数据。其 SHA-256 为 `d36f5b2eee2b2a5faa2720f41ba187cc42933ed88f86392f135891089dc77dc6`。没有匹配到两份 Goodix 数据的完整连续字节。原始目录没有单独列出这三份数据的分发条款。
3. 源码中还有上游嵌入式数据，例如 [FTS 固件数组](../source/kernel/drivers/input/touchscreen/fts_521/fts_fw.h)、[触控测试数据](../source/kernel/drivers/input/touchscreen/fts_521/fts_limits.h)和[无线充电控制器数据](../source/kernel/drivers/power/supply/rx1618.h)。完整源码发行前应一并复核。**没有打包 MIUI ROM 或个人 boot** 与 **没有包含任何硬件固件** 是不同的判断。

依据[内核许可说明](https://docs.kernel.org/process/license-rules.html)和 [GPL 第 2 版](https://spdx.org/licenses/GPL-2.0-only.html)第 2、3 条，发布前还应逐项检查修改标记、变更日期及二进制对应源码和构建材料。独立工具的 MIT 授权不涵盖这些上游内容。具体权利边界请以文件条款和权利方确认为准。

## 两条发布路径

**优先考虑仅发布补丁与工具。** 从空目录按文件清单组装，不带现有 Git 历史、RC1 标签、完整内核和 WLAN 树、预编译包及本机资料。附上配置、补丁、还原工具、许可、来源和清单。由使用者自行取得固定上游输入，按[重建指南](RECONSTRUCT.md)复原。发布前仍须复核补丁引用的代码、条款与改动记录。独立检查最终归档，不要直接公开本仓库来代替这一步。

**如要公开完整仓库。** 先取得上述待核查文件的明确分发依据，或重新组织不含这些内容及其历史的发行版本，再重做源码和二进制验证。仅在最新提交删除文件不会清除旧提交和已有附件。对外切换前查看 [GitHub 的可见性说明](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility)。

**如要发布稳定安装包。** 用预定发布的确切内核和安装器版本记录真机预检、外部备份、写入读回、冷启动、MIUI 驱动、容器与外部恢复结果。未完成前保留明确的实验版提示。不要为补文档而在日常主力手机上试写。

## English summary

Hold the full repository and the binary packages for a redistribution review. The upstream QCA6390 header contains conflicting notices. The full tree also contains hardware data, including a 109,012-byte ST touchscreen image embedded in both prebuilt kernel packages. The original licenses of third-party files remain in effect.

A narrower option is a new, history-free distribution of the reviewed patches, configuration, build tools, notices and [reconstruction instructions](RECONSTRUCT.md). Recipients obtain the upstream archives separately. Check the patches and their modification notices independently. Reconstruction and compilation from the separate patch kit passed. All 34 modules and 4 indexes matched the prebuilt artifacts. The kernel payload and volume digests differed. The installer ZIP rebuilt from the pinned kernel was byte-identical. The maintainer has since tested the RC1 kernel on a Mi 9. MIUI booted and ran normally. The Magisk installer still needs separate on-device write and recovery tests.
