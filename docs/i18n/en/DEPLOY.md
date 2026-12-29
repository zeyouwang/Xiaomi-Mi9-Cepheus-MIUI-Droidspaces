# Prepare your own deployment

[English home](../README.en.md) · [Documentation](INDEX.md)

Boot packaging and Debian setup are independent. Start at section 2 if Debian is already running. Replace `LINUX_USER`, `PHONE_LAN_IP` and all sample paths. These tools never connect to a phone, change partitions or grant root access for you.

## 1. Prepare boot files on the Linux build computer

Confirm a Xiaomi Mi 9 `cepheus` running mainland China MIUI `V12.5.6.0.RFACNXM`. The development phone had an unlocked bootloader and Magisk 31.1. Check other systems, boot headers, versions or altered ramdisks separately. Back up personal data, retain the same-version factory boot and your currently bootable Magisk boot, and prepare a working USB recovery path. Keep backups outside the source tree and public attachments.

Follow the [source build procedure](SOURCE.md) first. These commands only generate local files. The last argument must be a new private directory outside the package.

```bash
python3 -I tests/boot.py "$OUT/dist"
python3 -I deploy/prepare-boot.py "$OUT/dist" "$HOME/private/own-magisk.img" "$HOME/private/cepheus-trial"
```

The script checks the kernel digest, v1 header, 4096-byte pages, OS version fields, boot argument patterns and the Magisk initramfs convention. It keeps the template’s ramdisk and command line. It renames the single `skip_initramfs` parameter in the new kernel to `want_initramfs` and recomputes the header ID to produce `trial.img`. A matching template cannot prove a phone’s identity or the ramdisk’s provenance. If input is refused, recheck the firmware and template.

For partition-format research only, add `--with-footer` with a fresh output directory. This also produces a 128 MiB `boot-unsigned.img`, preserving the firmware’s property order. The bundled AOSP tool writes and checks a SHA-256 footer. The algorithm is NONE and there is no vendor signature. Internal checks only establish consistency. Keep both files private and out of the source distribution.

**When to stop** — Do not proceed with partition operations if recovery is unclear, the phone or firmware differs, you lack the original backup or the running kernel is unverified. This kit has no commands to flash automatically, change vbmeta or write dtbo. In an Android terminal, check `uname -r` for `4.14.190-perf-mi9ds` first. Then inspect `cat /proc/modules`, `cat /proc/mounts`, `getenforce`, startup alerts and driver logs. Seeing the MIUI launcher cannot identify the active kernel. Record fingerprints, brightness, calls and mobile data, Wi-Fi, Bluetooth, recording and playback, charging and standby separately. Mark omissions as untested.

## 2. Configure Debian inside Droidspaces

On Android, complete backend authorization and checks in Droidspaces. The reference setup used 7.6.0, one Debian 13 ARM64 system, systemd, NAT and a dedicated image. Verify Android startup, container startup, DNS and package access before enabling autostart. In the app, forward TCP 2222 to container port 22 for trusted sources only. Leave 5901 unmapped. For the GPU, enable `enable_gpu_mode` while keeping general hardware access off. The actual Mesa driver must support KGSL. Distribution packages may lack it.

In a Debian administrator terminal, confirm there is an ordinary account and check the SSH service. Inspect existing Mesa packages and holds, review the package plan and install only missing dependencies. These are common package names for a fresh system.

```bash
dpkg --print-architecture
systemctl is-system-running
apt-mark showhold
apt update
apt install openssh-server xfce4 dbus-x11 tigervnc-standalone-server tigervnc-tools xauth x11-utils x11-xserver-utils fonts-noto-cjk fontconfig mesa-utils python3 iproute2
fc-cache -f
```

In Debian as the ordinary desktop user, create a separate VNC password. Never reuse SSH or system login passwords.

```bash
umask 077
mkdir -p "$HOME/.config/mi9-vnc"
tigervncpasswd "$HOME/.config/mi9-vnc/passwd"
```

Put `deploy/debian` in an administrator-controlled directory inside the container. Review its contents, then run the following as container root. The installer requires Droidspaces NAT, ARM64, systemd and an ordinary account. Existing files with the same names cause it to exit. Compare existing desktop files first. Avoid reinstalling over a working setup.

```bash
cd deploy/debian
bash install.sh LINUX_USER
systemctl cat mi9-desktop.service
systemctl start mi9-desktop.service
sh check.sh
```

Once the desktop works, the container administrator can enable it with `systemctl enable mi9-desktop.service`. Droidspaces separately controls starting the container after Android boots. Disable the desktop with `systemctl disable --now mi9-desktop.service`. For errors, start with `journalctl -u mi9-desktop.service -b`. If window titles still show boxes after a font change, save your work and reopen the full XFCE session.

## 3. SSH from a computer

On the computer, check that the target filename is unused and create a dedicated key.

```bash
ssh-keygen -t ed25519 -f ~/.ssh/mi9_lab_ed25519
```

Append only the single `.pub` line to the ordinary container user’s `~/.ssh/authorized_keys`. That user should own the directory and file, with modes 700 and 600 respectively. Before starting SSH check `sshd -t`, the host key fingerprint, allowed accounts and authentication methods. Match the fingerprint on login. The SSH server must permit local forwarding to `127.0.0.1:5901`. The kit leaves your existing authentication policy intact.

Copy `deploy/ssh-config.example` to the computer’s home directory, replace the host and user placeholders and merge it into `~/.ssh/config`. Keep `ssh mi9-lab` connected. Point your computer’s VNC viewer at `127.0.0.1` port `15901`. In Xshell, use the phone’s LAN address, port 2222, the ordinary username and your private key, then add the same local forward. The release template listens only on the container loopback, so AVNC on the phone needs a local tunnel as well. The development phone’s direct connection to the container address is outside this template.

As the ordinary user, run `mi9-gpu` to inspect the renderer and `mi9-gpu-check` for a short shader and pixel readback test. Require accessible KGSL, a compatible Mesa driver and an Adreno 640 renderer before claiming hardware rendering. Use `mi9-software glxinfo -B` as a software control. The VNC server always displays in software and apps fall back automatically if detection fails. Never make the GPU node world-writable.

---

Next · [Release packages and their source files](TOOLS.md)

[English home](../README.en.md) · [Documentation](INDEX.md)
