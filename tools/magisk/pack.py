#!/usr/bin/env python3
"""Build the offline Magisk application ZIP from the pinned RC1 kernel package."""
import hashlib, os, sys, subprocess, tempfile, zipfile
from pathlib import Path
root=Path(__file__).resolve().parent
def need(ok,why):
    if not ok:
        raise SystemExit(why)
def sha(buf):
    return hashlib.sha256(buf).hexdigest()
def emit_prebuilt(zipname):
    src=Path(zipname).resolve()
    need(src.is_file() and src.stat().st_size==21711179 and
         sha(src.read_bytes())=='0c829093a3c0ee82c0933a3f0c955365ae03a207468286870384481da3c79545',
         'Use the original Mi9-Cepheus-RC1-Prebuilt.zip')
    with zipfile.ZipFile(src) as z:
        binary=z.read('Mi9-Cepheus-RC1-Prebuilt/dist/Image-dtb')
    need(sha(binary)=='ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8','Kernel pin')
    return binary
def main():
    need(len(sys.argv)==3 and os.geteuid()!=0,
         'Use an unprivileged Linux shell: python3 -I pack.py /path/to/Mi9-Cepheus-RC1-Prebuilt.zip new-output.zip')
    out=Path(sys.argv[2]).resolve()
    need(not out.exists() and out.parent.is_dir(),'Choose a new output ZIP outside the sources')
    need(not out.is_relative_to(root),'Output must be outside sources')
    files={'Image-dtb':emit_prebuilt(sys.argv[1]), 'skip_mount':b''}
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'runner'
        subprocess.run(['bash',root/'compile.sh',exe],check=True)
        files['runner']=exe.read_bytes()
    for key in ['customize.sh','module.prop','guard.sh','action.sh','NOTICE.txt']:
        data=(root/'module'/key).read_bytes()
        need(b'\r' not in data and data.endswith(b'\n'),'Use Unix line endings')
        if key=='guard.sh':
            need(data.count(b'@RUNNER@')==1,'installer integrity pin')
            data=data.replace(b'@RUNNER@',sha(files['runner']).encode('ascii'))
        files[key]=data
    for entry in ['AVB-LICENSE','kernel-COPYING','libmd.txt','musl.txt']:
        k='licenses/'+entry
        files[k]=(root/k).read_bytes()
    files['SHA256SUMS']=''.join(sha(files[k])+'  '+k+'\n' for k in sorted(files)).encode('ascii')
    with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED) as pkg:
        for k in sorted(files):
            entry=zipfile.ZipInfo(k,(2026,12,29,0,0,0))
            entry.create_system=3
            entry.external_attr=(0o100755 if k in {'action.sh','runner','customize.sh'} else 0o100644)<<16
            pkg.writestr(entry,files[k],compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    with zipfile.ZipFile(out) as pkg:
        need(pkg.testzip() is None and set(pkg.namelist())==set(files),'ZIP readback')
        for k in files:need(pkg.read(k)==files[k],'ZIP changed: '+k)
    print(sha(out.read_bytes()),out.name)
if __name__=='__main__':
    main()
