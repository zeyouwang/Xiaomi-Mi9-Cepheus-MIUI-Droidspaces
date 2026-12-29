# 保留 MIUI，在小米 9 上用 Droidspaces 运行 Debian 和 Docker

一部 6 GB 内存的小米 9，平时照常进 MIUI。需要 Linux 时，在手机上打开 AVNC，就能回到中文 XFCE 桌面。电脑连上家里的 Wi-Fi，可以直接 SSH 进去写代码、跑服务。断开远程桌面，Debian 仍在后台运行。支持这套图形驱动的 OpenGL 应用还能用上 Adreno 640。

这次实验最费工夫的地方出现在 Debian 启动之前。原厂内核缺少容器需要的 PID 和 IPC 命名空间。换了内核，原厂驱动又对不上。等驱动都能加载了，Android 还会在开机时弹出“您的设备内部出现了问题”。最后，**保留 POSIX 消息队列和 IPC 命名空间、关闭 System V IPC**，才同时满足了这台手机的 MIUI 兼容矩阵和已测试的 Linux 应用。

> **记录范围**　以下为原型机上的工程实践。RC1 的[完整源码与补丁](../source/README.md)、[面具安装说明](../docs/MAGISK.md)以及[验证范围](../docs/STATUS.md)单独维护。若已能启动容器，可直接阅读 [Debian 运行笔记](./docs/debian-notes.md)。

| 项目 | 本次使用的环境 |
| --- | --- |
| 手机 | 小米 9 标准版，代号 `cepheus`，骁龙 855 / SM8150，Adreno 640，6 GB 内存 |
| Android | 国行 MIUI `V12.5.6.0.RFACNXM`，Android 11，Bootloader 已解锁，Magisk 31.1，SELinux Enforcing |
| 内核 | 原厂 `4.14.180-perf-gb24d113`，最终为自行构建的 `4.14.190-perf` 加自定义后缀，ARM64、非 GKI |
| Linux | Droidspaces 7.6.0，单个 Debian 13.8 ARM64 容器，systemd 257.13，8 GiB ext4 稀疏镜像 |
| 实测应用 | XFCE 4.20、TigerVNC 1.15、OpenSSH、OpenJDK 21、Docker 26.1.5、HardInfo 2、Fastfetch |
| 验证时间 | 2026 年 12 月 27 日至 29 日，北京时间。一台手机，多轮电脑实验，两次真机临时启动，一次正式写入 `boot` |

## 怎么读这份记录

- **想利用旧手机**　先看[决定是否需要换内核](#preflight)。只有命令行需求时，可先评估现成方案。
- **正在改内核**　从[早期驱动](#drivers)和[开机弹窗](#vintf)开始。这里的先后关系比最后那份配置更有迁移价值。
- **已经能进入容器**　看[系统服务、桌面与显卡](#userspace)，再按[验收表](#verification)判断哪里还没跑通。

### 这台手机实际运行的结构

```mermaid
flowchart TD
    K["一份 ARM64 Linux 4.14 内核"] --> A["MIUI 12.5 / Android 11"]
    K --> M["与内核配套的只读模块卷"]
    M --> I["MIUI 原有 init 按原时序加载驱动"]
    A --> D["Magisk 启动 Droidspaces 后台组件"]
    D --> C["Debian 13 ARM64 容器 · systemd PID 1"]
    C --> T["XFCE + TigerVNC"]
    C --> S["OpenSSH"]
    C --> J["Java 21 / Docker"]
    V["手机 AVNC"] -->|"容器内网"| T
    P["电脑"] -->|"家庭 Wi-Fi / SSH"| S
    S -->|"本地端口转发"| T
    T --> G["OpenGL 应用经 Zink / Turnip 使用 Adreno 640"]
```

Android 和 Debian 共用一份内核。手机开机时仍由 MIUI 接管屏幕、电话和日常应用。Droidspaces 为 Debian 建立进程、挂载和网络等运行环境。电脑上的 WSL 2 负责编译，QEMU 负责做对照实验，日常使用时两者都可以关掉。

<a id="preflight"></a>

## 1. 决定是否需要换内核

最早只想保留 MIUI，另有一个能用包管理器、SSH、Java 甚至 Docker 的 Linux 环境。这几种目标对内核的要求相差很大。

| 想得到什么 | 建议先做什么 | 转向下一步的依据 |
| --- | --- | --- |
| 命令行工具、脚本、小型服务 | 试 Termux，或在已具备相应权限的环境里试 chroot | 目标应用是否真的要独立的 PID 1、独立的挂载或网络 |
| 完整发行版、systemd、独立服务管理 | 用 Droidspaces 检查现有内核，尝试适配的 ARM64 用户空间 | 确认缺的是编译配置、运行权限，还是容器参数 |
| 容器内再运行 Docker | 实测 cgroup、overlay2、桥接网络和端口映射 | 仅有 `docker` 命令或者守护进程能启动，证据还不够 |
| Linux 直接控制无线射频、相机等硬件 | 单独研究驱动、固件、Android HAL 和设备权限 | 换一个 rootfs 不会改变宿主内核里的驱动 |

### 最先跑的只读检查

在已授权的 Android 终端执行。也可以先在电脑上进入 `adb shell`。部分文件只有 root 能读，先区分“权限不足”和“功能不存在”。这些命令不修改分区。

```sh
getprop ro.product.device
getprop ro.build.version.incremental
uname -r
su -c 'ls -1 /proc/1/ns'
su -c 'cat /proc/cgroups'
su -c 'grep -E "cgroup| /data " /proc/mounts'
su -c 'cat /proc/modules | cut -d " " -f1'
su -c 'zcat /proc/config.gz' | grep -E '^(# )?CONFIG_(NAMESPACES|PID_NS|IPC_NS|SYSVIPC|POSIX_MQUEUE|USER_NS|VETH|OVERLAY_FS|MODULES|MODVERSIONS)(=| )'
```

如果没有 `/proc/config.gz`，先找与运行版本匹配的构建配置或从自己的启动镜像核对内嵌配置。配置文件里某项没有出现，与明确写成 `# CONFIG_… is not set` 要分开记录。

这次手机已能通过 Magisk 取得 root，但 `/proc/1/ns` 里只有 `cgroup`、`mnt`、`net`、`uts`。原厂配置明确关闭 `PID_NS`、`SYSVIPC` 和 `POSIX_MQUEUE`，没有列出 `IPC_NS`。这说明换 root 管理器解决不了当前问题。反过来，原厂已有 `VETH`、`BRIDGE`、`OVERLAY_FS` 和 `UTS_NS`，省去了不少猜测。

**决定编译的依据**是确实需要独立的 systemd 和嵌套 Docker，而这份固件又缺关键能力。如果另一台手机能通过 [Droidspaces 内核检查](https://www.droidspaces.org/docs/kernel-configuration.html)并跑通自己的负载，就没有必要照搬下面整段内核工程。

## 2. 先让编译结果可信，再加容器功能

找不到与这台国行 Android 11 原厂构建完全对应的公开源码和符号版本表。我们选用 [kmou424 的 SM8150 内核固定提交](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098)作为起点，在 WSL 2 的 Ubuntu 22.04 里使用 Clang 14、LLD 14 和 ARM64 交叉工具链。先构建 `cepheus_defconfig`，把原厂差异和后续为容器调整的差异分开记录。

第一版编译通过后，三个发现改变了后面的做法。

1. **参考配置非常接近，实际产物却差得多。** 仓库的原厂参考配置与手机只差 7 项。实际构建解析后的配置与手机相差 230 项。后者按配置键的并集统计，也计入“未列出”。第一轮兼容性调整后降到 92 项。这个数字描述中间版本，后面还加了容器功能。
2. **内核自己报告的配置也可能有错。** 这棵源码的机型判断会给 `cepheus` 嵌入另一款机型的参考配置。改为嵌入本次 `KCONFIG_CONFIG`，再从成品解出配置，与输出目录里的 `.config` 逐字节比对。后面真机身份核验才有了可靠依据。
3. **设备树能合并，不代表所有硬件描述都保留了。** 第一版能合并原厂覆盖层，却缺 Trusty 节点和 1 MiB 的 XBL 预留区。补齐后，兼容版四份基础树与原厂逐字节吻合。最终版另外加入模块卷挂载描述，所以这个“逐字节吻合”只属于中间版本。

还修正了旧版 DTC 的 `yylloc` 重复定义、Python 3 打包兼容问题，以及换链接器后 SELinux 状态对象落在 BSS 清零范围边界的问题。最后一项通过链接断言和符号范围复查验收。检查重点从“生成了文件”变成“系统读到的确实是我们刚编译的内容”。

<a id="drivers"></a>

## 3. 原厂驱动不能复用，为什么也没把它们全部编进内核

原厂启动后能看到 29 个活动模块，原厂对应目录里共有 34 个模块文件。原系统开启了 `CONFIG_MODVERSIONS`。在这次候选内核上，34 个旧模块的 `module_layout` 版本全部不匹配。改回原来的版本字符串，也不会让模块依赖的接口自动一致。[Linux Kbuild 文档](https://docs.kernel.org/kbuild/modules.html)说明了符号版本表的用途。

问题的另一半是时间。我们按实际固件梳理了每一次请求。

| MIUI 触发点 | 发生的事 | 对方案的约束 |
| --- | --- | --- |
| `early-init` | 23 次音频加载请求，22 个不同名称，包含依赖共 26 个模块 | 第一批音频请求前就要能看到整套配套文件 |
| `post-fs` | 加载 exFAT | 等常规用户数据可用后再覆盖文件已经太迟 |
| USB 控制器属性就绪 | 请求 `qca_cld3_wlan.ko`，运行时模块名为 `wlan` | 保留模块形式，让 MIUI 选择加载时机 |
| 网络属性变化 | RMNET 相关模块可能卸载后重新加载 | 只测试首次加载会漏掉这条路径 |

一开始试过内建驱动，也试过由 Magisk 逐文件覆盖。前者改变驱动初始化时机，后者在原厂策略实验中遇到文件访问拒绝，而且普通模块挂载赶不上第一批音频请求。另一个机型 [小米 9 Pro 5G 的 crux 实践](https://github.com/Zihao-Wu/android_kernel_xiaomi_crux/blob/v3.1.1/crux-droidspaces/README.md)提醒我们保留 WLAN 模块化，并在试启动后核验实际内核。这两个经验很有价值，但那台机器的 Wi-Fi 修复包只处理一个模块。

### 让 MIUI 在原来的时间读到配套驱动

先用同一份最终配置编译内核和模块，再把 **34 个模块与 4 个索引**做成一个只读 ext4 卷。压缩后的卷随内核携带，启动时准备独立的只读映射和完整性校验。只有设备树、数据及映射符合预期时，才让 Android 的早期挂载逻辑把卷挂到 `/vendor/lib/modules`。MIUI 原有的 init 和模块加载程序照常工作。

这一步涉及定制内核代码、设备树和打包工具。简单把文件放到手机目录无法得到相同效果。原有 vendor 分区内容保留，但运行时这个目录看到的内容已经换成新模块。挂载失败时，旧驱动与新内核依然可能不兼容，**没有自动恢复保证**。

Wi-Fi 最终选用 [MiCode 公开的 WLAN 源码](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129)，保持 `CONFIG_QCA_CLD_WLAN=m`。这份代码来自另一款机型的分支，发布号 `5.2.022.3Y` 与实机参考一致。我们核对了 429 项导入、配置文件查找路径，最后用实际 Wi-Fi、SSH 和软件包下载确认链路。校准数据和设备地址仍来自本机。

经验是把“模块能否加载”和“模块何时出现”分成两张检查表。前者看符号版本、依赖、别名和权限，后者从系统第一次请求它的时刻往前找。

## 4. 用电脑实验缩小范围，把真机才能回答的问题留下

我们搭了两类 ARM64 QEMU 实验。两类结果互相补充，也有各自不能碰到的部分。

| 实验 | 具体怎么做 | 能据此判断什么 |
| --- | --- | --- |
| MIUI 早期启动 | 使用同版 MIUI 的 init、vendor 和权限策略，分别套用四组设备树。用户分区用空白测试数据。保留原厂和 Magisk 对照组 | 只读卷何时可见、音频请求能否完成、exFAT 能否加载。各组都停在等待 Keymaster 的阶段 |
| Linux 负载 | 用正式发布的 Droidspaces ARM64 命令行程序运行 Debian，分别测试桌面、Java、SSH、嵌套 Docker | PID 1 能否工作、服务与数据卷能否复用、程序是否依赖被关闭的系统调用 |
| 故障对照 | 换回不匹配的旧模块，或让新增挂载条件不成立 | 检查流程能否识别错误。保留旧驱动时，23 次音频请求均出现版本错误 |

最终版四组早期启动复测中，挂载就绪比音频加载早约 15.3 至 15.9 个**模拟秒**。四组的 26 个音频模块和 exFAT 都能加载。模拟器没有真机的安全硬件，不能在这里验收用户数据解锁、MIUI 桌面、无线射频或功耗。四组结果支持“先挂载、后请求”，这两个时刻在真机上的精确间隔仍未知。

### RTIC 这条线查到了哪里

原厂与原先可用的 Magisk 启动镜像都带有配套的高通 RTIC 记录。自编内核没有取得同一套厂商生成工具与输入，未重建原厂记录，也没有挪用旧数据。两次临时引导和后续正常开机都在这台已解锁手机上成功。这个结果只说明本次启动没有因此被阻断，无法证明原厂运行时完整性保护得到等效保留，也不能推广到其他机型或引导程序版本。

<a id="vintf"></a>

## 5. 一次开机弹窗，怎样找到真正有影响的配置

首轮临时启动已经进入 MIUI。能连 Wi-Fi，音频服务也在运行，但 Android 弹出“您的设备内部出现了问题”。这类提示本身定位不了原因。日志里更有用的是这一行。

```text
Vendor interface is incompatible, error=1
```

先从本机清单确定适用的框架兼容矩阵等级为 3，再检查对应的 Linux 4.14 规则。193 项适用的内核配置要求中，首轮只通过了 192 项。冲突只有 `CONFIG_SYSVIPC`，固件要求关闭，而我们为容器开启了它。参见 [Android VINTF 匹配规则](https://source.android.com/docs/core/architecture/vintf/match-rules)。

当时还想给内核换个自定义后缀。为把两个变量分开，电脑端生成四份配置，在同一组 MIUI 清单上测试。

| 候选配置 | 原后缀 | 自定义后缀 |
| --- | --- | --- |
| `CONFIG_SYSVIPC=y` | 192/193，离线检查冲突，首轮真机出现弹窗 | 192/193，离线检查冲突 |
| `CONFIG_SYSVIPC=n` | 193/193，离线检查通过 | 193/193，离线检查通过，第二轮真机未复现 |

四种组合都经过 Kconfig 解析，只有“原后缀、开启”和“自定义后缀、关闭”做了完整编译和真机临时启动。最初只有 39 份 XML，框架侧材料不足，整体检查返回 `-19`。后来从同版完整原包补齐，最终在 14 份系统侧文件和 36 份 vendor/ODM 文件上，用 Android 11 的 libvintf 做了对照。原厂配置也通过了同一轮检查。这里的 193 项是内核要求，不能换算为整机 CTS 或 VTS 通过率。

### 不用 System V IPC，为什么还能有 IPC 命名空间

Linux 4.14 的 [Kconfig 依赖](https://github.com/torvalds/linux/blob/v4.14/init/Kconfig#L835-L844)允许用 SYSVIPC 或 POSIX_MQUEUE 满足 IPC_NS 对 IPC 机制的依赖。本机最终保留下面这组关系。

```text
CONFIG_NAMESPACES=y
CONFIG_PID_NS=y
CONFIG_IPC_NS=y
CONFIG_POSIX_MQUEUE=y
# CONFIG_SYSVIPC is not set
```

在模拟器中，System V 共享内存调用得到 `ENOSYS`。另一个对照里，父子进程处在不同的 IPC 命名空间，能用同名 POSIX 队列独立收发。再启动真实的 Debian 和目标服务进行验证。**依赖 SysV 共享内存、信号量或消息队列的其他软件仍可能无法运行。** 若你的固件允许 SYSVIPC，或你的负载离不开它，应重新评估这个取舍。

还有一个容易漏掉的结果。最后一轮表面上只调整了版本后缀和 IPC，依赖展开后共有四项配置变化。两轮的 3,243 个模块导入记录里，1,664 个版本校验值发生变化。因此第二轮连驱动卷也重新生成，没有混用上一轮的模块。

## 6. 真机怎样证明启动的是新内核

试验前分别保留同版原厂 `boot` 和修改前能正常工作的 Magisk `boot`，在电脑上核对文件、固件版本、分区尺寸和 USB Fastboot 识别。两份备份对应不同恢复目标。实机没有演练恢复写入，启动故障时也不能假定无线 ADB 可用。

1. **临时启动两次。** 每轮先确认设备与授权，再只引导一次测试镜像。进入 MIUI 后，同时比较 `uname -r`、`/proc/config.gz` 和 `/sys/kernel/notes` 与本轮成品。只看到 Fastboot 返回 `OKAY`，还不能确认手机用了新内核。
2. **检查日常硬件。** 核对数据是否能解锁、Magisk 是否可用、SELinux 状态、Wi-Fi 链路、声卡、运行中的模块和兼容性日志。首次弹窗就发生在“已经能进桌面”之后。
3. **正式部署单独处理。** 第二轮通过后，核对测试主体、启动头、原有 ramdisk 和分区尾部元数据，再对这台设备的 `boot` 写入一次。后续两次完整读取均与目标文件一致，`dtbo` 与 `vbmeta` 的摘要没有改变。测试主体、内核 `Image-dtb`、整分区镜像是三种不同产物。

本机 `boot` 为 128 MiB、启动头 v1，属于实测参数，不能当作其他机型的默认值。自编镜像没有小米签名。临时启动期间 Android 也可能写入用户数据。不了解恢复路径时，建议停在只读核对和电脑实验阶段。

<a id="userspace"></a>

## 7. 先让 Debian 独立启动，再接入桌面

真机上使用 [Droidspaces 7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) 和 [Droidspaces 的 ARM64 根文件系统](https://github.com/Droidspaces/Droidspaces-rootfs-builder)。沿用 Magisk，按[官方安装流程](https://www.droidspaces.org/docs/installation-android.html)让后端正常运行，再导入一套 Debian。手机上其他桌面客户端没有再创建第二套系统。

先用 NAT、8 GiB ext4 稀疏镜像，关闭开机自启、Android 存储共享和全部硬件访问。先确认 systemd 是容器里的 PID 1，再测软件源、Java 和 Docker。桌面稳定后才加 SSH 转发、单独 GPU 访问和开机自启。稀疏镜像会随写入增长，装大量 Docker 镜像时还要同时看容器内和 Android 存储的可用空间。

### 老内核与新用户空间的交界

这台 MIUI 使用多组 cgroup v1 控制器，另有 `/dev/cg2_bpf`，这个 v2 挂载点没有提供一套可直接使用的完整控制器。Android 还需要原有的 cpuset 文件名。内核侧保留原来的无前缀文件，为需要前缀的程序补别名。容器侧使用 `force_cgroupv1=1`，让 Droidspaces 在启动 systemd 前传入环境变量 `SYSTEMD_CGROUP_ENABLE_LEGACY_FORCE=1`。

这个组合的版本边界很明确。[systemd 258 已移除 cgroup v1 支持](https://github.com/systemd/systemd/releases/tag/v258)。换镜像前先确认 systemd 版本和宿主能提供的层级。已进入 shell 后才 `export` 变量，不能改变已经运行的 PID 1。

### 服务怎样验收

- **Java**　在 Debian 里启动只监听回环地址的 Java 21 测试服务，连续三次请求都拿到正确响应，计数从 1 增到 3。验证后已停止测试服务。
- **Docker**　在 Debian 里运行 ARM64 任务，验证 `overlay2`、`cgroupfs` v1、跨任务读写同一个卷，再通过桥接网络和仅绑定回环地址的端口发起 HTTP 请求。清理后临时任务、镜像、卷均为 0。这里验证了具体负载，复杂编排或其他网络模式要另测。
- **自启**　手机正常重启后，Droidspaces 记录启动 1 个容器、失败 0 个。SSH、Docker 和桌面服务随后全部启动，systemd 失败单元为 0。刚开机第一次 SSH 连接曾超时，几秒后成功。桌面服务等待容器拿到地址和默认路由，不能只依赖 `network-online.target`。

## 8. 桌面有三个看起来相似、实际要分开处理的问题

### 能连上，但标题栏还是方框

安装 `fonts-wqy-microhei` 后，窗口内容已经正常，标题栏仍显示带十六进制数字的小方框。标题由 `xfwm4` 绘制。它在字体安装前就已启动，只刷新面板和桌面图标不能更新它。将界面和标题字体都设为文泉驿微米黑，保存工作、重新进入完整 XFCE 会话，再用标题和正文都含“传感器查看器”的测试窗口复查。中文显示已恢复，未单独验收中文输入法。

### 手机能访问，电脑怎样访问同一个桌面

手机 AVNC 连 Debian 的容器内网地址，端口 `5901`。电脑只需要访问手机的局域网 SSH 端口。本机用 `2222 → 22`，普通用户配独立公钥，限制来源，关闭 SSH 密码和 root 远程登录。电脑上的 VNC 客户端经 SSH 隧道连同一个桌面，电脑侧仅绑定 `127.0.0.1`。没有把 `5901` 直接开放到家庭网络。

`ssh mi9` 中的 `mi9` 是电脑 OpenSSH 配置中的别名，保存了实际地址、端口、用户名和密钥路径。FinalShell 里另建同名会话即可。日常 Wi-Fi 登录不依赖 USB 或无线 ADB。手机换 IP 后更新主机地址，首次连接或指纹有变化时从手机端独立核对。

### 能看到桌面，怎样证明 GPU 真在画

一开始给容器开放 GPU 后，Xtigervnc 自动选择渲染节点，桌面端口迟迟没有监听。最后将两段工作分开。

| 环节 | 本机做法 | 怎么知道它工作了 |
| --- | --- | --- |
| 虚拟显示 | Xtigervnc 以 `-rendernode ""` 启动，自身使用软件显示路径 | `5901` 开始监听，AVNC 与电脑都能看到桌面 |
| 应用图形 | 支持 KGSL 的 Mesa，使用 Zink 将 OpenGL 转到 Vulkan，再由 Turnip 访问 Adreno 640 | 应用报告 `Accelerated: yes`，渲染器包含 `Turnip Adreno (TM) 640`，进程实际打开 `/dev/kgsl-3d0` |
| 像素验证 | 用同一桌面环境绘制两帧不同颜色的三角形 | 分别用 `glReadPixels` 与 X11 的 `XGetImage` 读出同一位置，前后两组颜色均一致 |

最有价值的一步是同时检查渲染器和屏幕上的结果。只看见 GPU 设备节点，不能确认应用在用它。只看见三角形，也排除不了软件渲染。手机重启后再次用 XFCE 会话的实际环境复测，两帧都通过。**验证范围是 OpenGL 应用绘图**，VNC 硬件编码、浏览器硬解和所有应用的兼容性尚无结论。

## 9. 开始日常使用后才遇到的问题

安装 `hardinfo` 和 `fastfetch` 时，总计 27.5 MB 的软件包下了好几分钟还没下完。我们由此重新检查了软件源。用同一个 ARM64 软件包、同一部手机分别测速，清华镜像与阿里镜像都能得到正确文件，但当次清华的常规更新索引更接近官方。最终主源和常规更新切换到清华 HTTPS，安全更新继续使用 Debian 官方 HTTPS。当时清华安全索引比官方晚约四小时，选择依据与[清华镜像站的同步提醒](https://mirrors.tuna.tsinghua.edu.cn/help/debian/)一致。

另一个细节更容易造成浪费。这份 rootfs 有安装后自动清理缓存的钩子。中断下载时先确认仍在下载阶段，释放锁后只清理那一个半包。刷新索引时暂时避开会删除完整缓存的钩子，核对 20 个完整包未变，最后只补下 20.7 MB。APT 记录这次传输约 2 秒，解包和配置另花了几十秒。这个速度只代表当次网络。

Debian 13 上 `hardinfo` 是过渡包，执行程序叫 `hardinfo2`。中文菜单入口为“硬件信息”。`fastfetch` 能看到 8 核 SM8150 和定制内核。工具看到的范围由共享内核与容器权限共同决定。

<a id="verification"></a>

## 10. 做到哪一步，才算这次实验成功

| 检查点 | 结果 | 证据边界 |
| --- | --- | --- |
| 系统共存 | 已实测 | MIUI 正常进入桌面、可解锁，Magisk 与 SELinux Enforcing 保持可用 |
| 配套模块 | 已实测 | 34 个模块与 4 份索引全部核对，真机活动模块 29 个。声卡与音频服务存在，未覆盖所有音频路径 |
| 手机与电脑访问 | 已实测 | 手机 AVNC、电脑 VNC 隧道、Wi-Fi SSH、USB 备用 SSH 及 Wi-Fi SFTP |
| 桌面与显卡 | 已实测 | 中文标题、1280 × 720 桌面、OpenGL 绘图与两帧像素回读 |
| 服务与重启 | 已实测 | Java 请求、Docker 任务与桥接、一次整机正常重启后的容器和服务自启 |
| 蜂窝业务 | 后续使用反馈 | 首轮未插 SIM 卡。机主后续反馈 SIM 卡、通话和移动数据正常，未记录独立测试数据 |
| 长期运行 | 有使用反馈 | 机主反馈温控、功耗和长期使用正常，尚无量化曲线、统一时长记录或 OTA 恢复演练 |
| 完整安全等价与恢复演练 | 未证明 | 没有厂商签名或配套 RTIC 记录，未做整套 CTS/VTS 和真机恢复写入 |

Droidspaces 7.6.0 启动时还会修改 Android 后台进程上限并影响深度、轻度空闲模式。本机测试后恢复了先前设置，之后再次启动仍可能被改动。Android 与默认特权容器共享内核，即使 SELinux 保持 Enforcing，也不适合把这套环境直接当作不受信任任务的隔离边界。

**给下一位移植者的建议**　从自己的手机留下三份记录。第一份写原厂究竟缺什么，第二份写 Android 在什么时候需要哪些驱动，第三份写你的真实负载怎样才算跑通。三份记录都能回答，才知道下一步该改内核、调整用户空间，还是到此为止。

## 配套文档

| 想继续做什么 | 从哪里开始 |
| --- | --- |
| 对照内核选项，理解驱动卷的构建与核验 | [内核配置和构建笔记](./docs/kernel-notes.md) |
| 自己搭 Debian 桌面、SSH、VNC 和 GPU 检查 | [Debian 运行笔记](./docs/debian-notes.md) |
| 迁移到另一台手机，或者提交一份可比较的反馈 | [分阶段验收与故障排查表](./docs/validation.md) |

欢迎分享成功和失败两类结果。反馈时请写设备代号、固件、内核分支、Droidspaces 与 systemd 版本，以及最后一项成功的检查。不要提交完整启动镜像、校准文件、账号、密钥、网络地址或未经处理的日志。
