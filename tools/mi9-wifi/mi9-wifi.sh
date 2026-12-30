#!/system/bin/sh
# Magisk late_start. Only the dedicated local client; no TCP or command shell.
d=/data/adb/mi9-wifi
[ -f "$d/wifi.jar" ] && [ -f "$d/settings" ] && [ ! -e "$d/disable" ] || exit 0
umask 077
{
    IFS= read -r container && IFS= read -r runtime && IFS= read -r uid
} < "$d/settings" || exit 1
if [ -f "$d/pid" ]; then
    pid=$(cat "$d/pid")
    case "$pid" in ''|*[!0-9]*) exit 1;; esac
    if [ -r "/proc/$pid/cmdline" ] && grep -a -q 'mi9.wifibridge' "/proc/$pid/cmdline"; then exit 0; fi
fi
(
    while [ "$(getprop sys.boot_completed)" != 1 ];do sleep 10;done
    export CLASSPATH=/data/adb/mi9-wifi/wifi.jar
    exec /system/bin/app_process /system/bin --nice-name=mi9.wifibridge WifiBridge "$container" "$runtime" "$uid"
) </dev/null >/dev/null 2>&1 &
echo "$!" > "$d/pid"
