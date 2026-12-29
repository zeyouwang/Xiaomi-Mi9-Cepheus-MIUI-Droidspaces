# 小米 9 上保留 MIUI，运行 Droidspaces 与 Debian

这份本地发布候选包提供小米 9 `cepheus` 的完整内核源码、独立 WLAN 源码、适配补丁、离线构建工具和部署示例。目标环境是国行 MIUI `V12.5.6.0.RFACNXM`、Android 11、Magisk 31.1 和 Droidspaces 7.6.0。它没有附带可刷写镜像。

**进度**　公开标识 `4.14.190-perf-mi9ds` 已完成电脑端编译、模块匹配、设备树检查和模拟启动文件封装。原工程在一台设备上跑过 MIUI、Debian 与桌面，公开版本尚未上机。本包没有证明其他手机、同平台机型或其他固件能正常启动。

## 快速开始

完整包请在 Linux 或 WSL 2 的 Linux 文件系统中解压。若只看到 Windows 上的 `kit` 目录，那是阅览副本。完整源码、文件清单和权限信息在同级 `.tar.gz` 归档中。

```bash
# 在存放发布归档的目录中
sha256sum -c SHA256SUMS
tar -xzf cepheus-miui-droidspaces-src-rc1.tar.gz -C "$HOME"
cd "$HOME/cepheus-miui-droidspaces-rc1"
python3 -I scripts/verify.py
```

先按 [构建说明](docs/BUILD.md) 准备依赖，再用普通用户执行以下命令。输出目录必须尚不存在。

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
python3 -I tests/boot.py "$OUT/dist"
```

构建只需本包源码。测试使用模拟 ramdisk，不连接手机。生成的 `Image-dtb` 是启动镜像中的内核部分。请勿直接把它写入任何分区。

## 按目标阅读

| 目标 | 入口 |
| --- | --- |
| 阅读完整代码 | `kernel/`、`wlan/` |
| 理解适配 | [来源和改动](docs/SOURCES.md)、[补丁顺序](patches/series)、[内核配置](configs/cepheus.config) |
| 独立复编与回放 | [构建说明](docs/BUILD.md)、[构建脚本](scripts/build.sh)、[模块卷生成器](scripts/volume.py) |
| 准备个人模板、配置 SSH、中文桌面和 GPU | [部署说明](docs/DEPLOY.md)、[本地打包工具](deploy/prepare-boot.py) |
| 了解实测边界 | [验证记录](docs/VALIDATION.md) |

## 为什么要编译两次

保留 MIUI 时，Android 很早就会请求音频等驱动。原厂模块与改过配置的内核不能假定兼容。这里先编出内核和模块，拿到真实符号表，再独立构建所选 WLAN 驱动。之后按 MIUI 文件名和依赖组装只读卷，生成校验数据，最后重新链接内核。设备树与内核共用同一份卷摘要。这样能在主机端发现一批典型错误，仍需真机验证早期时序和硬件行为。

本包保留各上游许可与署名。独立工具及文档的对外许可待维护者确定，发布前请阅读[来源与发布范围](docs/SOURCES.md)。
