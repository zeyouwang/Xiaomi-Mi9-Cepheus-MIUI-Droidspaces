# Debian 运行笔记

从这里开始，假设 Android 已能稳定启动，Droidspaces 的必需项能通过检查。下面各段可单独使用。**先阅读每段的执行位置。** 文中的示例名称 `mi9` 可以替换，`PHONE_LAN_IP`、`DEBIAN_NAT_IP`、`LINUX_USER` 等均要换成自己环境的值。

## 一、用最少的变量完成首次启动

**执行位置　Android 的 Droidspaces 应用。** 按[官方安装说明](https://www.droidspaces.org/docs/installation-android.html)确认 root 授权和后台组件，按提示完成必要的重启。先创建一套与设备架构一致的 rootfs。这里用 Debian 13 ARM64，最终只运行了这一套系统。本次手机桌面使用容器中的 XFCE、TigerVNC 和手机上的 AVNC。

| 选项 | 本机选择 | 为什么按这个顺序 |
| --- | --- | --- |
| 容器名、主机名 | 都是 `mi9` | 让服务和连接记录容易识别 |
| 网络 | NAT，后续固定容器地址 | 先验证 DNS 和出网，再添加入口 |
| 存储 | 内部存储上的 8 GiB ext4 稀疏镜像 | 先搞清镜像上限与实际占用，后续增加 Docker 负载需要额外空间 |
| 运行模式 | 本次为默认特权容器，SELinux Enforcing | 仅运行可信程序。此实验没有验证非特权模式下的整套服务 |
| Android 存储与通用硬件访问 | 两者均关闭 | 图形阶段只打开 GPU 访问 |
| 资源层级 | 本机使用 cgroup v1 | 确认当前宿主和 systemd 版本后再决定，勿直接沿用 |
| 自启 | 首次关闭，稳定后再开 | 先能可靠地启动、停止和重新进入容器 |

本机用到的以下字段是 **7.6.0 配置摘录**，不构成完整的 `container.config`。优先用应用或对应版本的 CLI 设置，保留应用生成的路径、地址与其他字段。不同 rootfs 中的预装软件也可能不同。

```ini
net_mode=nat
use_sparse_image=1
sparse_image_size_gb=8
force_cgroupv1=1
enable_android_storage=0
enable_hw_access=0
selinux_permissive=0
```

本次先确认 v1 的 cpu、cpuset、memory、freezer 等控制器实际可用，再让容器的环境文件由 `env_file` 指向。该文件内单独一行是 `SYSTEMD_CGROUP_ENABLE_LEGACY_FORCE=1`。保存配置后应在无未保存工作时重新启动容器。此项依赖本项目使用的 systemd 257。[systemd 258 的发布说明](https://github.com/systemd/systemd/releases/tag/v258)明确移除了旧层级支持。

**执行位置　Debian 终端。** 下面是只读核对。若在 Android shell 里运行，PID 1 当然仍会是 Android 的 init。

```sh
cat /etc/os-release
dpkg --print-architecture
ps -p 1 -o comm=
systemd --version | head -n 1
systemctl is-system-running
systemctl --failed --no-pager
cat /proc/1/cgroup
findmnt -t cgroup,cgroup2
df -h /
ip -4 -br addr show dev eth0
ip -4 route show default
getent hosts deb.debian.org
```

本次看到 `arm64`、`systemd`、`running`，失败单元为 0。要区分 `eth0` 上的容器地址与 Docker 后续创建的 `docker0` 地址。SSH 和 VNC 出问题时，先回到这里确认网络租约是否已到位。

## 二、按自己的网络选软件源

**执行位置　Debian 的 root 终端。** 先查看 `/etc/apt/sources.list` 和 `/etc/apt/sources.list.d/` 中实际使用的文件。本机使用 deb822 格式的 `debian.sources`。[Debian 的 sources.list 手册](https://manpages.debian.org/trixie/apt/sources.list.5.en.html)说明了各字段。

1. 确认当前发行版、架构和签名密钥文件。备份原文件到软件源目录之外。保留已有组件、`Signed-By` 和安全更新条目。
2. 比较**同一发行版、同一架构、同一文件**。既看实际包传输时间，也看 `InRelease` 的日期。最终让 APT 校验签名和包摘要。不要只看 ping。
3. 本机主源选择 [清华 Debian 镜像](https://mirrors.tuna.tsinghua.edu.cn/help/debian/)，普通更新为 `trixie-updates`。安全更新走 Debian 官方。若其他地区或运营商的结果不同，按实测选择。
4. 等并发安装完成后刷新索引，再看候选版本来自哪里。以下示例不会执行升级。

```sh
apt-get -o APT::Update::Error-Mode=any update
apt-cache policy hardinfo2 fastfetch
apt-get --simulate install hardinfo fastfetch
```

本机的两个 URI 配对如下。仅适用于 Debian 13，其他发行版不要跨版本照抄。

| Suites | URIs |
| --- | --- |
| `trixie trixie-updates` | `https://mirrors.tuna.tsinghua.edu.cn/debian` |
| `trixie-security` | `https://deb.debian.org/debian-security` |

换源时，原来的安装还停留在慢速下载阶段。确认还处于传输阶段且没有进入 dpkg 解包后，经授权中止下载。等锁释放，删除了当次唯一的未完成文件，其他 20 个完整包保持不变。这台机器的 `docker-clean` 钩子会在更新时清理包缓存，所以这一次刷新索引临时排除了该钩子，安装结束后保留系统原来的清理行为。**不要手删 APT 锁文件，也不要在 dpkg 配置期间中断电源。**

## 三、先验证后台服务

**执行位置　Debian 终端。** 先检查已有程序和包版本，再决定要装什么。下面是本机用到的 Debian 包名，预装的 Mesa 与桌面组件需先核对依赖和版本，特别是带有定制图形驱动的 rootfs。

| 用途 | 本机包或命令 | 最少要验证的行为 |
| --- | --- | --- |
| SSH | `openssh-server` | 普通用户用自己的密钥登录，并能打开 UTF-8 终端 |
| 图形 | `xfce4-session`、`tigervnc-standalone-server`、`fonts-wqy-microhei` | 桌面可见、输入有效、窗口标题能显示中文 |
| Java | `openjdk-21-jre-headless` | 可运行真实应用并多次响应请求 |
| Docker | `docker.io` | 能跑 ARM64 任务、保留卷内数据、访问回环映射端口 |
| 系统信息 | `hardinfo`、`fastfetch` | 应用菜单出现“硬件信息”，终端可显示内核和 CPU |

```sh
java -version
systemctl is-active ssh
systemctl is-active docker
systemctl --failed --no-pager
```

**执行位置　Debian 内已有 Docker 管理权限的终端。** 下面只查询守护进程，不下载镜像。普通用户用不了 Docker socket 时，先用已有的管理员终端核实，避免为了测试放宽整个 socket 的权限。

```sh
docker version
docker info --format '{{.Architecture}} {{.Driver}} {{.CgroupDriver}} {{.CgroupVersion}}'
```

本机得到 `aarch64 overlay2 cgroupfs 1`。为将“镜像仓库是否可达”和“容器能否运行”分开，测试用已核对的 ARM64 静态 BusyBox 制作本地临时镜像。让第一个任务写标记到命名卷，第二个任务读回，最后通过桥接网络让临时 HTTP 服务仅映射到 Debian 的回环端口。逐项验证后只回收自建资源。参见 [Docker 运行参数](https://docs.docker.com/engine/containers/run/)。

Java 测试同样只监听回环地址。客户端检查返回的架构、Java 主版本、请求序号。这样即使第一次请求成功，后续服务崩溃或重启也能被察觉。

## 四、分清三个地址，再接入同一个桌面

| 地址 | 谁能直接用 | 本次用途 |
| --- | --- | --- |
| `PHONE_LAN_IP` | 能到达手机的家庭局域网设备 | 电脑连接手机的 SSH 转发端口 |
| `DEBIAN_NAT_IP` | Android 和容器内能路由到它的进程 | 手机 AVNC 的目标，也是 SSH 服务端转发 VNC 时的目标 |
| `127.0.0.1` | 当前设备或当前网络命名空间自己 | 电脑上的 VNC 客户端连接电脑本地的 SSH 转发入口 |

**执行位置　Droidspaces 配置与 Debian 管理终端。** 本机固定容器 NAT 地址，配置 `port_forwards=2222:22/tcp`。只允许可信局域网及必要的手机侧连接。在 Debian 中建立普通用户，将本人的公钥加入该用户的 `authorized_keys`。先验证新连接，再收紧登录策略，保留手机端可用的管理终端。该案例没有开放 root 远程登录。

**执行位置　电脑。** 按 [Windows OpenSSH 密钥说明](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_keymanagement)建立自己的专用密钥。在用户目录的 `.ssh/config` 中追加独立的主机段，先检查没有重名条目。下方 `mi9_ed25519` 是示例私钥文件名。私钥保留在客户端，服务端只登记公钥。

```sshconfig
Host mi9
    HostName PHONE_LAN_IP
    Port 2222
    User LINUX_USER
    IdentityFile ~/.ssh/mi9_ed25519
    IdentitiesOnly yes
    ServerAliveInterval 30
```

首次连接时，将提示的主机密钥指纹和从手机上独立读取的同一算法指纹进行比较。例如在 Debian 管理终端用 `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` 核对 Ed25519。若提示指纹改变，先查地址、重装记录和主机身份。

```sh
ssh mi9
```

FinalShell 的做法是在新建 SSH 会话时填写手机地址、转发端口、Debian 普通用户名，方法选“公钥”，在私钥处导入自己的客户端密钥。软件内保存的会话名和 OpenSSH 配置里的别名分别管理。[FinalShell 导入界面示例](https://docs.dmit.io/zh/guide/instance/connect/finalshell)

### 先确认 VNC 服务确实监听

**执行位置　Debian 终端。** 本机使用一个普通用户的 XFCE 会话和 TigerVNC 的显示号 `:1`，端口明确设为 `5901`。服务只绑定容器内网地址，限制来源为手机侧网关与本机回环路径，配置独立 VNC 认证。请勿在路由器上暴露此端口。

```sh
ss -ltn | grep -E ':(22|5901)[[:space:]]'
pgrep -x Xtigervnc
pgrep -x xfce4-session
pgrep -x xfwm4
```

- **手机**　AVNC 直接连 `DEBIAN_NAT_IP`、端口 `5901`。桌面密码和 Debian 用户密码各自管理。
- **电脑**　确认 SSH 服务端允许本地转发，并允许访问指定容器地址的 `5901`。在电脑单独的终端里保持下面的隧道，VNC 客户端连接 `127.0.0.1` 的默认端口 5900。请先替换 `DEBIAN_NAT_IP`。转发目标由 SSH 服务端发起连接，若 VNC 只绑定了容器内网地址，目标不能写成容器的回环地址。

```sh
ssh -N -T -o ExitOnForwardFailure=yes -L 127.0.0.1:5900:DEBIAN_NAT_IP:5901 mi9
```

关闭查看器、停止 SSH 隧道、结束 XFCE 会话、停止 Debian 容器，是四件不同的事。只想离开桌面时，断开查看器即可。结束图形会话会关闭里面的应用。由 systemd 独立管理的后台服务可继续运行。

## 五、定位中文方框

**执行位置　XFCE 桌面里的普通用户终端。** 先看 locale 和字体选择，再检查具体负责渲染的进程。不同进程可能在安装字体前后分别启动。

```sh
locale
fc-list :lang=zh family | head
fc-match 'sans-serif:lang=zh-cn'
fc-match 'monospace:lang=zh-cn'
xfconf-query -c xsettings -p /Gtk/FontName
xfconf-query -c xfwm4 -p /general/title_font
```

本机使用 `zh_CN.UTF-8`、文泉驿微米黑 10、等宽微米黑 10、标题微米黑粗体 9。若字体匹配已经正常，按影响范围依次重开应用、刷新对应桌面组件，最后才考虑在保存工作后重新登录 XFCE。用同一个词同时检查窗口标题、正文与终端，避免只确认一个测试标签。中文输入法需要另外配置。

## 六、把虚拟显示和应用加速分开检查

**执行位置　Droidspaces 设置、Debian 服务和桌面终端。** 对本机先启用 `enable_gpu_mode=1`，保留 `enable_hw_access=0`。确认桌面普通用户属于能访问 GPU 节点的组，修改组后需要新的登录会话。避免把设备节点改成所有用户可写。可参考 [Droidspaces 的显示和 GPU 指南](https://www.droidspaces.org/docs/graphics-and-audio.html)。

**第一步，先保证虚拟显示能起来。** 本机仅对 Xtigervnc 进程指定 `LIBGL_ALWAYS_SOFTWARE=1` 与 `GALLIUM_DRIVER=llvmpipe`，并使用 `-rendernode ""`。在[本次 TigerVNC 版本](https://manpages.debian.org/trixie/tigervnc-standalone-server/Xtigervnc.1.en.html)中，空路径关闭 DRI3 渲染节点的自动选择。要保留其他认证、监听地址及会话参数。

**第二步，在桌面普通用户的终端确认图形栈。** 这份 rootfs 有支持 KGSL 的 Mesa。Debian 软件包登记的版本和实际加载的驱动可能不同。先看 `apt-mark showhold`、ICD 文件、设备权限和渲染器，再决定是否更改 Mesa 包。

```sh
id
ls -l /dev/kgsl-3d0
ls /usr/share/vulkan/icd.d/
apt-mark showhold
glxinfo -B
```

**第三步，只在当前终端的子进程试验。** 本机的 Vulkan ICD 文件名如下。如果本机目录中不存在同名文件，先查驱动构建和安装路径。普通 Debian 上设置环境变量并不能凭空补出 KGSL 后端。

```sh
(
    unset LIBGL_ALWAYS_SOFTWARE
    export MESA_LOADER_DRIVER_OVERRIDE=zink
    export GALLIUM_DRIVER=zink
    export LIBGL_KOPPER_DRI2=true
    export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/freedreno_icd.aarch64.json
    export MESA_VK_WSI_DEBUG=sw
    glxinfo -B
)
```

这里使用 [Mesa Zink](https://docs.mesa3d.org/drivers/zink.html) 将 OpenGL 映射到 Vulkan，[Turnip](https://docs.mesa3d.org/drivers/freedreno.html) 负责 Adreno 上的 Vulkan 渲染。共享内存呈现与 GPU 绘制可以同时存在。上述参数是这份 Mesa 构建上的实验组合。本机的 OpenGL 字符串显示 `Mesa 27.0.0-devel`，不保证不同版本接受相同参数。

**第四步，排除软件渲染和空白画面。** 本机在启动 XFCE 之前先做有超时的渲染器探测。失败则保留软件绘图，避免整套桌面无法登录。成功时才让 XFCE 和新应用继承上面的变量。下表是整机重启后普通用户环境的一次取样，颜色用 RGB 表示。

| 测试帧 | OpenGL 回读 | X11 窗口回读 | 背景对照 |
| --- | --- | --- | --- |
| 第一帧 | (55, 209, 166) | (55, 209, 166) | (20, 37, 57) |
| 第二帧 | (243, 157, 59) | (243, 157, 59) | (20, 37, 57) |

复现思路是建一个自己的小窗口，连续绘制两个不同颜色的三角形。提交后分别对图元内部和背景取样。对照 `glReadPixels` 与窗口系统的读数，同时记录渲染器、`Accelerated` 状态和本进程的 KGSL 句柄。本次原生 Vulkan 查询也识别到 Turnip Adreno 640。实际视频编码、跨网络画质和 VNC 帧率需另行评价。

## 七、最后再开启自启

容器端 `run_at_boot=1` 只解决“手机启动后谁拉起容器”。容器内部仍需分别为 SSH、Docker 和桌面安排启动方式。这里将桌面作为普通用户服务运行，使用独立运行目录与 X 授权文件。服务在启动前最多等待约 45 秒，直到 `eth0` 有符合预期的 IPv4 地址和默认路由。失败按有限次数重试。`mi9-desktop` 是本机自建服务名，官方新装环境不会自动出现。

最后一次验证前先正常停掉容器，再让手机完成一次正常重启。检查开机标识确实变化、Droidspaces 显示自动启动、未手动进入容器就能从电脑 SSH 登录，再看服务状态、VNC 画面与 GPU。区分“已解锁后服务可用”和“首次解锁前就能无人工干预运行”。本项目只验证到前一种。
