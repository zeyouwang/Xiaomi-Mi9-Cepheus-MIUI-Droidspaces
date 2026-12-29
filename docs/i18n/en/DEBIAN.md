# Debian operating notes

[English home](../README.en.md) · [Documentation](INDEX.md)

Assume that Android boots reliably and Droidspaces passes its required checks. Use the sections independently. **Check where each command runs first.** `mi9` is a sample name. Replace `PHONE_LAN_IP`, `DEBIAN_NAT_IP`, `LINUX_USER` and similar placeholders with local values.

## 1. Minimize variables on the first boot

**In the Android Droidspaces app**, follow the [official instructions](https://www.droidspaces.org/docs/installation-android.html) to authorize root, check the backend and reboot when required. Create one rootfs matching the device architecture. We used a single Debian 13 ARM64 system with XFCE and TigerVNC in Debian and AVNC on the phone.

| Option | Selection | Reason |
| --- | --- | --- |
| Container and hostname | Both `mi9` | Recognizable services and connection profiles |
| Network | NAT, fixed container address later | Verify DNS and outbound access before adding inbound paths |
| Storage | 8 GiB sparse ext4 image on internal storage | Understand capacity versus actual use and allow room for Docker |
| Runtime | Default privileged container, SELinux Enforcing | Run trusted software only. The full stack was not tested unprivileged. |
| Android storage and general hardware | Both off | Allow only GPU access at the graphics stage |
| Resource hierarchy | cgroup v1 here | Choose based on the host and systemd version |
| Autostart | Off until stable | First confirm repeatable start, stop and re-entry |

These are **excerpts from a 7.6.0 configuration**. Keep the rest of `container.config`, including generated paths and addresses. Prefer the app or matching CLI. Different root filesystems ship different software.

```ini
net_mode=nat
use_sparse_image=1
sparse_image_size_gb=8
force_cgroupv1=1
enable_android_storage=0
enable_hw_access=0
selinux_permissive=0
```

After checking actual v1 cpu, cpuset, memory and freezer controllers, we pointed `env_file` to an environment file containing `SYSTEMD_CGROUP_ENABLE_LEGACY_FORCE=1` on its own line. Save work and restart the container after saving the configuration. This setup uses systemd 257. The [systemd 258 release notes](https://github.com/systemd/systemd/releases/tag/v258) document removal of legacy hierarchy support.

**Inside Debian**, use these read-only checks. Android’s own shell would show Android init as PID 1.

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

We saw `arm64`, `systemd`, `running` and 0 failed units. Distinguish the container’s `eth0` from the `docker0` address Docker creates later. When SSH or VNC fails, check the network lease here first.

## 2. Choose repositories for your network

**As root in Debian**, inspect the active files in `/etc/apt/sources.list` and `/etc/apt/sources.list.d/`. Our rootfs used deb822 `debian.sources`. See the [Debian sources.list manual](https://manpages.debian.org/trixie/apt/sources.list.5.en.html).

1. Verify the release, architecture and signing key file. Back up originals outside the sources directory. Retain components, `Signed-By` and security entries.
2. Compare **the same release, architecture and file**. Measure package transfer time and check the `InRelease` date. Let APT verify signatures and package digests. Ping alone tells you little.
3. We used the [Tsinghua Debian mirror, instructions in Chinese](https://mirrors.tuna.tsinghua.edu.cn/help/debian/) for main and `trixie-updates` and official Debian for security updates. Choose based on your own connection.
4. Wait for other installs to finish, refresh indexes and inspect candidate origins. This example performs no upgrade.

```sh
apt-get -o APT::Update::Error-Mode=any update
apt-cache policy hardinfo2 fastfetch
apt-get --simulate install hardinfo fastfetch
```

The URI pairs below apply only to Debian 13. Avoid mixing releases.

| Suites | URIs |
| --- | --- |
| `trixie trixie-updates` | `https://mirrors.tuna.tsinghua.edu.cn/debian` |
| `trixie-security` | `https://deb.debian.org/debian-security` |

The original installation was still downloading. After confirming dpkg had not begun unpacking and obtaining permission, we stopped that transfer, waited for the lock to clear and removed only the incomplete file. All 20 complete packages remained intact. This rootfs’s `docker-clean` hook would clear the cache on update. We excluded it just for that refresh and retained normal cleanup afterward. **Never manually remove APT locks or interrupt power during dpkg configuration.**

## 3. Test background services first

**In a Debian terminal**, review installed software and versions before choosing packages. Pay particular attention to Mesa and desktop dependencies on a rootfs with custom graphics drivers.

| Purpose | Package or command | Minimum check |
| --- | --- | --- |
| SSH | `openssh-server` | Ordinary user signs in with their key and gets a UTF-8 terminal |
| Graphics | `xfce4-session`, `tigervnc-standalone-server`, `fonts-wqy-microhei` | Desktop visible, input works and Chinese titles render |
| Java | `openjdk-21-jre-headless` | An application responds repeatedly to requests |
| Docker | `docker.io` | ARM64 tasks, volume persistence and a published loopback port |
| System information | `hardinfo`, `fastfetch` | `硬件信息` (“Hardware Information”) in the menu, kernel and CPU visible in the terminal |

```sh
java -version
systemctl is-active ssh
systemctl is-active docker
systemctl --failed --no-pager
```

**Use an existing Docker administrator terminal in Debian** for the next query. It downloads no images. If a regular account lacks socket access, check with the administrator first and keep socket permissions restricted.

```sh
docker version
docker info --format '{{.Architecture}} {{.Driver}} {{.CgroupDriver}} {{.CgroupVersion}}'
```

We obtained `aarch64 overlay2 cgroupfs 1`. To separate registry connectivity from runtime support, we made a local disposable image from a verified static ARM64 BusyBox. Task one wrote a marker to a named volume. Task two read it back. Finally a temporary HTTP service used a bridge with a port published only to Debian loopback. We removed only our own test resources. See [Docker run options](https://docs.docker.com/engine/containers/run/).

The Java service also listened on loopback only. The client checked architecture, Java major version and request sequence to catch crashes or restarts after an initially successful response.

## 4. Use the right address for the same desktop

This section describes the development phone. For the current template, see [deployment instructions](DEPLOY.md) for a loopback-only server and client port `15901`.

| Address | Reachable from | Use in this test |
| --- | --- | --- |
| `PHONE_LAN_IP` | Home LAN devices with a route to the phone | Computer connects to the phone’s forwarded SSH port |
| `DEBIAN_NAT_IP` | Android and processes with a route into the container | AVNC target and SSH server’s VNC forwarding destination |
| `127.0.0.1` | Current host or network namespace | VNC viewer on the computer connects to the local SSH listener |

**In Droidspaces and a Debian admin terminal**, we fixed the NAT address and set `port_forwards=2222:22/tcp`. Restrict access to the trusted LAN and necessary phone connections. Create an ordinary account and add your public key to its `authorized_keys`. Verify a new login before tightening policy and keep an administrative terminal available on the phone. Remote root login was off.

**On the computer**, create a dedicated key using [Windows OpenSSH guidance](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_keymanagement). Check for duplicate aliases before appending a host section to `.ssh/config` in your home directory. `mi9_ed25519` is a sample private key filename. Keep the private key on the client and register only the public key on the server.

```sshconfig
Host mi9
    HostName PHONE_LAN_IP
    Port 2222
    User LINUX_USER
    IdentityFile ~/.ssh/mi9_ed25519
    IdentitiesOnly yes
    ServerAliveInterval 30
```

On first connection compare the host key fingerprint against the same algorithm read independently on the phone. For Ed25519, use `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` in the Debian admin terminal. If a fingerprint changes, check the address, reinstall history and host identity.

```sh
ssh mi9
```

In FinalShell create an SSH session with the phone address, forwarded port and ordinary Debian username. Select public key authentication and import your client key in the private key field. FinalShell names and OpenSSH aliases are independent. See the [FinalShell example in Chinese](https://docs.dmit.io/zh/guide/instance/connect/finalshell).

### Verify the VNC listener first

**In a Debian terminal**, we used an ordinary user’s XFCE session and TigerVNC display `:1` with explicit port `5901`. It listened only on the internal address. Sources were limited to the phone gateway and local loopback path, with separate VNC authentication. Never expose this port on a router.

```sh
ss -ltn | grep -E ':(22|5901)[[:space:]]'
pgrep -x Xtigervnc
pgrep -x xfce4-session
pgrep -x xfwm4
```

- **Phone** — AVNC connects directly to `DEBIAN_NAT_IP` port `5901`. Use different desktop and Debian account passwords.
- **Computer** — Confirm that the SSH server permits local forwarding to port `5901` on that container address. Replace `DEBIAN_NAT_IP`, keep the tunnel below running in a separate terminal on the computer and connect the VNC viewer to `127.0.0.1` on default port 5900. The SSH server connects to the destination. If VNC binds only the internal address, container loopback cannot replace it.

```sh
ssh -N -T -o ExitOnForwardFailure=yes -L 127.0.0.1:5900:DEBIAN_NAT_IP:5901 mi9
```

Closing the viewer, ending the SSH tunnel, logging out of XFCE and stopping Debian are separate actions. Disconnect just the viewer to leave work open. Logging out of XFCE ends graphical applications. Independently managed systemd services can keep running.

## 5. Diagnose missing Chinese glyphs

**In an ordinary user terminal inside XFCE**, check locale and font selection first. Identify the process drawing each part of the window and whether it started before font installation.

```sh
locale
fc-list :lang=zh family | head
fc-match 'sans-serif:lang=zh-cn'
fc-match 'monospace:lang=zh-cn'
xfconf-query -c xsettings -p /Gtk/FontName
xfconf-query -c xfwm4 -p /general/title_font
```

We used `zh_CN.UTF-8`, WenQuanYi Micro Hei 10, its monospace variant at 10 and bold titles at 9. Once font matching works, reopen the affected application, then refresh the relevant desktop component. Save work before logging back into the entire XFCE session if needed. Test the same word in a title, window body and terminal. Chinese input requires separate setup.

## 6. Separate virtual display and application acceleration

**Use Droidspaces settings, Debian services and a desktop terminal.** We enabled `enable_gpu_mode=1` and kept `enable_hw_access=0`. Confirm the desktop account belongs to a group that can access the GPU node. Start a new login session after changing groups. Avoid world-writable device nodes. See the [Droidspaces display and GPU guide](https://www.droidspaces.org/docs/graphics-and-audio.html).

**First, get a working display.** Only the Xtigervnc process received `LIBGL_ALWAYS_SOFTWARE=1` and `GALLIUM_DRIVER=llvmpipe`, with `-rendernode ""`. In [this TigerVNC version](https://manpages.debian.org/trixie/tigervnc-standalone-server/Xtigervnc.1.en.html) an empty path disables automatic DRI3 render-node selection. Preserve the other authentication, binding and session parameters.

**Second, inspect the stack in the ordinary user’s desktop terminal.** This rootfs has KGSL-capable Mesa. Package database versions can differ from the driver actually loaded. Check `apt-mark showhold`, ICD files, device permissions and renderer before considering package changes.

```sh
id
ls -l /dev/kgsl-3d0
ls /usr/share/vulkan/icd.d/
apt-mark showhold
glxinfo -B
```

**Third, experiment only in child processes of this terminal.** The following Vulkan ICD filename is specific to this build. If it is absent, inspect driver build and installation paths first. Environment variables cannot add a missing KGSL backend to a standard Debian installation.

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

[Mesa Zink](https://docs.mesa3d.org/drivers/zink.html) maps OpenGL to Vulkan and [Turnip](https://docs.mesa3d.org/drivers/freedreno.html) handles Vulkan on Adreno. Shared-memory presentation can coexist with GPU drawing. These settings were tested with a driver reporting `Mesa 27.0.0-devel`. Other versions may interpret options differently.

**Fourth, rule out software rendering and blank frames.** We probed the renderer with a timeout before starting XFCE. Failure retained software rendering so the desktop remained usable. Success let XFCE and new applications inherit the variables. These RGB samples came from the ordinary user session after a phone reboot.

| Frame | OpenGL readback | X11 window readback | Background |
| --- | --- | --- | --- |
| 1 | (55, 209, 166) | (55, 209, 166) | (20, 37, 57) |
| 2 | (243, 157, 59) | (243, 157, 59) | (20, 37, 57) |

To repeat, draw two triangles in sequence with different colors in a small window. Sample inside each shape and on the background after submission. Compare `glReadPixels` with the window system readings. Record renderer, `Accelerated` and that process’s open KGSL handle. A native Vulkan query also identified Turnip Adreno 640. Video encoding, network image quality and VNC frame rate require separate evaluation.

## 7. Enable autostart last

`run_at_boot=1` starts the container after Android boots. SSH, Docker and the desktop still need separate startup configuration inside Debian. Our desktop ran as an ordinary user service with its own runtime directory and X authority file. It waited up to about 45 seconds for `eth0` to acquire the expected IPv4 address and default route, with bounded retries. `mi9-desktop` is our own service name. A fresh upstream installation does not create it.

For the final test we stopped the container normally, then rebooted the phone normally. We checked that the boot ID changed, Droidspaces reported autostart and SSH worked from the computer without manually opening the container. Then we checked services, VNC output and GPU. We verified availability after first unlock. Unattended operation before the first unlock remains unverified.

---

Next · [Staged acceptance and troubleshooting](CHECKLIST.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
