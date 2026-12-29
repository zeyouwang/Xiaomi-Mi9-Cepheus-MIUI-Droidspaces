#!/usr/bin/env python3
"""Verify a pristine unpacked source package. Does not read the build directory."""
from pathlib import Path
import hashlib, sys, json, os
root=Path(__file__).resolve().parents[1]
count=0
for line in (root/'MANIFEST.sha256').read_text().splitlines():
    digest,rel=line.split('  ',1)
    p=root/rel
    if not p.resolve().is_relative_to(root) or not p.is_file():
        sys.exit('missing or external path: '+rel)
    if hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
        sys.exit('changed: '+rel)
    count+=1
meta=json.loads((root/'configs/tree.json').read_text())
for rel,target in meta['symlinks'].items():
    p=root/rel
    if not p.is_symlink() or os.readlink(p)!=target or not p.resolve().is_relative_to(root):
        sys.exit('symlink mismatch: '+rel)
exe=set(meta['executable'])
for line in (root/'MANIFEST.sha256').read_text().splitlines():
    _,rel=line.split('  ',1)
    p=root/rel
    if p.is_symlink() or bool(p.stat().st_mode & 0o111)!=(rel in exe):
        sys.exit('mode mismatch: '+rel)
print(count,'regular files verified,',len(meta['symlinks']),'links verified')
