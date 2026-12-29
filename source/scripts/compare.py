#!/usr/bin/env python3
"""Compare regular files, executable bits and literal symlink targets."""
from pathlib import Path
import sys, os, hashlib, stat

def tree(root):
    items={}
    for p in root.rglob('*'):
        st=p.lstat()
        key=p.relative_to(root)
        if stat.S_ISLNK(st.st_mode):
            items[key]=('link',os.readlink(p))
        elif stat.S_ISREG(st.st_mode):
            items[key]=(bool(st.st_mode & 0o111),hashlib.sha256(p.read_bytes()).digest())
        elif not stat.S_ISDIR(st.st_mode):
            raise ValueError(key)
    return items

for name in ('kernel','wlan'):
    a,b=[tree(Path(t)/name) for t in sys.argv[1:]]
    diff=[str(k) for k in a.keys()|b.keys() if a.get(k)!=b.get(k)]
    if diff or not a:
        raise SystemExit(f'{name}: {len(diff)} differences. First 12: {sorted(diff)[:12]}')
    print(name,len(a),'entries match')
