# 发布包与对应源码

下文中的内核安装包对应同一个 [RC1 版本](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/tag/v1.0.0-rc1)。Git 仓库保留展开后的源文件，下载版附带运行所需的目录结构。不要把个人 boot 放在仓库或提交记录里。

## 核对下载文件

在 Git 仓库根目录，给出想检查的一个或多个文件路径。保留原始文件名。工具使用 Python 3.10+ 标准库，先检查[仓库中的清单](../releases/v1.0.0-rc1/SHA256SUMS)，再核对每个 ZIP 内的文件清单，全程只读。

```bash
python3 -I tools/check-downloads.py "$HOME/Downloads/Mi9-Cepheus-RC1-Magisk.zip"
```

Windows 可以使用 `py -3 -I tools\check-downloads.py` 加文件路径，或用 `Get-FileHash` 对照清单。哈希用于核对下载内容，不能代替来源验证和真机测试。

## 从上游重新核对源码

完整 Git 版可直接构建。若要回放原始补丁，尤其是重新下载的 AOSP 归档只因时间戳导致整体摘要变化时，请阅读[上游归档与离线重建](../docs/RECONSTRUCT.md)。[重建脚本](reconstruct.py)验证上游内容、源码清单和执行权限，要求全新目标目录。它不改动已检出的 `source/`。

## 工具如何组合

| 用途 | 对应源码 | 所需输入 |
| --- | --- | --- |
| Git 检出后构建 | [仓库入口](../build.sh)、[内核与 WLAN 构建](../source/scripts/build.sh) | 完整仓库、Linux 构建环境 |
| 离线开发版 ZIP | [开发版入口](developer/build.sh) | 开发包里的 `cepheus-miui-droidspaces-src-rc1.tar.gz`，保留在脚本同目录 |
| Windows 本地封装 | [C# 源码](windows/Mi9Boot.cs)、[编译命令](windows/build-windows.cmd) | .NET Framework 编译器、预编译包中的 `dist` 和本人的模板 |
| Python 本地封装 | [Python 脚本](portable/make-image.py) | 预编译包中的 `dist`，可选的 `third_party/avb` |
| 重建手机端直装包 | [安装器源码与说明](magisk/README.md) | 已核验的 Prebuilt ZIP、ARM64 交叉编译器和随附静态依赖 |
| 导出原有备份 | [可选 Windows 脚本](magisk/BackupOnly.ps1) | 完成预检的手机、USB ADB、个人备份目录 |
| 部署 Debian 服务 | [部署脚本](../source/deploy/) | 已在 Droidspaces 里运行的 Debian ARM64 |
| 在 Anland 的 KDE 托盘管理 Wi-Fi | [手机桥接和托盘源码](mi9-wifi/README.md) | 独立工具，需 Android 11、Magisk 和已运行的 Debian Anland KDE |

### 开发版与 Git 版的差异

从 ZIP 开始时，用附带的 `build.sh extract` 解开源码。它会核对固定源码归档和文件清单。Git 仓库的 [source](../source/) 已经解开，不必再运行 `extract`。两条路径都会调用同一份 `source/scripts/build.sh` 和 [启动封装自测](../source/tests/boot.py)。

开发版外层提供桌面工具源码，Magisk 安装器源码另有独立 ZIP。安装器使用预编译内核的固定摘要。复编时内核卷元数据可能不同，请使用[部署工具](../source/docs/DEPLOY.md)处理自己的构建产物，不要直接替换 ZIP 中的内核。
