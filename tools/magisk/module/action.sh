#!/system/bin/sh
# Invoked only from the installed module's Action button, never on boot.
dir=/data/adb/modules/mi9_cepheus_rc1
cd "$dir" || exit 1
for flag in remove disable update; do
    [ ! -e "$dir/$flag" ] || { echo "模块状态未就绪，已停止。"; exit 1; }
done
. ./guard.sh || exit 1
mi9_guard || exit 1
./runner action
exit $?
