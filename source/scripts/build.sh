#!/bin/bash
# Build in a disposable copy. No device access and no boot or vendor inputs.
set -euo pipefail
umask 022
export LC_ALL=C.UTF-8 PYTHONDONTWRITEBYTECODE=1
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
root=$(cd "$(dirname "$0")/.." && pwd -P)
cd "$root"
[[ $EUID -ne 0 ]] || { echo 'Use an unprivileged account.'; exit 2; }
[[ -f kernel/Kconfig && -d wlan/qcacld-3.0 && -f configs/cepheus.config ]]
work=$(realpath -m "${OUT:-$root/out}")
jobs=${JOBS:-6}
[[ "$work" =~ ^/[A-Za-z0-9_./-]+$ && "$jobs" =~ ^[1-9][0-9]?$ ]] || { echo "Use an ASCII output path without spaces and numeric JOBS." >&2; exit 2; }
[[ "$work/" != "$root/kernel/"* && "$work/" != "$root/wlan/"* && "$work" != / ]]
for x in python3 clang ld.lld make gcc g++ aarch64-linux-gnu-strip arm-linux-gnueabi-gcc bc flex bison mke2fs debugfs e2fsck modinfo modprobe fdtput fdtget; do command -v "$x" >/dev/null || { echo "Missing $x"; exit 2; }; done
export ARCH=arm64 SUBARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- CLANG_TRIPLE=aarch64-linux-gnu-
export CROSS_COMPILE_ARM32=arm-linux-gnueabi- CROSS_COMPILE_COMPAT=arm-linux-gnueabi-
export KBUILD_BUILD_USER=opensource KBUILD_BUILD_HOST=cepheus KBUILD_BUILD_VERSION=1
export KBUILD_BUILD_TIMESTAMP='Sun Dec 27 15:35:56 UTC 2026'
src="$work/src"
out="$work/obj"
driver="$work/wlan/qcacld-3.0"
case "${1:-all}" in
  all|kernel)
    [[ ! -e "$work" ]] || { echo 'Choose a fresh OUT directory.'; exit 2; }
    mkdir -p "$work"
    chmod 700 "$work"
    (( $(df -Pk "$work" | awk 'NR==2{print $4}') >= 8388608 )) || { echo 'Need at least 8 GiB free in OUT'; exit 2; }
    mkdir "$out"
    cp -a kernel "$src"
    cp -a wlan "$work/wlan"
    cp configs/cepheus.config "$out/.config"
    python3 -I scripts/volume.py seed "$work"
    ;;
  finish) [[ -f "$out/Module.symvers" && -f "$src/drivers/block/cepheus_input.h" ]] ;;
  *) echo 'usage: bash scripts/build.sh [all|kernel|finish]'; exit 2 ;;
esac
export TMPDIR="$work"
map="-ffile-prefix-map=$work=/build -Wa,--debug-prefix-map,$work=/build"
export KCFLAGS="$map" KAFLAGS="-fdebug-prefix-map=$work=/build -fmacro-prefix-map=$work=/build"
kmake=(make -C "$src" "O=$out" ARCH=arm64 CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 --output-sync=target -j"$jobs")
kernel() {
    "${kmake[@]}" KBUILD_SYMTYPES=1 Image-dtb dtbo.img modules
    cmp configs/cepheus.config "$out/.config"
}
if [[ "${1:-all}" != finish ]]; then
    "${kmake[@]}" KBUILD_SYMTYPES=1 olddefconfig
    cmp configs/cepheus.config "$out/.config"
    kernel
    echo 'KERNEL PASS. Intermediate output only.'
    if [[ "${1:-all}" == kernel ]]; then exit 0; fi
fi
# Separate WLAN release, using this exact kernel build and its exported versions.
sym=$(sha256sum "$out/Module.symvers")
KCFLAGS="$map -Wno-error=unused-but-set-variable" "${kmake[@]}" "M=$driver" "WLAN_ROOT=$driver" MODNAME=wlan \
  TARGET_BUILD_VARIANT=user CONFIG_QCA_CLD_WLAN=m CONFIG_QCA_CLD_WLAN_PROFILE=default \
  CONFIG_QCA_WIFI_ISOC=0 CONFIG_QCA_WIFI_2_0=1 CLD_IDS= CMN_IDS= TIMESTAMP=2026-12-27T15:35:56Z \
  CONFIG_WLAN_DEBUG_CRASH_INJECT=n CONFIG_FEATURE_PKTLOG=n modules
[[ "$sym" == "$(sha256sum "$out/Module.symvers")" ]]
python3 -I scripts/volume.py pack "$work"
kernel
python3 -I scripts/volume.py verify "$work"
echo "Finished kernel components in $work/dist. NOT an Android boot image."
