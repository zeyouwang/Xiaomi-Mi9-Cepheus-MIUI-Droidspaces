#!/bin/bash
# In a fresh Droidspaces Debian guest only. Never modifies SSH or starts services.
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
cd "$(dirname "$0")"
[[ $EUID == 0 && $# == 1 && "$1" =~ ^[a-z_][a-z0-9_-]{0,30}$ ]] || { echo 'Run as guest root: bash install.sh USER'; exit 2; }
[[ -f /etc/debian_version && -f /run/droidspaces/container.config && -d /run/systemd/system ]]
grep -qx 'net_mode=nat' /run/droidspaces/container.config
[[ $(dpkg --print-architecture) == arm64 && $(id -u "$1") -ge 1000 ]]
for cmd in xauth mcookie Xtigervnc tigervncpasswd xdpyinfo xset xfce4-session dbus-run-session glxinfo python3; do
    command -v "$cmd" >/dev/null || { echo "Missing $cmd"; exit 2; }
done
u=$1
home=$(getent passwd "$u" | cut -d: -f6)
[[ "$home" == /home/* && -d "$home" ]]
runuser -u "$u" -- test -s "$home/.config/mi9-vnc/passwd" || { echo 'Create your VNC password as the desktop user first.'; exit 2; }
unit=/etc/systemd/system/mi9-desktop.service
for f in "$unit" /usr/local/bin/mi9-{gpu,gpu-check,software,session} /usr/local/lib/mi9-{gpu-env,gl-check.py}; do
    [[ ! -e "$f" && ! -L "$f" ]] || { echo "Already exists: $f"; exit 2; }
done
install -d /usr/local/bin /usr/local/lib
install -m 0755 mi9-gpu mi9-gpu-check mi9-session /usr/local/bin/
install -m 0644 mi9-gpu-env mi9-gl-check.py /usr/local/lib/
ln -s mi9-gpu /usr/local/bin/mi9-software
sed "s/@USER@/$u/g" mi9-desktop.service.in > "$unit"
chmod 0644 "$unit"
systemctl daemon-reload
echo 'Installed. Review the unit before starting it.'
