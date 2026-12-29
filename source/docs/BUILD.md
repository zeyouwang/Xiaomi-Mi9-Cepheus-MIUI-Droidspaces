# 从公开源码构建

推荐使用 Ubuntu 22.04 x86_64 的原生 Linux 文件系统。WSL 2 的工作目录应放在 Linux 用户目录中，避免 NTFS 的大小写、符号链接和权限差异。预留约 12 GiB 构建空间，另做回放需再留约 2 GiB。WSL 用户还要检查承载虚拟磁盘的实际 Windows 分区余量。

## 环境

以下为参考工具集。`configs/ubuntu-packages.txt` 记录了验证环境的关键包版本。构建阶段无需联网，安装依赖由本机管理员完成。

```bash
sudo apt update
sudo apt install build-essential bc bison flex libssl-dev libelf-dev libncurses-dev python3 python-is-python3 gcc-aarch64-linux-gnu gcc-arm-linux-gnueabi clang-14 lld-14 clang lld llvm make device-tree-compiler libfdt-dev lz4 file patch cpio xz-utils unzip zip zlib1g-dev kmod e2fsprogs git openssl
clang --version
ld.lld --version
```

使用普通用户执行，选一个尚不存在、仅含 ASCII 字母数字及 `_-.` 的输出路径，可用斜杠分隔目录。运行位置为本包根目录。

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
```

若要分阶段检查，可在全新输出路径先运行 `bash scripts/build.sh kernel`，完成后用相同的 `OUT` 运行 `bash scripts/build.sh finish`。不要把不同构建的中间文件混用。输出目录必须私有且可信。

1. 复制源码并生成占位输入，运行 `olddefconfig`，逐字节核对配置。首轮生成内核、DTBO、模块及 `Module.symvers`。此时模块卷尚未生成。
2. 针对首轮符号表编译独立 WLAN。内核树也包含同名驱动，实际卷选用 `wlan/` 的版本。输出文件为 `qca_cld3_wlan.ko`，内部模块名为 `wlan`。
3. 根据 `configs/modules.json` 剥离模块调试段，逐项检查内部名、vermagic、依赖和导入符号 CRC。将 34 个驱动和 4 个索引写入 32 MiB 的 ext4 文件，读回文件与 SELinux 标签，生成 dm-verity 树和压缩数据。
4. 重新链接并核对卷内模块与本轮模块，验证配置和 4 个 DTB 的平台 ID、vendor 挂载参数与新增节点。该节点初始为 disabled，由早期驱动在检查成功后处理。它依赖本机的挂载路径与设备映射布局，不能直接推广到其他固件。
5. 检查 `$OUT/dist/build.json` 和 `$OUT/dist/Image-dtb`。后者是小米内核载荷，不含 Android 启动头与 ramdisk。`obj/` 下的任何中间文件都不应用来刷写。

ext4 元数据含本次构建的 UUID 和时间，哈希树与压缩数据会随之变化。这里验证源码和接口一致性，不要求两次镜像逐字节相同。切勿套用其他构建的压缩卷或生成头。

## 可选的离线回放

直接编译不需要以下四份归档。要审计补丁来源，按 `configs/upstream.sha256` 指定的名称及 SHA-256，在本地单独准备四份原始归档。内核和 WLAN 归档各自带顶层目录，AOSP 的两份子树归档从文件本身开始。上游重新打包会改变摘要。不要略过校验。

```bash
bash scripts/replay.sh "$HOME/cepheus-archives" "$HOME/cepheus-replayed"
```

脚本先验归档，再按 `patches/series` 应用补丁并比较路径集合、内容、执行位与符号链接。`01` 到 `06` 之间存在依赖。不要对已合并的源码树再次套用。打包后若出现文件缺失，请优先检查是否经 Windows 解压、复制或被 Git 忽略。
