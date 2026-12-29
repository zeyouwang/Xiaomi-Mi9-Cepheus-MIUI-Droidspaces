#!/usr/bin/env bash
# Build a checked-out RC1 tree offline. Never invokes a phone or package manager.
set -euo pipefail
umask 022
export LC_ALL=C.UTF-8 PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
unset CDPATH PYTHONPATH PYTHONHOME
root=$(cd -- "$(dirname -- "$0")" && pwd -P)
mode=${1:-all}
fail() { printf 'ERROR: %s\n' "$*" >&2; exit 2; }
case "$mode" in
    check|all|edited) ;;
    -h|--help) echo 'bash build.sh [check|all|edited]   optional: JOBS, OUT'; exit 0 ;;
    *) fail 'Usage: bash build.sh [check|all|edited]' ;;
esac
[[ $# -le 1 && $(uname -s) == Linux && $EUID != 0 ]] || fail 'Run under Linux or WSL 2 as a regular user.'
[[ -d "$root/source/kernel" && -d "$root/source/wlan" && -d "$root/source/scripts" ]] || fail 'Use a full Linux checkout of this repository.'
cd "$root/source"
export JOBS=${JOBS:-6}
[[ $JOBS =~ ^[1-9][0-9]?$ ]] || fail 'Set JOBS to an integer in the range 1..99.'
dest=${OUT:-$HOME/mi9-rc1-out}
[[ "$dest" == /* && "$dest" != / ]] || fail 'Choose a new absolute Linux path for OUT.'
export OUT=$(realpath -m -- "$dest")
[[ "$OUT" =~ ^/[A-Za-z0-9_./-]+$ && "$OUT" != / ]] || fail 'Use an ASCII Linux path without whitespace.'
[[ "$OUT/" != "$root/"* && "$root/" != "$OUT/"* ]] || fail 'OUT must be separate from the checkout.'
for p in "$OUT" "$root"; do
    case "$p" in /mnt/[a-z]|/mnt/[a-z]/*) fail 'Keep checkout and build output on the Linux filesystem.' ;; esac
done
missing=()
for t in make clang ld.lld gcc g++ bc flex bison perl python3 python openssl lz4 xz file fdtput fdtget dtc cpio \
         aarch64-linux-gnu-strip aarch64-linux-gnu-gcc arm-linux-gnueabi-gcc mke2fs debugfs e2fsck modinfo modprobe; do
    command -v "$t" >/dev/null || missing+=("$t")
done
(( ${#missing[@]} == 0 )) || fail "See source/docs/BUILD.md. Missing: ${missing[*]}"
python3 -I -B -c 'import sys;sys.exit(sys.version_info<(3,10))' || fail 'Python 3.10+ required'
for h in openssl/ssl.h libelf.h zlib.h; do [[ -f /usr/include/$h ]] || fail "Missing /usr/include/$h."; done
clang --version | sed -n '1p'
ld.lld --version
if [[ $mode == edited ]]; then
    echo 'Local edit mode. Original file hashes are not checked.'
else
    echo '4cb962237bd1d007e48d789d3ac09a6effb8a0830d8051532f70330e2190151a  MANIFEST.sha256' | sha256sum -c -
    echo 'e871eaef3c72024d0cf281dbb3acb6f504c9bdf8a44ac9876332f01294a72fb6  scripts/verify.py' | sha256sum -c -
    python3 -I -B scripts/verify.py
fi
if [[ $mode == check ]]; then echo 'RC1 source and tool checks passed.'; exit 0; fi
[[ ! -e "$OUT" && ! -L "$OUT" ]] || fail 'Choose an unused path for OUT.'
bash scripts/build.sh all
python3 -I -B tests/boot.py "$OUT/dist"
(cd "$OUT/dist"; sha256sum Image-dtb build.json > SHA256SUMS; sha256sum -c SHA256SUMS)
printf 'Output: %s/dist\nImage-dtb is a kernel payload. It is not an Android boot image.\n' "$OUT"
