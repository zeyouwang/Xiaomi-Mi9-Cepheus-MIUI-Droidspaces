#!/usr/bin/env bash
# Build only an ARM64 binary. Never launches it on the host.
set -euo pipefail
umask 022
export LC_ALL=C PATH=/usr/sbin:/usr/bin:/sbin:/bin
cd "$(dirname "$0")"
[[ $EUID != 0 && $# == 1 ]] || { echo 'bash compile.sh /absolute/path/to/new-binary  (regular user)' >&2; exit 2; }
out=$(realpath -m -- "$1")
[[ ! -e $out && ! -L $out ]]
echo 'c313f9b2f1b0fead31c3f308b6f0b92aa1523e2427231329abfd02fea831fe2c  deps/libmd-dev-arm64.deb
384ea029e3694baac696d3993d93246f9a4b3741c493697e1ceb7256d8820748  deps/musl-dev-arm64.deb' | sha256sum -c -
python3 -I -B - "$out" <<'PY'
from pathlib import Path
import re,os,subprocess as sp,sys,shutil,tempfile
out=Path(sys.argv[1])
src=Path.cwd()
with tempfile.TemporaryDirectory(prefix="mi9-cross-") as td:
    t=Path(td)
    if not re.fullmatch(r'[/A-Za-z0-9_.-]+',td):
        sys.exit("Set TMPDIR to a Linux directory without whitespace.")
    for n in ('musl','libmd'):
        sp.run(['dpkg-deb','-x',src/f'deps/{n}-dev-arm64.deb',t/n],check=True)
    lib=t/'musl/usr/lib/aarch64-linux-musl'
    specs=(lib/'musl-gcc.specs').read_text()
    (t/'cross.specs').write_text(specs.replace('/usr/',str(t/'musl')+'/usr/'))
    include=t/'headers';include.mkdir()
    for name in ['linux','asm','asm-generic']:
        (include/name).symlink_to('/usr/aarch64-linux-gnu/include/'+name,target_is_directory=True)
    for f in ['boot.c','device.c','boot.h']:
        shutil.copyfile(src/f,t/f)
    env=dict(PATH='/usr/bin:/bin',HOME=td,TMPDIR=td,LC_ALL='C',SOURCE_DATE_EPOCH='1704067200')
    cmd=['aarch64-linux-gnu-gcc','-std=gnu11','-O2','-fstack-protector-strong','-Wall','-Wextra','-Werror',
         '-static','-no-pie','-Wl,--build-id=none,-z,noexecstack','-s','-specs='+str(t/'cross.specs'),
         '-idirafter',str(include),'-Ilibmd/usr/include','-ffile-prefix-map='+td+'=.',
         'boot.c','device.c','libmd/usr/lib/aarch64-linux-gnu/libmd.a','-o','runner']
    sp.run(cmd,cwd=t,env=env,check=True)
    report=sp.check_output(['aarch64-linux-gnu-readelf','-hld',t/'runner'],text=True)
    if 'AArch64' not in report or 'NEEDED' in report or 'INTERP' in report:
        sys.exit('Static ARM64 build required')
    with os.fdopen(os.open(out,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o755),'wb') as f:
        f.write((t/'runner').read_bytes())
PY
sha256sum "$out"
