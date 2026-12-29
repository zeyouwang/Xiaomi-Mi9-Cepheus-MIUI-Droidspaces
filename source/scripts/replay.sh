#!/bin/bash
# Offline reconstruction. Input: four pinned source archives in a single directory.
set -euo pipefail
export LC_ALL=C
umask 022
root=$(cd "$(dirname "$0")/.." && pwd -P)
[[ $# == 2 && $EUID != 0 ]] || { echo "Usage: bash scripts/replay.sh ARCHIVES NEW_PATH"; exit 2; }
input=$(realpath "$1")
dest=$(realpath -m "$2")
[[ ! -e "$dest" && -d "$input" ]]
(cd "$input"; sha256sum --check --strict "$root/configs/upstream.sha256")
mapfile -t names < <(awk '{print $2}' "$root/configs/upstream.sha256")
mkdir "$dest"
mkdir "$dest/kernel" "$dest/wlan"
extract() {
    tar --no-same-owner -xzf "$input/$1" -C "$dest/$2" "--strip-components=$3"
}
extract "${names[0]}" kernel 1
extract "${names[1]}" kernel/scripts/dtc-aosp/dtc 0
extract "${names[2]}" kernel/scripts/ufdt/libufdt 0
# The original driver importer selects exactly these three source directories.
tar --no-same-owner -xzf "$input/${names[3]}" -C "$dest/wlan" --strip-components=1 \
    --wildcards '*/fw-api/*' '*/qca-wifi-host-cmn/*' '*/qcacld-3.0/*'
find "$dest/wlan" -type f -exec chmod 0644 {} +
cd "$dest/kernel"
while IFS= read -r name; do
    echo "Applying $name"
    git apply --check --whitespace=nowarn "$root/patches/$name"
    git apply --whitespace=nowarn "$root/patches/$name"
done < "$root/patches/series"
python3 -I "$root/scripts/compare.py" "$root" "$dest"
