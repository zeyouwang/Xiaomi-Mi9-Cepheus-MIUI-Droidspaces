# Windows 生成个人启动镜像

[下载预编译 ZIP](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) · [SHA-256 清单](../releases/v1.0.0-rc1/SHA256SUMS) · [返回首页](../README.md)

如果准备在已运行 Magisk 31.1 的原厂内核上安装，可先看[手机端直装](MAGISK.md)。这里的桌面程序只处理本地文件，适合已有个人 boot 模板、希望自己检查输出的用户。

## 需要准备

- 已解锁的小米 9 标准版，国行 MIUI `V12.5.6.0.RFACNXM`，Android 11。
- 本人同版原厂内核经 Magisk 31.1 修补后的启动镜像，保留独立的原厂镜像和可启动备份。只接受指定格式。不要使用别人修补的镜像。
- Windows 64 位和 .NET Framework 4.x。桌面工具无需管理员权限、WSL 或 Python。程序没有数字签名，来源不明或校验失败时请停止。

## 桌面工具

1. 核对下载文件的 SHA-256。完整解压，保留 `dist` 和 `third_party` 等目录。
2. 双击 `Mi9Boot.exe`，选择自己的 Magisk 启动镜像，再选择包外的私有输出位置。
3. 程序在新的 `Mi9-Private-…` 目录生成 `trial.img` 和 `SHA256SUMS`。如工具拒绝模板，请先检查固件、原内核和镜像来源，不要手改校验值。

在预编译包根目录可以只检查工具和配套载荷。

```powershell
.\Mi9Boot.exe --verify
```

## Python 入口

Python 3.10+，在完整预编译包目录运行。输出目录的父目录需要存在，目标子目录必须尚未创建。请替换示例路径。

```bash
python3 -I make-image.py /private/own-magisk.img /private/new-result
```

Windows 也可使用 `py -3`。可选 `--with-footer` 会额外生成 `boot-unsigned.img`，用随包的 AOSP 工具核对 boot 内部校验信息。

| 文件 | 用途 |
| --- | --- |
| `dist/Image-dtb` | 预编译内核载荷，不能直接写入 boot |
| `dist/build.json` | 构建版本、模块、设备树与摘要 |
| `trial.img` | 个人临时启动镜像，不能作为完整分区备份 |
| `boot-unsigned.img` | 可选的 128 MiB 分区格式文件，没有厂商签名 |

这些文件包含或依赖个人引导环境。不要把生成目录、个人镜像或备份提交到仓库。文件核验成功只代表封装结果符合预期，无法证明实际设备会正常启动。

## 重建与对照

[Windows 源码](../tools/windows/Mi9Boot.cs)和[编译脚本](../tools/windows/build-windows.cmd)可在安装 .NET Framework 编译器的 Windows 上使用。请在单独的工作副本里编译，输出 `Mi9Boot.exe`，然后放入测试用预编译包根目录。脚本不会覆盖同名输出。

[Python 源码](../tools/portable/make-image.py)运行时需要预编译包同目录下的 `dist/`，附加校验信息时还需要 `third_party/avb/`。这两个入口锁定 RC1 预编译文件摘要。自行重编的内核请使用[源码部署工具](../source/deploy/prepare-boot.py)及其[配套指南](../source/docs/DEPLOY.md)。
