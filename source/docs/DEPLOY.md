# 在自己的设备上准备部署

这里有两个互相独立的入口。要把已运行的 Debian 配成桌面，直接看第二节。所有命令都标明了运行位置。示例中的 `LINUX_USER`、`PHONE_LAN_IP` 和本地路径都需要替换。工具不会连接手机、改分区或代为授予 root 权限。

## 一、在 Linux 构建机准备启动文件

先确认是小米 9 `cepheus` 国行 MIUI `V12.5.6.0.RFACNXM`。原工程使用已解锁的设备及 Magisk 31.1。其他系统、启动头、版本或修改过的 ramdisk 要单独验证。自行备份数据，并保存同版本原始 boot、当前可启动的 Magisk boot 和可用的 USB 恢复环境。不要把任何备份放在源码目录或公开附件里。

先运行 README 的编译流程。以下命令只生成本地文件，最后一个参数必须是包外尚不存在的私有目录。

```bash
python3 -I tests/boot.py "$OUT/dist"
python3 -I deploy/prepare-boot.py "$OUT/dist" "$HOME/private/own-magisk.img" "$HOME/private/cepheus-trial"
```

脚本校验内核摘要、v1 头、4096 字节页、系统版本字段、启动参数特征和 Magisk 的 initramfs 约定，沿用模板的 ramdisk 与命令行。它将新内核中唯一的 `skip_initramfs` 参数名换成 `want_initramfs`，重算头部 ID 后生成 `trial.img`。模板特征检查不能确定设备身份或 ramdisk 的可信来源。拒绝输入时，请回到固件与模板核对步骤。

仅在需要研究分区格式时，追加 `--with-footer` 并换一个新的输出目录。它额外生成 128 MiB 的 `boot-unsigned.img`，沿用该固件的属性序列，用随附 AOSP 工具生成并读回 SHA-256 footer。算法标记为 NONE，未用厂商密钥签名。自校验通过只说明文件内部一致。两个文件都可能携带个人信息，均不得随源码分发。

**停止条件**　恢复路径不明确、机型或版本不符、没有原始备份、没有核对运行版本时，不继续分区操作。源码包不提供自动刷写、修改 vbmeta 或写入 dtbo 的命令。进入系统后先在 Android 终端运行 `uname -r` 核对 `4.14.190-perf-mi9ds`，再看 `cat /proc/modules`、`cat /proc/mounts`、`getenforce`、开机提示及驱动日志。仅看到 MIUI 桌面不能证明已加载新内核。分别记录指纹、亮度、通话与移动数据、Wi-Fi、蓝牙、录放音、充电和待机，不推断未测项目。

## 二、在 Droidspaces 内配置 Debian

在 Android 的 Droidspaces 中先完成后台组件授权与检查。参考环境为 7.6.0、单套 Debian 13 ARM64、systemd、NAT 和独立镜像。先验证开机、容器启动、DNS 和包源，再启用容器自启。使用应用配置 TCP 2222 到容器 22 的转发，只允许可信来源。不要映射 5901。若要 GPU，打开 `enable_gpu_mode`，保留通用硬件访问关闭。实际驱动需要支持 KGSL 的 Mesa，普通发行版包未必具备。

在 Debian 管理终端确认有普通用户和 SSH 服务。先查看已有 Mesa 及被锁定的包，检查安装计划后再安装所缺依赖。下面给出新环境常见包名。

```bash
dpkg --print-architecture
systemctl is-system-running
apt-mark showhold
apt update
apt install openssh-server xfce4 dbus-x11 tigervnc-standalone-server tigervnc-tools xauth x11-utils x11-xserver-utils fonts-noto-cjk fontconfig mesa-utils python3 iproute2
fc-cache -f
```

用普通用户在 Debian 内创建独立的 VNC 口令。请勿复用 SSH 或系统登录密码。

```bash
umask 077
mkdir -p "$HOME/.config/mi9-vnc"
tigervncpasswd "$HOME/.config/mi9-vnc/passwd"
```

将 `deploy/debian` 放在容器内管理员控制的目录，核对内容后用容器 root 执行。安装器要求 Droidspaces NAT、ARM64、systemd 和普通用户，遇到同名文件会退出，已有桌面应先比较差异。不要在当前正常使用的设备上重复安装。

```bash
cd deploy/debian
bash install.sh LINUX_USER
systemctl cat mi9-desktop.service
systemctl start mi9-desktop.service
sh check.sh
```

确认桌面可用后，再由容器管理员运行 `systemctl enable mi9-desktop.service`。这是容器内桌面的自启，Android 开机后是否启动容器由 Droidspaces 管理。若需停用，运行 `systemctl disable --now mi9-desktop.service`。故障先查看 `journalctl -u mi9-desktop.service -b`。更换字体后，旧窗口标题仍是方框时，先保存工作并重开 XFCE 会话。

## 三、通过电脑 SSH 访问

在电脑上单独生成用于该设备的密钥。先确认目标文件名未用过。

```bash
ssh-keygen -t ed25519 -f ~/.ssh/mi9_lab_ed25519
```

只将 `.pub` 一行加入容器中普通用户的 `~/.ssh/authorized_keys`。该用户应拥有目录和文件，权限分别为 700 和 600。启动 SSH 前检查 `sshd -t`、主机公钥指纹、允许的用户和认证方式。登录时核对主机指纹。转发需要 sshd 允许本地转发到 `127.0.0.1:5901`。本包不会改写现有 SSH 认证策略。

把 `deploy/ssh-config.example` 复制到电脑用户目录，替换主机和用户占位符，合入个人的 `~/.ssh/config`。运行 `ssh mi9-lab` 并保持连接。电脑的 VNC 客户端选择主机 `127.0.0.1`、端口 `15901`。使用 Xshell 时填写手机局域网地址、端口 2222、普通用户和个人私钥，再添加同样的本地转发。公开模板只在容器回环监听，手机端 AVNC 若要连接也需要本地隧道。原工程直连容器地址的配置没有随包发布。

普通用户登录后运行 `mi9-gpu` 查看渲染器，运行 `mi9-gpu-check` 做短时着色与像素读回测试。只有 KGSL 可访问、Mesa 支持该路径、渲染器显示 Adreno 640 时才判断为硬件渲染。`mi9-software glxinfo -B` 用作软件对照。VNC 服务端始终走软件显示，应用检测失败时自动回落。不要把 GPU 节点改成全员可写。
