<h1 align="center">小米 9 上的 Debian · 保留 MIUI</h1>

<p align="center"><strong>Xiaomi Mi 9 (cepheus) · MIUI 12.5 · Droidspaces · Debian ARM64</strong></p>

<p align="center">
  <a href="docs/i18n/README.en.md">English</a> ·
  <strong>简体中文</strong> ·
  <a href="docs/i18n/README.tr.md">Türkçe</a> ·
  <a href="docs/i18n/README.ja.md">日本語</a> ·
  <a href="docs/i18n/README.id.md">Bahasa Indonesia</a> ·
  <a href="docs/i18n/README.pt-BR.md">Português</a> ·
  <a href="docs/i18n/README.fr.md">Français</a>
</p>

小米 9 照常启动 MIUI，Debian 在后台运行。在电脑上用 SSH 管理服务，通过 VNC 打开中文 XFCE 桌面。这个仓库记录了内核适配、开机驱动加载和容器部署的完整过程，并提供配套源码、补丁与工具。实机笔记还记录了 Docker 的运行情况和 Adreno 640 的 OpenGL 硬件加速测试。

**[中文文档目录](docs/i18n/zh/INDEX.md)** · [下载 RC1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/tag/v1.0.0-rc1) · [安装与恢复](docs/MAGISK.md) · [配套软件下载](#配套软件下载) · [本机编译](source/docs/BUILD.md) · [实机开发笔记](notes/README.md) · [验证记录](docs/STATUS.md) · [公开前复核](docs/RELEASE-REVIEW.md)

**小米 9 真机实测通过**　维护者在国行小米 9（`cepheus`，MIUI `V12.5.6.0.RFACNXM`）上测试了 RC1 内核 `4.14.190-perf-mi9ds`。MIUI 启动、指纹解锁、蜂窝信号、Wi-Fi 连接和通话均正常，日常使用未发现异常。

**RC1 kernel tested on a Xiaomi Mi 9.** MIUI booted normally. Fingerprint unlock, cellular reception, Wi-Fi and calls worked in daily use.

> [!WARNING]
> **写入 `boot` 可能导致手机无法启动。** Magisk 直装包的写入和故障回滚仅在模拟器中验证。已换过内核、没有经核验的机外备份，或无法通过 USB Fastboot 恢复时，请勿写入。
>
> **Before writing `boot`**, verify your off-device backup and USB Fastboot recovery options. The Magisk installer’s write and rollback tests used a simulator.

## 先选入口

**只想跑 Debian？** 先看 Droidspaces 的内核检查结果。已有兼容内核和 root 的设备可直接看[配套软件下载](#配套软件下载)，无需重复写入 `boot`。

| 我想做什么 | 下载或打开 | 第一步 |
| --- | --- | --- |
| 普通用户 · 手机端安装 | [Magisk 直装 ZIP · 20.70 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | [核对手机、备份与恢复](docs/MAGISK.md)。只选这个原样 ZIP，无需自己提供 boot |
| 开发者 · 离线编译或修改 | [开发版 ZIP · 212.45 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | 解压外层 ZIP，保留内层源码归档，进入开发版目录运行 `bash build.sh check` |
| 已能启动 Droidspaces | [Debian 部署指南](source/docs/DEPLOY.md) · [桌面与 GPU 笔记](notes/docs/debian-notes.md) | 可直接从容器环境与服务检查开始 |
| 在 Anland 的 KDE 托盘管理手机 Wi-Fi | [Wi-Fi 桥接工具与安装说明](tools/mi9-wifi/README.md) | 已运行 Debian 和 Anland KDE。可扫描附近热点，并使用 MIUI 的无线连接 |
| 想在电脑上生成个人镜像 | [Windows 预编译包 · 20.71 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | [使用个人 Magisk 模板](docs/WINDOWS.md)。此包不在手机上安装 |

[发布文件校验清单](releases/v1.0.0-rc1/SHA256SUMS) · [安装器源码 ZIP](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) · [Windows 可选备份导出工具](tools/magisk/BackupOnly.ps1) · [校验下载文件和工具对应表](tools/README.md)

## 直装包支持范围

| 条件 | 要求 |
| --- | --- |
| 手机 | 小米 9 标准版 `cepheus`，骁龙 855。9 SE 和 9 Pro 5G 不适用 |
| 固件 | 国行 MIUI `V12.5.6.0.RFACNXM`，Android 11，ARM64，已解锁 Bootloader |
| 起点 | 原厂内核 `4.14.180-perf-gb24d113`，正式版 Magisk 31.1 已正常工作 |
| 结果 | RC1 内核 `4.14.190-perf-mi9ds`，保留本机 Magisk ramdisk 和 MIUI |
| 布局 | 非 A/B，`boot` 为 128 MiB。准备好本机的 USB Fastboot 恢复环境 |
| 不随包提供 | MIUI 固件、个人 boot、Magisk 应用、Droidspaces、Debian 根文件系统及第三方 APK |

在 Magisk 模块页选择直装包时只预检并备份。**先把 `boot-before.img` 复制到电脑，核对大小（134217728 字节）和 SHA-256，再正常重启以激活模块。** 首次点「操作」会显示警告。3 至 90 秒内再次点击并通过检查后会写入 `boot`。**移除模块不会恢复原内核。** 写入前请读完[安装与恢复步骤](docs/MAGISK.md)。

## 配套软件下载

**已有可用的 Magisk 和兼容内核时**，按本项目跑 Debian 只需准备 Droidspaces 和一份 Debian 镜像。想在手机上看 XFCE 桌面，再装 AVNC。RC1 不附带下表中的 APK 或系统镜像。

点击项目名查看源码，点击版本号进入原作者的发布页，在 **Assets** 中选对应文件。表中列出本次记录的版本，其他版本需另行验证。

| 上游项目 | 版本与文件 | 什么时候需要 |
| --- | --- | --- |
| [Droidspaces](https://github.com/ravindu644/Droidspaces-OSS) | [7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) · `Droidspaces-universal-v7.6.0.apk` | 在 Android 上管理容器。首次使用按[官方安装指南](https://www.droidspaces.org/docs/installation-android.html)授权并安装后台组件 |
| [Droidspaces rootfs](https://github.com/Droidspaces/Droidspaces-rootfs-builder) | [20261227-045649](https://github.com/Droidspaces/Droidspaces-rootfs-builder/releases/tag/v20261227-045649) · Debian 13 XFCE ARM64 | 在 Droidspaces 中导入一次。已有 Debian 容器可跳过 |
| [AVNC](https://github.com/gujjwal00/avnc) | [3.3.1](https://github.com/gujjwal00/avnc/releases/tag/v3.3.1) · `AVNC-3.3.1.apk` | 手机连接 Debian 里的 TigerVNC 桌面。只用 SSH 可跳过 |
| [Magisk](https://github.com/topjohnwu/Magisk) | [31.1](https://github.com/topjohnwu/Magisk/releases/tag/v31.1) · `Magisk-v31.1.apk` | RC1 直装前须已取得 root。仅安装 APK 不满足条件，详见[安装与恢复](docs/MAGISK.md) |
| [Anland](https://github.com/SuperTurtleDev/anland) | [5.24](https://github.com/SuperTurtleDev/anland/releases/tag/5.24) · `Anland-v5.24.apk` | 可选的 [Wayland 方案](https://www.droidspaces.org/docs/anland.html)，XFCE + VNC 不需要 |
| [Tessera Linux](https://github.com/daryan044/tessera-linux) | [0.10.0](https://github.com/daryan044/tessera-linux/releases/tag/v0.10.0) · `tessera-v0.10.0.apk` | 独立的 Linux 方案。只运行一套 Droidspaces Debian 时跳过 |

**镜像怎么选？** 在 Droidspaces 的「Repository」中选择 Debian 13 XFCE（`aarch64`），或从上表的发布页手动下载并导入，两种方式选一种。应用仓库的版本会更新。要复现本次环境，请认准以下文件。

```text
Debian-13-XFCE-Droidspaces-rootfs-aarch64-20261227-v20261227-045649.tar.xz
SHA-256  2166d5e4d64c6693c369c1e7b3b93b5271a3078af09d1721b6ca5da011c9c978
```

容器启动后，按 [Debian 部署指南](source/docs/DEPLOY.md)配置 SSH 和桌面。电脑端可用 [OpenSSH](https://www.openssh.com/) 和 [TigerVNC Viewer](https://github.com/TigerVNC/tigervnc/releases)，连接方式见[实机笔记](notes/docs/debian-notes.md)。

## 从 Git 仓库构建

参考系统为 Ubuntu 22.04 x86_64 或 WSL 2，Clang / LLD 14，Python 3.10+。先按[构建环境说明](source/docs/BUILD.md)安装工具，预留至少 12 GiB。请在 Linux 文件系统中克隆。内核含有 Windows 保留文件名（例如 `aux.c`）以及符号链接，直接检出到 NTFS 可能失败。WSL 2 用户请在 Linux 家目录中运行下方命令。

```bash
cd "$HOME"
git clone --branch v1.0.0-rc1 --depth 1 https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces.git mi9-rc1
cd mi9-rc1
bash build.sh check
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

`check` 会核对源码清单、链接、执行位与依赖。完整构建会编译内核和独立 WLAN，生成驱动卷，再次链接并用模拟 ramdisk 测试封装。全程不连接手机。默认输出目录为 `$HOME/mi9-rc1-out`，必须尚不存在。自行修改源码后，改用新的 `OUT` 并运行 `bash build.sh edited`。

输出目录下的 `dist/Image-dtb` 只是内核组件，缺少 Android 启动头和个人 ramdisk，**禁止直接刷入**。可以先阅读 `dist/build.json` 与 `dist/SHA256SUMS`。开发版 ZIP 自带独立入口，支持 `check`、`extract`、`edited` 和完整构建。GitHub 自动生成的 Source code ZIP 不等同于开发版。

## 工程导航

| 位置 | 内容 |
| --- | --- |
| [内核](source/kernel/) · [WLAN](source/wlan/) | 已应用移植改动的内核和独立 Wi-Fi 驱动源码 |
| [配置](source/configs/cepheus.config) · [六组补丁](source/patches/series) · [从上游重建](docs/RECONSTRUCT.md) | 容器、音频、显示、模块卷和平台适配。补丁已合入，不要重复应用 |
| [构建脚本](source/scripts/build.sh) · [驱动卷生成器](source/scripts/volume.py) | 编译、模块符号核对、早期驱动卷和设备树检查 |
| [部署工具](source/deploy/) · [SSH 示例](source/deploy/ssh-config.example) | Debian 桌面服务、VNC、SSH 转发和 GPU 检查 |
| [Magisk 安装器](tools/magisk/) · [Windows 工具](tools/windows/) · [Python 入口](tools/portable/) | 查看各发布包的实现和重建方式 |
| [工程复盘](notes/README.md) · [核对清单](notes/docs/validation.md) | 从原厂模块不兼容到解决 MIUI 启动提示，再到容器和桌面验收 |

原系统与容器共用内核。为了保留 MIUI 的驱动加载顺序，项目把同一轮构建的 34 个模块和 4 个索引装入只读卷。WLAN 保持模块化。为兼顾 Android 兼容矩阵和容器，保留 IPC 命名空间与 POSIX 消息队列，关闭 System V IPC。依赖 System V IPC 的应用须另行评估。

## 许可和反馈

[许可范围](LICENSE.md) · [上游版本和补丁来源](source/docs/SOURCES.md) · [内核 COPYING](source/kernel/COPYING) · [安装器第三方许可](tools/magisk/licenses/)

`zeyouwang` 的原创独立工具采用 [MIT](LICENSES/MIT.txt)，原创文档和译本采用 [CC BY 4.0](LICENSES/CC-BY-4.0.txt)。内核、衍生补丁和第三方组件沿用各自许可。上游硬件固件和一个驱动头文件仍需核对再分发条件，详见[公开前复核](docs/RELEASE-REVIEW.md)。

欢迎[提交修正或反馈](CONTRIBUTING.md)。请提供设备代号、固件、内核版本、软件版本、执行阶段和脱敏错误摘要。请勿上传个人启动镜像、日志原件、口令、私钥或设备标识。
