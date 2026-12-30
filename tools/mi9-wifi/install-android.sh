#!/system/bin/sh
# Run under Magisk su from a private staging directory supplied via ADB.
set -eu
[ "$(id -u)" = 0 ]
[ "$(getprop ro.product.device)" = cepheus ]
[ "$(getprop ro.build.version.sdk)" = 30 ]
[ "$#" = 3 ] || { echo "Usage: sh install-android.sh CONTAINER RUNTIME_DIR UID" >&2; exit 2; }
printf '%s\n' "$1" | grep -Eq '^[A-Za-z0-9][A-Za-z0-9_-]{0,31}$'
printf '%s\n' "$2" | grep -Eq '^/run(/[-A-Za-z0-9_]+){1,4}$'
[ "${#2}" -le 64 ]
printf '%s\n' "$3" | grep -Eq '^[1-9][0-9]{0,8}$'
cd "$(dirname "$0")"
test -f wifi.jar && test -f mi9-wifi.sh
d=/data/adb/mi9-wifi
s=/data/adb/service.d/mi9-wifi.sh
if [ -e "$d" ] || [ -e "$s" ]; then
    echo "Existing bridge found. Follow the removal or upgrade instructions first." >&2
    exit 1
fi
umask 077
mkdir "$d"
cp wifi.jar "$d/wifi.jar"
printf '%s\n' "$1" "$2" "$3" > "$d/settings"
cp mi9-wifi.sh "$s"
chmod 700 "$s"
sh "$s"
echo "Installed. Open the tray in Anland KDE to connect."
