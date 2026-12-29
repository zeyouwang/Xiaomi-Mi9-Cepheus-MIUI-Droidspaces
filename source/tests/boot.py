#!/usr/bin/env python3
"""Verify Android image construction with a synthetic ramdisk and no device access."""
import runpy, struct, tempfile, sys, json, subprocess
from pathlib import Path

root=Path(__file__).resolve().parents[1]
tool=root/'deploy/prepare-boot.py'
api=runpy.run_path(str(tool))
pad=api['pad']
ram=b'fixture'*3000
cmd=b'androidboot.memcg=1 loop.max_part=7 androidboot.usbcontroller=a600000.dwc3 buildvariant=user'.ljust(333,b' ')
def wrapper(token):
    arm=b'\0'*56+b'ARMd'+token+b'\0'
    return b'UNCOMPRESSED_IMG'+struct.pack('<I',len(arm))+arm
old=wrapper(b'want_initramfs')
head=struct.pack('<8s10I16s512s32s1024sIQI',b'ANDROID!',len(old),32768,len(ram),0,0,0,256,
                 4096,1,369099098,b'',cmd,b'',b'',0,0,1648)
template=pad(head)+pad(old)+pad(ram)
with tempfile.TemporaryDirectory() as t:
    p=Path(t)
    dist=p/'dist'
    if len(sys.argv)>1:
        dist=Path(sys.argv[1]).resolve()
    else:
        dist.mkdir()
        image=wrapper(b'skip_initramfs')
        (dist/'Image-dtb').write_bytes(image)
        (dist/'build.json').write_text(json.dumps(dict(image_sha256=api['sha'](image),dtbs=4,modules=34)))
    (p/'template').write_bytes(template)
    subprocess.run([sys.executable,'-I',tool,dist,p/'template',p/'private','--with-footer'],check=True)
    trial=(p/'private/trial.img').read_bytes()
    kernel,rd,args=api['split'](trial)
    if rd!=ram or args!=cmd or kernel!=(dist/'Image-dtb').read_bytes().replace(b'skip_initramfs\0',b'want_initramfs\0'):
        raise ValueError('round trip')
    for invalid in [template[:180],template.replace(b'want_initramfs',b'skip_initramfs'),template.replace(b'ANDROID!',b'INVALID!')]:
        try:
            api['make'](invalid,wrapper(b'skip_initramfs'))
        except ValueError:
            continue
        raise ValueError('invalid input accepted')
    print('Boot packaging self-test OK')
