#!/bin/sh
set -eu
test -r /run/droidspaces/container.config || { echo 'Expected a Droidspaces guest'; exit 2; }
uname -r
dpkg --print-architecture
systemctl is-system-running || :
for unit in ssh mi9-desktop docker; do
    printf '%s ' "$unit"
    systemctl is-active "$unit" || :
done
for c in 4f20 611f 5668 67e5 770b; do
    fc-list ":charset=$c" family | grep -q . || echo "Missing glyph U+$c"
done
if test -w /dev/kgsl-3d0; then echo 'KGSL writable'; else echo 'GPU unavailable to this user'; fi
if ss -H -ltn 'sport = :5901' | awk '{print $4}' | grep -vxE '127\.0\.0\.1:5901|\[::1\]:5901' | grep -q .; then
    echo 'Unexpected non-loopback VNC listener'; exit 1
fi
ss -H -ltn 'sport = :5901' | grep -q '127.0.0.1:5901' || { echo 'No local VNC'; exit 1; }
echo 'VNC bound to loopback'
