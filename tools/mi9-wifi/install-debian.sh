#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [[ $(id -u) = 0 || "${XDG_SESSION_TYPE:-}" != wayland || "${XDG_CURRENT_DESKTOP:-}" != KDE ]]; then
    echo 'Open Konsole in Anland KDE and run this script as your desktop user.' >&2
    exit 2
fi
if [[ ! "${XDG_RUNTIME_DIR:-}" =~ ^/run(/[-A-Za-z0-9_]+){1,4}$ || "${#XDG_RUNTIME_DIR}" -gt 64 ]]; then
    echo 'This bridge needs a stable KDE runtime directory under /run.' >&2
    exit 2
fi
test "$(stat -c '%a:%u' "$XDG_RUNTIME_DIR")" = "700:$(id -u)"
python3 -I -c 'import PyQt6.QtWidgets'
config_dir=${XDG_CONFIG_HOME:-$HOME/.config}
data_dir=${XDG_DATA_HOME:-$HOME/.local/share}
sudo install -d -m 755 /opt/mi9-wifi
sudo install -m 755 tray.py /opt/mi9-wifi/tray.py
install -d "$config_dir/autostart" "$data_dir/applications"
install -m 644 mi9-wifi.desktop "$data_dir/applications/mi9-wifi.desktop"
sed 's/ --open$//' mi9-wifi.desktop > "$config_dir/autostart/mi9-wifi.desktop"
if command -v kbuildsycoca6 >/dev/null; then kbuildsycoca6 --noincremental; fi
printf 'For the Android installer, use runtime directory %s and UID %s.\n' "$XDG_RUNTIME_DIR" "$(id -u)"
echo 'Open 小米 9 Wi-Fi from the KDE application menu.'
