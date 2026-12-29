#!/usr/bin/env python3
"""Build an arm64 module store in ordinary files, without loop mounts or root."""
from pathlib import Path
import gzip, hashlib, json, os, re, shutil, struct, subprocess as sp, sys, tempfile, zlib

ROOT = Path(__file__).resolve().parent.parent
WORK = Path(sys.argv[2]).resolve()
SRC = WORK/'src'
OBJ = WORK/'obj'
BLOCK = SRC/'drivers/block'
MD = SRC/'drivers/md'
DESC = json.loads((ROOT/'configs/modules.json').read_text())
def need(ok, why):
    if not ok:
        raise RuntimeError(why)
def sha(data):
    return hashlib.sha256(data).hexdigest()
def embed(blob, crc, root, salt, digest):
    header = (f'#define CEPHEUS_PLAIN_BYTES 33820672U\n#define CEPHEUS_DEFLATE_BYTES {len(blob)}U\n'
              f'#define CEPHEUS_VIEW_CRC 0x{crc:08x}U\n#define CEPHEUS_MOD_ROOT "{root}"\n'
              f'#define CEPHEUS_MOD_SALT "{salt}"\n#define CEPHEUS_VOLUME "{digest}"\n')
    for d in (BLOCK,MD):
        (d/'cepheus_input.h').write_text(header)
    data = BLOCK/'cepheus_payload.deflate'
    data.write_bytes(blob)
    (BLOCK/'cepheus_payload.S').write_text('.section .init.rodata,"a",%progbits\n.balign 8\n.global cepheus_start\n.global cepheus_end\ncepheus_start:\n.incbin "' + str(data) + '"\ncepheus_end:\n')
if sys.argv[1]=='seed':
    need(WORK.is_dir() and SRC.is_dir() and not (BLOCK/'cepheus_input.h').exists(), 'fresh build copy required')
    embed(b'\0',0,'0'*64,'0'*64,'0'*64)
    sys.exit(0)

def run(*args):
    return sp.run(args, check=True, stdout=sp.PIPE, stderr=sp.PIPE).stdout
def write_lists(d):
    def save(name, lines):
        (d/name).write_text('\n'.join(lines)+'\n')
    prefix='/vendor/lib/modules/'
    save('modules.load', DESC)
    save('modules.dep', [(prefix+k+': '+' '.join(prefix+x for x in v['load_after'])).rstrip()
                        for k,v in DESC.items()])
    aliases=(ROOT/'configs/aliases.txt').read_text().splitlines()
    save('modules.alias', ['# Aliases extracted from modules themselves.']+['alias '+x for x in aliases])
    save('modules.softdep', ['# Soft dependencies extracted from modules themselves.'])
def collect(d):
    release=(OBJ/'include/config/kernel.release').read_text().strip()
    need(release.endswith('-perf-mi9ds'), release)
    sym={x[1]:int(x[0],16) for x in map(str.split,(OBJ/'Module.symvers').read_text().splitlines())}
    count=0
    for name, desc in DESC.items():
        src=(WORK/'wlan' if desc['name']=='wlan' else OBJ)/desc['object']
        dst=d/name
        run('aarch64-linux-gnu-strip','--strip-debug','-o',dst,src)
        def info(k):
            return run('modinfo','-F',k,dst).decode().strip()
        need(info('name')==desc['name'] and info('vermagic').split()[0]==release, name+' identity')
        need(set(filter(None,info('depends').split(',')))==set(desc['depends']), name+' depends '+info('depends'))
        rows=run('modprobe','--dump-modversions',dst).decode().splitlines()
        need(len(rows)==desc['imports'], f'{name} import count {len(rows)}')
        for line in rows:
            crc,symbol=line.split()
            need(sym.get(symbol)==int(crc,16), name+' CRC '+symbol)
        count+=len(rows)
    need(b'5.2.022.3Y' in (d/'qca_cld3_wlan.ko').read_bytes(), 'WLAN revision')
    write_lists(d)
    print(f'{release}: {len(DESC)} modules / {count} versioned imports OK')
    return dict(release=release, modules=len(DESC), imports=count, exports=len(sym),
                files={p.name:sha(p.read_bytes()) for p in sorted(d.iterdir())})

SIZE=32*1024*1024
LABEL=b'u:object_r:vendor_file:s0\0'
def filesystem(d, image):
    with image.open('xb') as f:
        f.truncate(SIZE)
    run('mke2fs','-q','-F','-t','ext4','-b','4096','-m','0','-O','^has_journal','-L','MI9_MODULES',image)
    label=image.parent/'label'
    label.write_bytes(LABEL)
    ops=['rmdir /lost+found']
    for p in [d]+sorted(d.iterdir()):
        path='/' if p==d else '/'+p.name
        if p!=d:
            ops.append(f'write {p} {path}')
        for key,val in [('mode','040755' if p==d else '0100644'),('uid',0),('gid',2000 if p==d else 0)]:
            ops.append(f'set_inode_field {path} {key} {val}')
        ops.append(f'ea_set -f {label} {path} security.selinux')
    plan=image.parent/'plan'
    plan.write_text('\n'.join(ops)+'\n')
    run('debugfs','-w','-f',plan,image)
    run('e2fsck','-fn',image)
    return image.read_bytes()
def audit_fs(d,image):
    for p in [d]+sorted(d.iterdir()):
        path='/' if p==d else '/'+p.name
        if p!=d:
            need(run('debugfs','-R','cat '+path,image)==p.read_bytes(), path+' data')
        tmp=image.parent/'attr'
        run('debugfs','-R',f'ea_get -f {tmp} {path} security.selinux',image)
        need(tmp.read_bytes()==LABEL, path+' label')
        tmp.unlink()
        st=run('debugfs','-R','stat '+path,image).decode()
        need(re.search(r'User:\s+0\s+Group:\s+'+('2000' if p==d else '0')+r'\b',st)
             and ('0755' if p==d else '0644') in st.splitlines()[0],path+' permissions')
def verity(data):
    # dm-verity v1, SHA-256, 4 KiB data and hash blocks. Store the top level first.
    need(len(data)==SIZE, 'filesystem size')
    salt=hashlib.sha256(b'mi9ds-v1'+data).digest()
    layer=data
    levels=[]
    while len(layer)>4096:
        layer=b''.join(hashlib.sha256(salt+layer[i:i+4096]).digest() for i in range(0,len(layer),4096))
        layer+=bytes(-len(layer)%4096)
        levels.insert(0,layer)
    raw=data+b''.join(levels)
    need(len(raw)==33820672,'hash tree size')
    return raw, sha(salt+layer),salt.hex()
def fields(raw,root,salt):
    return dict(crc32=zlib.crc32(raw),root=root,salt=salt,volume=sha(raw))

def assemble(tmp,digest):
    base=OBJ/'arch/arm64/boot'
    image=(base/'Image').read_bytes()
    blob=(base/'Image-dtb').read_bytes()
    header=b'UNCOMPRESSED_IMG'+struct.pack('<I',len(image))
    need(blob.startswith(header+image) and image[56:60]==b'ARMd','Xiaomi ARM64 wrapper')
    need(image.count(b'skip_initramfs')==1 and b'want_initramfs' not in image,'initramfs convention')
    cfg=image.split(b'IKCFG_ST\x1f\x8b',1)[1].split(b'IKCFG_ED',1)[0]
    need(gzip.decompress(b'\x1f\x8b'+cfg)==(ROOT/'configs/cepheus.config').read_bytes(),'IKCONFIG')
    node='/firmware/android/fstab/cepheusmods'
    attrs=dict(compatible='android,cepheusmods', status='disabled',dev='/dev/block/dm-16',
               type='ext4',mnt_point='/vendor/lib/modules',mnt_flags='ro,nosuid,nodev,noexec',
               fsmgr_flags='wait',**{'xiaomi,modules-sha256':digest})
    ids=set()
    dtbs=[]
    off=len(header)+len(image)
    while off<len(blob):
        magic,n=struct.unpack_from('>II',blob,off)
        need(magic==0xd00dfeed and 40<=n<=len(blob)-off and len(dtbs)<4,'DTB length')
        board=tmp/'board.dtb'
        board.write_bytes(blob[off:off+n])
        off+=n
        def prop(path,k,fmt='s'):
            return run('fdtget','-t',fmt,board,path,k).decode().strip()
        def check_board():
            need(prop('/firmware/android/fstab/vendor','fsmgr_flags')=='wait,avb','vendor mount')
            return tuple(map(int,prop('/','qcom,msm-id','i').split()))
        ident=check_board()
        ids.add(ident)
        run('fdtput','-c',board,node)
        for k,v in attrs.items():
            run('fdtput','-t','s',board,node,k,v)
        need(check_board()==ident and all(prop(node,k)==v for k,v in attrs.items()),'DT metadata')
        dtbs.append(board.read_bytes())
    need(ids=={(x,y) for x in (339,361) for y in (65536,131072)},'board IDs '+str(ids))
    return header+image+b''.join(dtbs)

def build(mode,tmp):
    d=tmp/'modules'
    d.mkdir()
    manifest=collect(d)
    image=tmp/'volume.ext4'
    record=WORK/'pack.json'
    payload=BLOCK/'cepheus_payload.deflate'
    if mode=='pack':
        raw,root,salt=verity(filesystem(d,image))
        audit_fs(d,image)
        compressor=zlib.compressobj(9,zlib.DEFLATED,-15)
        blob=compressor.compress(raw)+compressor.flush()
        embed(blob,zlib.crc32(raw),root,salt,sha(raw))
        manifest.update(fields(raw,root,salt))
        record.write_text(json.dumps(manifest,indent=2)+'\n')
        print('Packed and read back',len(manifest['files']),'files')
    elif mode=='verify':
        blob=payload.read_bytes()
        raw=zlib.decompress(blob,-15)
        checked,root,salt=verity(raw[:SIZE])
        need(raw==checked,'verity tree mismatch')
        image.write_bytes(raw[:SIZE])
        audit_fs(d,image)
        manifest.update(fields(raw,root,salt))
        need(manifest==json.loads(record.read_text()),'module set changed after relink')
        data=assemble(tmp,sha(raw))
        need(data.count(blob)==1 and sha(raw).encode() in data and root.encode() in data,'embedded data')
        manifest['image_sha256']=sha(data)
        manifest['dtbs']=4
        dist=WORK/'dist'
        dist.mkdir()
        (dist/'Image-dtb').write_bytes(data)
        (dist/'build.json').write_text(json.dumps(manifest,indent=2)+'\n')
        print('Read-back, embedded volume, config and four DTBs OK')
    else:
        raise ValueError(mode)
with tempfile.TemporaryDirectory(dir=WORK) as td:
    build(sys.argv[1],Path(td))
