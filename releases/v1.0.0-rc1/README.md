# 小米 9 · 保留 MIUI 运行 Droidspaces

面向小米 9 标准版 `cepheus` 的内核与构建工具。使用国行 MIUI `V12.5.6.0.RFACNXM`、Android 11。配套内核为 `4.14.190-perf-mi9ds`。

**小米 9 真机实测**　维护者已使用本页发布的 RC1 内核。MIUI 启动、指纹解锁、蜂窝信号、Wi-Fi 连接和通话均正常，日常使用未发现异常。

**Tested on a Xiaomi Mi 9.** MIUI booted normally. Fingerprint unlock, cellular reception, Wi-Fi and voice calls all worked as expected, with no issues reported in daily use.

> [!WARNING]
> Magisk 直装包仍为实验版。写入和故障回滚仅在模拟器中验证，尚未在真机上演练从外部备份恢复。请先核对机型和固件，验证机外备份并确认能通过 USB Fastboot 恢复。已换内核的设备不适用直装包。卸载模块无法恢复原来的 `boot`。
>
> The Magisk installer remains experimental. Its write and rollback tests used a simulator. Keep a verified external backup and a USB Fastboot recovery option. Do not install over a custom kernel.

## 选择文件

| 文件 | 适用情况 |
| --- | --- |
| [Mi9-Cepheus-RC1-Magisk.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | 手机端直装，安装器修订 2。正式版 Magisk 31.1 已生效，原厂内核须为 `4.14.180-perf-gb24d113`。无需准备个人 boot 作为输入 |
| [Mi9-Cepheus-RC1-Developer.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | Linux 或 WSL 2 开发版，含完整内核和独立 WLAN 源码、6 组补丁、部署工具、Windows 源码与离线编译入口 |
| [Mi9-Cepheus-RC1-Prebuilt.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | Windows 预编译工具及 Python 命令行工具。使用本人的 Magisk 模板在电脑上生成个人镜像 |
| [Mi9-Cepheus-RC1-Installer-Source.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) | Magisk 安装器源码与静态构建依赖，复编时配合 Prebuilt ZIP。此文件不能刷入 |
| [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1) | 可选 Windows USB 备份导出脚本，使用已有的 ADB 工具，只读取模块备份 |
| [SHA256SUMS](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS) | 上述五个文件的 SHA-256，另有[仓库内副本](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/blob/v1.0.0-rc1/releases/v1.0.0-rc1/SHA256SUMS) |

## 使用前请读

- **手机端**　先看[安装、备份与恢复](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/blob/main/docs/MAGISK.md)。仅 Magisk ZIP 可从面具模块页直接安装。安装阶段只预检和备份，外存核验后重启以激活模块。首次点「操作」会提示风险，3 至 90 秒内再次点击并通过检查后才写入 boot。
- **开发者**　把开发版外层 ZIP 解开，保留内层源码归档原样，按所附 README 运行 `bash build.sh check`。GitHub 自动生成的 Source code 压缩包和这里的开发版工具包结构不同。
- **Linux 环境**　安装包不会替你安装 Droidspaces、Debian 或桌面。另见 [Debian 部署](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/blob/v1.0.0-rc1/source/docs/DEPLOY.md) 与 [实机笔记](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/blob/v1.0.0-rc1/notes/README.md)。

[验证范围](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/blob/main/docs/STATUS.md) · [源码与补丁](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/tree/v1.0.0-rc1/source) · [上游与许可](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/blob/v1.0.0-rc1/source/docs/SOURCES.md)
