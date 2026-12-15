"""Prevent credentials, private source photos and generated binaries in the public tree."""
from pathlib import Path
import re
import hashlib
import subprocess
import sys

FORBIDDEN = {'.work', '.ssh', 'node_modules', 'Saved', 'Intermediate', '實景參考',
             '实景参考', 'reference', 'DerivedDataCache', '.godot','site','Windows','Content'}
SECRET = re.compile(rb'-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----|(?:gh[pousr]_|github_pat_)[A-Za-z_0-9]{28,}|'
                    rb'(?im:^\s*(?:SecurityToken|password|access_token|private_key)\s*=\s*["\x27]?[A-Za-z0-9_+/=-]{12,})|'
                    rb'[a-zA-Z]:[\\/]Users[\\/][^/\\\r\n ]+[\\/]|(?:^|\n)ssh-ed25519 AAAA')

def audit(paths):
    bad=[]
    for name in paths:
        p=Path(name)
        if not p.exists() or p.is_symlink() or not p.is_file():
            bad.append(name);continue
        ext=p.suffix.lower()
        if (FORBIDDEN.intersection(p.parts) or p.name.startswith('.env') or
            p.name=='DefaultEngine.ini' or ext in {'.exe','.dll','.key','.pem','.p12','.pfx','.pck','.tar','.zip','.log','.glb','.uasset','.umap','.res','.pdf'}):
            bad.append(name);continue
        if p.stat().st_size>3*1024*1024:bad.append(name);continue
        blob=p.read_bytes()
        if SECRET.search(blob):bad.append(name);continue
        if ext in ('.ico','.webp','.png','.jpeg','.jpg'):
            # Only the pinned, generated food texture may accompany source.
            # Never allow real-world reference photos through this exception.
            if p.as_posix()=='source/dining-atlas.jpg' and hashlib.sha256(blob).hexdigest()=='8034a1007f247077e30b7854792c130257b94f1539094b3103046b1aa3d1eb45':
                continue
            if not (p.as_posix()=='source/campus.ico' or p.as_posix().startswith('docs/img/')):
                bad.append(name)
        elif b'\x00' in blob:bad.append(name)
    return bad

if __name__=='__main__':
    names=subprocess.check_output(['git','ls-files','-z']).decode('utf8').strip('\0').split('\0')
    bad=audit(names)
    if bad:
        print('Disallowed source paths or content:',*bad,sep='\n')
        sys.exit(1)
    print('Checked',len(names),'tracked files')
