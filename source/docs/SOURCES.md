# 来源、改动与发布范围

`kernel/` 包含已合并改动的 4.14.190 源码，已填充两处构建工具子目录。`wlan/` 是独立构建所用的驱动源码。不要在已合并的树上再应用补丁。原始上游文件的作者、版权、邮件地址和许可声明按原文保留。

| 组件 | 固定版本 | 使用范围 |
| --- | --- | --- |
| [kmou424 SM8150](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) | `073dc077f092daafa947b85fd87b0a5516339098` | 内核基线与 cepheus 支持 |
| [AOSP dtc](https://android.googlesource.com/platform/external/dtc/+/b9548b70742ac3557a5dd3f71a18da5650c5dbed/) | `b9548b70742ac3557a5dd3f71a18da5650c5dbed` | `scripts/dtc-aosp/dtc` |
| [AOSP libufdt](https://android.googlesource.com/platform/system/libufdt/+/f8f692c41cf84097412c22ea4820b3a11f81facc/) | `f8f692c41cf84097412c22ea4820b3a11f81facc` | `scripts/ufdt/libufdt` |
| [MiCode WLAN](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | `31ccc834535a82eaa9ef7134a8ee1d9eeafe8129` | fw-api、qca-wifi-host-cmn、qcacld-3.0，未引入独立 utils 目录 |
| [MiCode Android R](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/0c9888aa2373958ae38787ed84b803701f73f0a1) | `0c9888aa2373958ae38787ed84b803701f73f0a1` | 选取 Trusty、平台接口、IIO 与显示等改动 |
| [MiCode audio-kernel](https://github.com/MiCode/vendor_qcom_opensource_audio-kernel/tree/157b7d8774cd439ec1f45d02dd9c889e3c330d40) | `157b7d8774cd439ec1f45d02dd9c889e3c330d40` | 选取同平台音频源文件 |
| [linux-exfat-oot](https://github.com/namjaejeon/linux-exfat-oot/tree/68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5) | `68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5` | exFAT 兼容分支 |
| [AOSP AVB](https://android.googlesource.com/platform/external/avb/) | avbtool 1.2.0，SHA-256 `1f1fddd2764eba76dc659415406062251edcf2eb6b4e83b0f01d0224cd631281` | 仅用于可选的本地封装和测试，保留原文件与许可 |

## 逐组阅读补丁

补丁来自干净基线与最终源码的差异，依目录归组，没有虚构原始开发提交或作者。目录组内可能包含多个改动，单组不保证能编译。

| 顺序 | 条目 | 重点 |
| --- | ---: | --- |
| 01 | 7 | 编译工具、链接和构建规则 |
| 02 | 23 | cpuset 前缀兼容、内核接口与 exFAT |
| 03 | 49 | 音频驱动及相关 Kbuild |
| 04 | 5 | DSI 面板、指纹高亮控制和显示路径 |
| 05 | 9 | 只读驱动卷、设备映射、早期加载观察 |
| 06 | 54 | 板级 DTS、Trusty、传感器、平台及其余配套改动 |

`configs/cepheus.config` 单独提供。驱动名、依赖及别名保存在结构化清单中。生成的模块、压缩卷、C 头和汇编数据由脚本在构建目录生成。框架将在第二次链接时使用它们。

## 许可和发布检查

保留 [内核 COPYING](../kernel/COPYING)、各文件 SPDX 标识、例外、作者信息、第三方许可和 [AVB 许可说明](../third_party/avb/LICENSE)。补丁中原有代码仍保留各自来源。未给全部组件套用统一许可证。独立新增的工具与文档尚待维护者确认对外许可，当前按本地候选包管理。

发布前复核移植文件和新增代码的许可、上游署名以及第三方界限。若另行分发编译产物，要能定位对应版本的完整源码、配置和生成工具。不要一并分发个人设备模板、固件、校准数据、MIUI、Magisk、rootfs、APK、日志或登录材料。

源码库内嵌有来自上游的 `.gitignore` 和 `.gitattributes`。初次入库时不能只根据默认忽略规则判断文件齐全。请在 Linux 文件系统使用干净目录，按清单核对所有普通文件和符号链接，在全新检出目录运行 `scripts/verify.py` 并复编。禁止把构建工作区直接当成发布目录。
