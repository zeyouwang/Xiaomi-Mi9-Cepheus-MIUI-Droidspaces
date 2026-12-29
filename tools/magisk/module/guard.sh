#!/system/bin/sh
mi9_guard() {
    [ "$(id -u)" = 0 ] || { echo "需要 Magisk root。"; return 1; }
    [ "$(getprop ro.product.device)" = cepheus ] &&
    [ "$(getprop ro.build.version.incremental)" = V12.5.6.0.RFACNXM ] &&
    [ "$(getprop ro.build.version.sdk)" = 30 ] &&
    [ "$(getprop ro.boot.verifiedbootstate)" = orange ] &&
    [ -z "$(getprop ro.boot.slot_suffix)" ] &&
    [ "$(getprop sys.boot_completed)" = 1 ] ||
        { echo "机型、MIUI、解锁状态或启动状态不符。"; return 1; }
    [ "$(uname -m)" = aarch64 ] && [ "$(uname -r)" = 4.14.180-perf-gb24d113 ] ||
        { echo "仅接受原厂内核 4.14.180-perf-gb24d113，已换核的设备请停止。"; return 1; }
    [ "$(magisk -v)" = "31.1:MAGISK:R" ] ||
        { echo "需要已运行的正式版 Magisk 31.1。"; return 1; }
    [ -f ./runner ] && [ ! -L ./runner ] && [ -x ./runner ] &&
    [ "$(sha256sum ./runner | cut -d ' ' -f 1)" = '@RUNNER@' ] ||
        { echo "工具校验失败。"; return 1; }
}
