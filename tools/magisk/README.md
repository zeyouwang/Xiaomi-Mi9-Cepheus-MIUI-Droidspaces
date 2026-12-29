# 小米 9 RC1 · 安装器源码

这是 Magisk 直装 ZIP 的构建材料。**不要用 Magisk 安装本源码包。** 编译和审计只需要电脑。当前没有真机验收结论。

## 从公开候选包重建

用非 root 用户在 Linux 或 WSL 2 操作。参考环境为 Ubuntu 22.04、Python 3.10.12、zlib 1.2.11、AArch64 GCC 11.4.0、binutils 2.38。需要 Bash、Python 3.10+、coreutils、dpkg、gcc-aarch64-linux-gnu、binutils-aarch64-linux-gnu 和 linux-libc-dev-arm64-cross。请在 Linux 文件系统里解压，保持 LF 换行。将原始 `Mi9-Cepheus-RC1-Prebuilt.zip` 放在本目录的上一层，不解压。

```bash
sha256sum -c SHA256SUMS
python3 -I -B pack.py ../Mi9-Cepheus-RC1-Prebuilt.zip ../rebuilt.zip
sha256sum ../rebuilt.zip
```

脚本只接受不存在的输出路径，拒绝覆盖已有文件。工具链临时目录使用不含空格的英文路径。包内的静态库按摘要核对并解包到临时目录，不需要联网或安装 ARM64 软件包。相同参考环境的目标摘要如下，工具链或压缩库版本变化可能导致 ZIP 不逐字节一致。

| 文件 | SHA-256 |
| --- | --- |
| Mi9-Cepheus-RC1-Prebuilt.zip | `0c829093a3c0ee82c0933a3f0c955365ae03a207468286870384481da3c79545` |
| dist/Image-dtb | `ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8` |
| Mi9-Cepheus-RC1-Magisk.zip | `751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99` |
| Mi9-Cepheus-RC1-Developer.zip | `500355c4a8d188b1393f4543279306ce792219d938df6ebe870c14c4e1cee576` |

完整内核源码与驱动的构建说明在同版 `Mi9-Cepheus-RC1-Developer.zip` 中，源码归档为 `cepheus-miui-droidspaces-src-rc1.tar.gz`。完整内核重编会受工具链、文件系统元数据等影响，安装器封装固定使用已校验的预编译产物。其他内核不在这个发布目标中。

## 离线审计

`boot.c` 只在内存处理 Android v1 格式。Linux 审计版使用 OpenSSL 开发头文件和 `libcrypto`，只读取两个本地常规文件，不链接设备读写代码。参数顺序为本人安装前的完整 128 MiB 镜像和预编译包中解出的 `dist/Image-dtb`。仅在本地私有目录使用。审计结果为预计输出分区的 SHA-256，与手机上 `ready.sha256` 的第二行对照。它不生成个人候选镜像。

```bash
cc -DHOST_AUDIT -O2 -Wall -Wextra -Wno-deprecated-declarations boot.c audit.c -lcrypto -o ../mi9-audit
../mi9-audit /private/boot-before.img /private/dist/Image-dtb
```

## 实现和边界

- `module/customize.sh` 检查环境并调用 `runner prepare`，不打开可写分区。`guard.sh` 限定目标并核对程序摘要。`module/action.sh` 仅由用户主动操作，模块内没有开机脚本。
- `boot.c` 校验原版内核、MIUI 参数、Magisk 31.1 init 及 CPIO 结构，保留 ramdisk。只接受指定的 boot 内部未签名元数据，更新 Android v1 头、内核、对应长度和摘要。不会创建小米签名，也不改外部 vbmeta。
- `device.c` 固定分区身份、大小和路径，备份只创建一次。每次操作重新核对当前分区、私有备份及目标摘要。在同一次系统启动中两次显式确认后，写入启动记录，分块更新差异区域并最后写头页。同步并读回全分区，错误时尽力恢复，失败保留状态并停止。它无法提供断电原子性。
- `BackupOnly.ps1` 是另附的电脑端可选工具，使用指定的可信 USB ADB 客户端，只读取本机备份和校验记录。它不会被打入 Magisk ZIP。不要公开个人导出物或日志。
- `deps` 含 Debian ARM64 构建依赖 `libmd-dev 1.1.0-2+b1` 及 `musl-dev 1.2.5-3.1~deb13u1`，摘要固定在 `compile.sh`。第三方许可和内核许可见 `licenses`。新增独立工具与文档的对外许可待项目维护者确认。
- 兼容目标、操作和恢复请查阅随发布包提供的中文使用说明。项目参考 [Magisk 模块开发指南](https://topjohnwu.github.io/Magisk/guides.html) 和 [v31.1 安装脚本](https://github.com/topjohnwu/Magisk/blob/v31.1/scripts/util_functions.sh)。
