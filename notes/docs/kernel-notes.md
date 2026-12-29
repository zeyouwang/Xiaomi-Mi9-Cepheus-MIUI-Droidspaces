# 内核配置和构建笔记

目标是解释哪些差异对这台 `cepheus` 产生了影响，方便移植者设计自己的对照试验。下表从四份实际配置逐项提取，**不要直接作为 defconfig 片段使用**。开启某项可能影响其他配置、结构布局、模块版本以及 Android 的兼容性检查。

## 四个阶段，59 项抽查

| 列 | 取值来源 |
| --- | --- |
| 原厂 | MIUI `V12.5.6.0.RFACNXM` 上读取的 `/proc/config.gz`，与同版原厂 boot 内嵌配置一致 |
| 初编 | `cepheus_defconfig` 完成 Kconfig 解析后的首份实际配置。只在电脑上构建 |
| 试启一 | 第一次真机临时引导后的内核配置，与第一次候选的 `.config` 逐字节相同 |
| 试启二 | 第二次真机临时引导后的内核配置，与最终构建的 `.config` 逐字节相同。正式部署后再次核验了内核身份 |

`y` 为内建，`m` 为模块，`n` 为配置明确关闭，`—` 为文本中没有该项。原厂配置没有出现 `QCA_CLD_WLAN`，同时真机确实加载了 `wlan`。这说明外部构建的模块必须另查，不能把空白格一律解释为不支持。`SYSVIPC_COMPAT` 与 `SYSVIPC_SYSCTL` 在第二次试启时随依赖消失。

### 命名空间和系统调用

| 配置项（省略 `CONFIG_`） | 原厂 | 初编 | 试启一 | 试启二 |
| --- | :---: | :---: | :---: | :---: |
| `NAMESPACES` | y | y | y | y |
| `PID_NS` | n | n | y | y |
| `IPC_NS` | — | — | y | y |
| `USER_NS` | n | n | y | y |
| `UTS_NS` | y | y | y | y |
| `NET_NS` | y | y | y | y |
| `POSIX_MQUEUE` | n | n | y | y |
| `SYSVIPC` | n | n | y | n |
| `SYSVIPC_COMPAT` | — | — | y | — |
| `SYSVIPC_SYSCTL` | — | — | y | — |
| `SECCOMP` | y | y | y | y |
| `SECCOMP_FILTER` | y | y | y | y |

### 控制组与资源

| 配置项（省略 `CONFIG_`） | 原厂 | 初编 | 试启一 | 试启二 |
| --- | :---: | :---: | :---: | :---: |
| `CGROUPS` | y | y | y | y |
| `CGROUP_PIDS` | n | n | y | y |
| `CGROUP_DEVICE` | n | n | y | y |
| `CGROUP_FREEZER` | y | y | y | y |
| `CGROUP_CPUACCT` | y | y | y | y |
| `CGROUP_NET_PRIO` | n | n | y | y |
| `CGROUP_BPF` | y | y | y | y |
| `CPUSETS` | y | y | y | y |
| `MEMCG` | y | y | y | y |
| `MEMCG_SWAP` | y | y | y | y |
| `CGROUP_SCHED` | y | y | y | y |
| `FAIR_GROUP_SCHED` | y | y | y | y |
| `CFS_BANDWIDTH` | — | — | — | — |
| `SCHED_WALT` | y | y | y | y |

### 存储与设备

| 配置项（省略 `CONFIG_`） | 原厂 | 初编 | 试启一 | 试启二 |
| --- | :---: | :---: | :---: | :---: |
| `BLK_DEV_LOOP` | y | y | y | y |
| `BLK_DEV_DM` | y | y | y | y |
| `DM_VERITY` | y | y | y | y |
| `EXT4_FS` | y | y | y | y |
| `OVERLAY_FS` | y | y | y | y |
| `TMPFS_XATTR` | y | y | y | y |
| `DEVTMPFS` | n | n | n | n |
| `EXFAT_FS` | — | — | m | m |
| `TRUSTY` | y | — | y | y |
| `SECURITY_SELINUX` | y | y | y | y |

### 网络和 Docker

| 配置项（省略 `CONFIG_`） | 原厂 | 初编 | 试启一 | 试启二 |
| --- | :---: | :---: | :---: | :---: |
| `VETH` | y | y | y | y |
| `BRIDGE` | y | y | y | y |
| `BRIDGE_NETFILTER` | m | y | y | y |
| `NETFILTER_XT_MATCH_ADDRTYPE` | n | n | y | y |
| `NETFILTER_XT_MATCH_CONNTRACK` | y | y | y | y |
| `IP_NF_NAT` | y | y | y | y |
| `IP_NF_TARGET_MASQUERADE` | y | y | y | y |
| `NF_TABLES` | n | n | y | y |
| `IP6_NF_NAT` | n | n | y | y |
| `MACVLAN` | n | n | y | y |
| `VXLAN` | n | n | y | y |
| `TUN` | y | y | y | y |

### 模块、显示与真机回读

| 配置项（省略 `CONFIG_`） | 原厂 | 初编 | 试启一 | 试启二 |
| --- | :---: | :---: | :---: | :---: |
| `MODULES` | y | n | y | y |
| `MODVERSIONS` | y | — | y | y |
| `MODULE_UNLOAD` | y | — | y | y |
| `MODULE_FORCE_LOAD` | n | — | n | n |
| `MODULE_FORCE_UNLOAD` | n | — | n | n |
| `MODULE_SIG` | n | — | n | n |
| `QCA_CLD_WLAN` | — | y | m | m |
| `QCOM_KGSL` | y | y | y | y |
| `DRM_MSM` | y | y | y | y |
| `IKCONFIG` | y | y | y | y |
| `IKCONFIG_PROC` | y | y | y | y |

## 构建链条中，哪些东西必须一起固定

| 输入 | 这次的选择 | 换机后需要重新确认 |
| --- | --- | --- |
| 内核基线 | [kmou424，miui-r-base](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098)，提交 `073dc077f092` | 机型 defconfig、面板、板级接口、DTB/DTBO 组合、启动参数 |
| 无线 | [MiCode WLAN，vayu-r-oss](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129)，提交 `31ccc834535a` | 平台构建条件、发布号、固件请求、配置文件、设备自己的校准数据 |
| 容器代码对照 | [Droidspaces v7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0)，对应源码 `863eed3ccdef` | 用相同版本的 CLI 做能力检查，记录必需项和可选项 |
| 工具链 | Ubuntu 22.04，Clang/LLD 14，GNU AArch64 与 ARM 交叉工具，DTC、libufdt、kmod、e2fsprogs | 主机依赖、构建标识、合并脚本、补丁顺序与独立重编结果 |
| Android 检查 | 本机同版 MIUI 原包和真机清单，Android 11 `android-11.0.0_r48` 的 libvintf | 首发 API 级别、目标 FCM、系统和 vendor/ODM 清单是否齐全 |

### 怎样从源码走到实际配置

下面是已有 Linux 构建环境里的**配置解析示例**。在目标内核源码根目录运行，用新的输出目录，避免旧对象污染对照。它只解释如何得到基线配置，不能生成本项目的完整内核。

```bash
set -eu
out=$(mktemp -d)
export ARCH=arm64 SUBARCH=arm64
export CROSS_COMPILE=aarch64-linux-gnu-
export CROSS_COMPILE_ARM32=arm-linux-gnueabi-
export CROSS_COMPILE_COMPAT=arm-linux-gnueabi-
export CLANG_TRIPLE=aarch64-linux-gnu-
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 cepheus_defconfig
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 olddefconfig
printf 'Resolved configuration at %s/.config\n' "$out"
```

每改完一组配置都重新执行 `olddefconfig`，再对比输出。若选项消失，去源码里查 `depends on` 与 `select`，同时确认这棵树中真的存在相关实现。第一版还要处理旧 DTC、打包脚本和内核嵌入配置的机型判断。单独保存原始树和每阶段差异，比在一棵反复修改的树里猜测效果更可靠。

### 两个非 GKI 补丁怎样判断

[Droidspaces 的配置指南](https://www.droidspaces.org/docs/kernel-configuration.html)给出了通用起点。这里核对了 7.6.0 搭配的两个非 GKI 补丁。

- `xt_qtaguid` 修正针对的 `net/netfilter/xt_qtaguid.c` 在选定源码里不存在。记录为不适用，没有为了套用补丁人为加回一套实现。
- Android 传统 cpuset 使用 `noprefix`。例如原有客户端找 `cpus`，另一类软件找 `cpuset.cpus`。本项目在传统层级保留原文件，按控制器提供带前缀的别名，并处理创建失败和删除时的清理。额外测试挂载、读值、卸载和重新创建。改动只解决名字兼容，无法提供缺失的控制器。

通用文档与实际版本也有差异。正式内核保留 `DEVTMPFS=n`。在这套程序和设备节点准备方式下，电脑实验中 Droidspaces 的检查报告满足必需项，仍缺 devtmpfs、新挂载 API、ID 映射绑定和 CPU 限额等可选能力。这里不建议其他内核照抄 `DEVTMPFS=n`，也没有验证每一个容器资源限额。

## 驱动卷为什么需要两次链接

第一次做出模块后，把它们嵌回内核又会触发链接。最终的内核、配套模块和原先检查时用的符号表必须仍然一致。这个工程按以下顺序检查。

1. **从目标固件建立清单。** 分开记录磁盘文件名、模块内部名、实际请求名和触发条件。比如磁盘上是 `qca_cld3_wlan.ko`，加载以后叫 `wlan`。从原厂脚本和索引展开依赖，包含当前没有加载的可选模块。
2. **完整构建，再检查符号。** 用实际配置产生内核导出和模块导出。对照每个模块的导入名称、提供者和版本。两轮导出表各有 12,744 个符号，其中 8,656 个版本校验值改变。只比较符号的名字或数量，都会漏掉这类差异。相同内核版本字符串只是第一步。仅执行 `modules_prepare` 不能生成启用 MODVERSIONS 所需的完整符号版本表，参见 [Kbuild 的模块说明](https://docs.kernel.org/kbuild/modules.html)。
3. **组装文件系统。** 将 26 个音频模块和另外 8 个模块放入只读卷，复核 `modules.dep`、`modules.alias`、`modules.softdep`、`modules.load`。还要核对文件模式、所有者与 SELinux 标签。目录和标签错误，可能在符号检查之前就失败。
4. **嵌入并重新链接。** 把压缩卷放入内核，重新链接后比较导出表和模块文件。如果接口或模块内容变了，回到构建步骤重新配套。最终又用独立构建做了一次复核。
5. **从成品反向验收。** 从打包好的启动主体拆出内核、四份 DTB 和 ramdisk。从内核再解出卷，逐项核对 8,192 个数据块、65 个校验树块、38 份文件和 3,243 项导入记录。这里校验的是自编卷的一致性，不代表厂商签名。

若已在 Linux 主机准备好自己的 `.ko`，下面只读取文件。`KO` 指向待查模块，`OUT` 指向对应内核输出目录。

```bash
modinfo -F name "$KO"
modinfo -F vermagic "$KO"
modinfo -F depends "$KO"
modprobe --dump-modversions "$KO" | grep -w module_layout
awk '$2 == "module_layout" {print $1, $2, $3}' "$OUT/Module.symvers"
```

最后两行只是快速筛查。遇到空结果先检查 `CONFIG_MODVERSIONS`、工具版本和文件来源。单个符号一致仍需核对全部导入和跨模块依赖。[Debian kmod 的 modprobe 手册](https://manpages.debian.org/trixie/kmod/modprobe.8.en.html)列出了该只读模式。

## 早期挂载怎样赶上第一批请求

该实现给四份基础设备树各增加一个初始禁用的 `/firmware/android/fstab/cepheusmods` 节点。原有节点和属性未改变。保留原厂 DTBO，因为我们自编的 DTBO 只有一项，原厂包有 20 项，二者不能互换使用。

内核中负责提供只读数据的部分和负责发布挂载描述的部分各有明确工作。

- 启动时先确认平台与该卷的元数据匹配。只读块设备提供卷内容，不主动加载任何模块。
- 建立独立的只读 dm-verity 映射，确认与原有映射不冲突，再发布新增的挂载项。映射号是这台机器的实现细节，不能当作其他设备上的固定编号。
- Android 早期挂载代码将该卷以 `ro,nosuid,nodev,noexec` 挂载到 `/vendor/lib/modules`。[Android 11 的 fstab 处理代码](https://android.googlesource.com/platform/system/core/+/refs/heads/android11-release/fs_mgr/fs_mgr_fstab.cpp)与 [Magisk 启动阶段说明](https://topjohnwu.github.io/Magisk/guides.html)有助于判断哪个阶段足够早。
- 记录模块进入和离开运行状态的事件。记录器不触发模块插入。没有预期的只读映射，就不发布新增挂载项。对照实验中这会导致旧模块版本冲突，因此仍需单独准备恢复路径。

最终版本的模块卷压缩后约 5.17 MiB，展开后 32.25 MiB，另有内核和映射开销。检查启动头时还要分开看存储占用、ARM64 内核声明的装载内存与启动后的实际占用。只看 `boot.img` 文件大小会遗漏后两项。

## 怎样读四组模拟记录

下表来自最终版重新拆包后的严格复测。每一行都用同版原厂覆盖层。计时来自 QEMU 串口，仅用于比较同一轮中的先后。

| 基础树 | 挂载就绪 | 原有音频脚本启动 | 提前量 | 音频 / 后续含 exFAT |
| --- | ---: | ---: | ---: | ---: |
| SM8150P v1 | 14.04 s | 29.64 s | 15.60 s | 26 / 27 |
| SM8150 v1 | 14.65 s | 29.94 s | 15.29 s | 26 / 27 |
| SM8150P v2 | 14.21 s | 29.50 s | 15.29 s | 26 / 27 |
| SM8150 v2 | 14.49 s | 30.41 s | 15.92 s | 26 / 27 |

另有一组专门的加载程序，每个板型发起 67 次请求，最终各有 34 个不同模块处于运行状态。该实验没有走完整 MIUI 的触发条件。真机采样为 29 个活动模块。三个数字各有不同分母。

早期还出现过一次重复的“首次读取”日志。严格检查当时判了失败，随后保留原记录，用同样条件重新跑四组。遇到这种情况，同时数挂载次数、每个模块的注册事件和进程退出状态，不能仅凭某一条日志出现的次数断言模块加载了两次。

## 还缺哪些内容才能独立复编

当前资料能用于定位问题和设计实验，仍缺经过发布审查的补丁序列、完整工具链锁定文件、板级适配代码、模块卷生成与校验工具、可替换的固件输入接口、启动镜像打包规则和独立构建说明。只克隆上游仓库再照表调整配置，无法生成这里的早期挂载实现。

仍要追踪的技术债包括编译警告、部分 MIUI 私有调度接口差异、功放和显示路径的长期回归、缺少配套 RTIC 数据以及没有完成的真机恢复演练。
