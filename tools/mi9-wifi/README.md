# 在 Anland 的 KDE 托盘管理小米 9 的 Wi-Fi

[English quick start](README.en.md)

从 Anland 的 KDE 桌面扫描热点、查看信号、连接网络。Debian 托盘通过本机 Unix 套接字向 Android 端发送请求，实际关联和凭据保存由 MIUI 负责。一次切换会同时改变 MIUI 和容器使用的无线网络，SSH、VNC 和无线 ADB 可能中断。建议在手机屏幕上操作切换。

![Wi-Fi 列表和连接确认框，使用模拟热点](preview.png)

## 适用环境

- 小米 9（`cepheus`）、Android 11。原型的真机环境是国行 MIUI `V12.5.6.0.RFACNXM`。
- Magisk 已正常工作，Droidspaces 内能启动 Debian 13 ARM64，Anland 已能打开 KDE Wayland 桌面。KDE 会话的 `XDG_RUNTIME_DIR` 必须是 `/run` 下的稳定目录，权限为 `0700`，所有者是桌面用户。桌面 UID 须与 Android 从本机套接字看到的 UID 一致。
- 工具作为可选源码单独安装。它使用 Android 11 的 Wi-Fi 内部接口，其他 ROM 或 Android 版本需要重新适配。Android 侧由 Magisk 的 `service.d` 启动，可以通过 shell 检查进程。
- 支持已保存的个人加密网络、WPA/WPA2、WPA3、WPA2/WPA3 混合，以及开放和 OWE 网络。新建混合网络配置使用 WPA2。企业认证、WEP、隐藏热点以及非常规凭据请在 MIUI 设置中处理。

## 安装

### 1. 在电脑上构建 Android 端

准备 JDK 17、ADB、Git、Bash、curl 和 sha256sum。Windows 可用 Git Bash 构建，并在 PowerShell 里运行 ADB 命令。请使用 [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools) 和你安装的 JDK。

下载仓库源码后进入 `tools/mi9-wifi`，或者用下面的方式仅检出工具目录。

~~~sh
git clone --filter=blob:none --sparse https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces.git
cd Xiaomi-Mi9-Cepheus-MIUI-Droidspaces
git sparse-checkout set tools/mi9-wifi LICENSES
cd tools/mi9-wifi
bash build.sh
~~~

构建脚本从 Google 下载并按固定 SHA-256 验证 D8 工具所在的 R8 包，再生成 `build/wifi.jar`。有现成的同版本工具时，放到 `build/r8-8.3.37.jar` 即可复用。原始工具链不会随本目录分发。

### 2. 在 Debian 中安装 KDE 托盘

把 `tray.py`、`mi9-wifi.desktop` 和 `install-debian.sh` 复制到 Debian 的同一个目录，例如通过现有的 SFTP 或 SSH。打开 **Anland 里的 KDE Konsole**，进入那个目录，再执行：

~~~sh
sudo apt update
sudo apt install --no-install-recommends python3-pyqt6
bash install-debian.sh
~~~

记下脚本输出的 **运行目录** 和 **UID**。脚本按当前会话安装应用入口和自动启动项。在 KDE 的应用菜单搜索「小米 9 Wi-Fi」即可手动打开。首次打开可能显示正在等待手机端服务。

### 3. 在手机端启用桥接

在 Droidspaces 确认容器名称。打开 ADB 并授权电脑。用 `adb devices` 确认只有目标小米 9 在线，连接多台设备时给下面每条命令加同一个 `-s SERIAL`。在电脑上的工具目录执行：

~~~sh
adb shell "mkdir -m 700 /data/local/tmp/mi9-wifi-stage"
adb push build/wifi.jar mi9-wifi.sh install-android.sh /data/local/tmp/mi9-wifi-stage/
adb shell "su -c 'sh /data/local/tmp/mi9-wifi-stage/install-android.sh CONTAINER RUNTIME_DIR UID'"
~~~

把最后一行的三个占位值替换成 Droidspaces 的容器名和第 2 步的两项输出。首次运行 `su` 时按手机上的 Magisk 提示授权。安装器检查设备型号与 Android 版本，将桥接装入 `/data/adb/mi9-wifi` 并立即启动。已有安装会被保留，升级请先按下文停用并卸载。成功后删除刚才推送的三份临时文件，再移除该临时目录。

## 扫描与连接

1. 在 MIUI 打开 Wi-Fi。进 Anland，点击 KDE 右下角的无线信号图标。如果被藏起来，展开托盘的小箭头，或从应用菜单打开「小米 9 Wi-Fi」。
2. 点「重新扫描」，等几秒读入列表。MIUI 若限制连续扫描，列表可能暂时显示上次的结果。「已连接」是当前网络，「已保存」表示可复用 MIUI 的配置。
3. 点击目标热点，核对名称。在新加密网络的输入框填写密码，或在已保存的个人热点选择直接复用配置。点「取消」会退出确认。点「连接」后等顶部出现「已连接」和目标名称。
4. 如果 Wi-Fi 切换后旧 SSH 或 VNC 断开，到 MIUI 查看手机在新网络上的 IP，再更新电脑端连接地址。有网页认证的热点可能需要在浏览器里完成认证。

## 排查、停用与卸载

| 现象 | 检查方法 |
| --- | --- |
| 托盘没有图标 | 在 Anland KDE 的应用菜单搜索「小米 9 Wi-Fi」。确认使用 KDE Wayland，并有 `python3-pyqt6` |
| 一直等待 MIUI | 在 ADB 中运行 `adb shell "su -c 'pidof mi9.wifibridge'"`。重新核对 `/data/adb/mi9-wifi/settings` 的三行是否和容器名、运行目录、UID 一致 |
| 看不到热点 | 用 MIUI 确认 Wi-Fi 已开启、手机能找到该热点，再稍等片刻扫描 |
| 连接未确认 | 在 MIUI 核对密码或认证提示。企业认证、隐藏网络请在 MIUI 内连接 |
| 手机重启后桥接未启动 | 确认 Magisk 正常，且 `/data/adb/service.d/mi9-wifi.sh` 有执行权限。可通过 root shell 运行该脚本，随后从 KDE 菜单打开托盘 |

**临时停用**时，在 Android root shell 创建 `/data/adb/mi9-wifi/disable`，用 `pidof mi9.wifibridge` 和 `ps -A` 核对进程，再对该 PID 执行 `kill -TERM PID`。恢复时移除这个空文件，再运行 `sh /data/adb/service.d/mi9-wifi.sh`。若不想在 KDE 自动启动，可在系统设置的「自动启动」中停用项目。

**卸载**时，先按上述办法停止 Android 进程。移除 `/data/adb/service.d/mi9-wifi.sh` 和 `/data/adb/mi9-wifi` 中自己的 `wifi.jar`、`settings`、`pid`、`disable`，再用 `rmdir` 移除空目录。如果从个人原型迁移，停止原服务后也移除它的 `boot.sh` 副本。在 Debian 退出托盘进程，移除 `/opt/mi9-wifi/tray.py` 及当前 KDE 配置和应用目录中的两份 `mi9-wifi.desktop`。重新登录后会话的临时套接字会消失。MIUI 已保存的 Wi-Fi 配置仍在系统设置中。

## 工作原理和验证范围

- [WifiBridge.java](WifiBridge.java) 在 Magisk root 域内调用 Android Wi-Fi 服务。[tray.py](tray.py) 用 PyQt6 构建 KDE 托盘和窗口。双方检查套接字对端的 UID，且 Android 会核对会话目录的所有者与权限。没有 TCP 监听。与桌面同 UID 的进程拥有调用该接口的权限。
- 密码只在确认连接时经本机套接字交给 MIUI。托盘不把密码存文件、写日志或放进进程参数。扫描数据会在当前桌面进程中用于生成列表。
- 原型在小米 9 上验证了真实扫描、状态读取、已保存网络识别和托盘点击。密码校验、取消、连接状态及超时经过模拟测试。公开版新增了可配置的容器与桌面参数。真机实际切换网络、冷启动自启仍待验证。
- 在已装 PyQt6 的 Debian 可运行 `python3 test_ui.py tray.py` 自测，或运行 `python3 preview.py tray.py preview.png` 用虚构热点生成预览。

原创工具采用 [MIT](../../LICENSES/MIT.txt)。说明和预览采用 [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt)，归属 zeyouwang。第三方依赖由各项目按其许可提供。
