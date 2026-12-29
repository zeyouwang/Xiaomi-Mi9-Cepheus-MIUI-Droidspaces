#!/usr/bin/env bash
# Offline build of the bundled cepheus RC1 sources. Never installs system packages.
set -euo pipefail
umask 022
export LC_ALL=C.UTF-8 PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
unset PYTHONPATH PYTHONHOME CDPATH
pkg=$(cd -- "$(dirname -- "$0")" && pwd -P)
archive="$pkg/cepheus-miui-droidspaces-src-rc1.tar.gz"
pin=8ec83cef7fde48349429cec63497af44153bcede375186e51c44482ac67e81a2
mode=${1:-all}
fail() { printf 'ERROR: %s\n' "$*" >&2; exit 2; }
case "$mode" in
    check|extract|all|edited) ;;
    -h|--help) echo 'bash build.sh [check|extract|all|edited]  (optional: MI9_DIR, OUT, JOBS)'; exit 0 ;;
    *) fail 'Usage: bash build.sh [check|extract|all|edited]' ;;
esac
[[ $# -le 1 && $(uname -s) == Linux && $EUID != 0 ]] || fail 'Run in Linux or WSL 2 as a regular user.'
[[ -f "$archive" && ! -L "$archive" ]] || fail 'Extract the entire developer ZIP first.'
echo '[1/5] Verifying the original RC1 source archive'
[[ $(sha256sum < "$archive" | cut -d' ' -f1) == "$pin" ]] || fail 'Source archive SHA-256 mismatch'
base=$(realpath -m -- "${MI9_DIR:-$HOME/mi9-cepheus-rc1}")
src="$base/cepheus-miui-droidspaces-rc1"
export OUT=$(realpath -m -- "${OUT:-$base/out}")
export JOBS=${JOBS:-6}
for p in "$base" "$OUT"; do
    [[ $p =~ ^/[A-Za-z0-9_./-]+$ && $p != / ]] || fail 'Use ASCII Linux paths without spaces.'
    case "$p" in /mnt/[a-z]|/mnt/[a-z]/*) fail 'Use the Linux filesystem for MI9_DIR and OUT, not a mounted Windows drive.' ;; esac
done
[[ "$OUT/" != "$src/"* && "$base/" != "$OUT/"* ]] || fail 'OUT must be separate from the source.'
[[ $JOBS =~ ^[1-9][0-9]?$ ]] || fail 'Set JOBS to a positive integer up to 99.'
echo '[2/5] Checking host dependencies'
tools=(tar gzip python3)
if [[ $mode != extract ]]; then
    tools+=(make clang ld.lld gcc g++ bc flex bison perl cpio openssl lz4 xz file fdtput fdtget dtc
           aarch64-linux-gnu-strip aarch64-linux-gnu-gcc arm-linux-gnueabi-gcc mke2fs debugfs e2fsck modinfo modprobe)
fi
missing=()
for t in "${tools[@]}"; do command -v "$t" >/dev/null || missing+=("$t"); done
(( ${#missing[@]} == 0 )) || fail "Missing: ${missing[*]}. See README.md."
python3 -I -B -c 'import sys; sys.exit(sys.version_info < (3,10))' || fail 'Python 3.10+ required'
if [[ $mode != extract ]]; then
    for h in openssl/ssl.h libelf.h zlib.h; do [[ -f /usr/include/$h ]] || fail "Missing /usr/include/$h. See README.md."; done
    clang --version | sed -n '1p'
    ld.lld --version
fi
printf 'Source directory: %s\nOutput directory: %s\n' "$src" "$OUT"
if [[ $mode == check ]]; then echo 'Archive and dependencies OK'; exit 0; fi
if [[ $mode != extract && ( -e "$OUT" || -L "$OUT" ) ]]; then fail 'Existing output. Choose a fresh OUT path.'; fi
echo '[3/5] Preparing sources'
if [[ $mode == edited ]]; then
    [[ -f "$src/scripts/build.sh" ]] || fail 'Run bash build.sh extract first.'
    echo 'Building local edits. Upstream file checks are intentionally skipped.'
else
    if [[ ! -e "$src" && ! -L "$src" ]]; then
        mkdir -p -- "$base"
        (( $(df -Pk "$base" | awk 'NR==2{print $4}') >= 1572864 )) || fail 'Insufficient space for sources.'
        mkdir -- "$src"
        tar --no-same-owner -xzf "$archive" --strip-components=1 -C "$src"
    fi
    [[ -d "$src" && ! -L "$src" ]] || fail 'Unexpected source path'
    cd "$src"
    echo '4cb962237bd1d007e48d789d3ac09a6effb8a0830d8051532f70330e2190151a  MANIFEST.sha256' | sha256sum -c -
    echo 'e871eaef3c72024d0cf281dbb3acb6f504c9bdf8a44ac9876332f01294a72fb6  scripts/verify.py' | sha256sum -c -
    python3 -I -B scripts/verify.py
fi
if [[ $mode == extract ]]; then echo 'Ready for editing'; exit 0; fi
cd "$src"
echo '[4/5] Building kernel, WLAN and early module volume in a disposable copy'
bash scripts/build.sh all
echo '[5/5] Testing boot packaging with a synthetic ramdisk'
python3 -I -B tests/boot.py "$OUT/dist"
(cd "$OUT/dist"; sha256sum Image-dtb build.json > SHA256SUMS; sha256sum -c SHA256SUMS)
printf 'PASS. Kernel payload and report: %s/dist\nNo device commands were executed.\n' "$OUT"
