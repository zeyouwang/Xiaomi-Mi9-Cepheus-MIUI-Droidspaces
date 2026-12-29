#!/usr/bin/env python3
"""Prepare local files only. No device I/O. Requires an owner-supplied Magisk boot."""
import argparse, hashlib, json, os, struct, sys, subprocess, tempfile
from pathlib import Path

PAGE=4096
SIZE=128*1024*1024
TOOL=Path(__file__).resolve().parent.parent/'third_party/avb/avbtool.py'
PROPS=['com.android.build.boot.fingerprint:Xiaomi/cepheus/cepheus:11/RKQ1.200826.002/V12.5.6.0.RFACNXM:user/release-keys',
       'com.android.build.boot.os_version:11',
       'com.android.build.boot.security_patch:2021-10-01',
       'com.android.build.boot.security_patch:2021-10-01']
def need(ok,why):
    if not ok:
        raise ValueError(why)
def sha(b):
    return hashlib.sha256(b).hexdigest()
def align(n):
    return (n+PAGE-1)//PAGE*PAGE
def pad(b):
    return b.ljust(align(len(b)),b'\0')
def split(b):
    need(b[:8]==b'ANDROID!' and len(b)>=PAGE and struct.unpack_from('<IQI',b,1632)==(0,0,1648),'boot header v1')
    n,a,r,ra,s,sa,t,p,v,osver=struct.unpack_from('<10I',b,8)
    need((a,ra,s,sa,t,p,v,osver)==(32768,0,0,0,256,PAGE,1,369099098),'unexpected boot layout or OS version')
    start=PAGE+align(n)
    end=start+align(r)
    need(n>20 and r>0 and end<=len(b)<=SIZE,'kernel or ramdisk size')
    need(not any(b[PAGE+n:start]) and not any(b[start+r:end]),'padding')
    cmd=b[64:576].split(b'\0')[0]+b[608:1632].split(b'\0')[0]
    need(len(cmd)==333 and b'initramfs' not in cmd and b'dm=' not in cmd and
         {b'androidboot.memcg=1',b'loop.max_part=7',b'androidboot.usbcontroller=a600000.dwc3',
          b'buildvariant=user'}<=set(cmd.split()),'command line mismatch')
    return b[PAGE:PAGE+n],b[start:start+r],cmd

def make(template, payload):
    old,ram,cmd=split(template)
    need(old.startswith(b'UNCOMPRESSED_IMG') and old.count(b'want_initramfs\0')==1 and
         b'skip_initramfs\0' not in old,'expected the Magisk initramfs convention')
    need(payload.startswith(b'UNCOMPRESSED_IMG') and payload[76:80]==b'ARMd','kernel format')
    n=struct.unpack_from('<I',payload,16)[0]
    arm=payload[20:20+n]
    need(len(arm)==n and arm.count(b'skip_initramfs\0')==1 and b'want_initramfs\0' not in arm,'kernel convention')
    kernel=payload[:20]+arm.replace(b'skip_initramfs\0',b'want_initramfs\0')+payload[20+n:]
    # Android v1 uses SHA-1 for the legacy boot header ID.
    h=hashlib.sha1()
    for section in (kernel,ram,b'',b''):
        h.update(section+struct.pack('<I',len(section)))
    head=struct.pack('<8s10I16s512s32s1024sIQI',b'ANDROID!',len(kernel),32768,len(ram),0,0,0,256,
                     PAGE,1,369099098,b'',cmd,h.digest(),b'',0,0,1648)
    result=pad(head)+pad(kernel)+pad(ram)
    need(split(result)==(kernel,ram,cmd),'round trip')
    return result

def footer(body,folder):
    need(sha(TOOL.read_bytes())=='1f1fddd2764eba76dc659415406062251edcf2eb6b4e83b0f01d0224cd631281','AVB tool mismatch')
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        file=Path(tmp)/'boot.img'
        file.write_bytes(body)
        args=['--partition_name','boot','--partition_size',str(SIZE),'--hash_algorithm','sha256']
        for p in PROPS:
            args+=['--prop',p]
        for action,opts in [('add_hash_footer',args),('verify_image',[])]:
            subprocess.run([sys.executable,'-I',TOOL,action,'--image',file,*opts],check=True)
        full=file.read_bytes()
        need(len(full)==SIZE and full.startswith(body) and full[-64:-60]==b'AVBf','AVB footer')
        return full

def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dist',type=Path)
    parser.add_argument('magisk_boot',type=Path)
    parser.add_argument('private_output',type=Path)
    parser.add_argument('--with-footer',action='store_true',help='Also create an unsigned partition-sized file')
    args=parser.parse_args()
    root=Path(__file__).resolve().parent.parent
    folder=args.private_output.resolve()
    need(not folder.is_relative_to(root),'use a new private directory outside this package')
    need(args.magisk_boot.is_file() and args.magisk_boot.stat().st_size<=SIZE,'regular file required')
    payload=(args.dist/'Image-dtb').read_bytes()
    report=json.loads((args.dist/'build.json').read_text())
    need(report['image_sha256']==sha(payload) and report['dtbs']==4 and report['modules']==34,'build record')
    body=make(args.magisk_boot.read_bytes(),payload)
    folder.mkdir(mode=0o700)
    def save(name,data):
        with (folder/name).open('xb') as out:
            out.write(data)
        print(sha(data),name)
    save('trial.img',body)
    if args.with_footer:
        save('boot-unsigned.img',footer(body,folder))
    print('PRIVATE. No device commands executed. Verify firmware and recovery independently.')
if __name__=='__main__':
    main()
