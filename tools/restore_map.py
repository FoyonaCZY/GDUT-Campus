"""Reconstruct the release in an empty folder from checked v0.7.0 assets.
Python 3.11+. No engine installation or third-party Python packages required.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import tempfile
import urllib.request
from zipfile import ZipFile

ROOT = 'GDUT-Campus-UE5.9'
LIBRARY = 'Unreal/GDUTWalk/SourceArt/Library.glb'
SCENE = 'GDUT-UE.glb'
KIT = ROOT + '.zip'
BASE = 'https://github.com/FoyonaCZY/GDUT-Campus/releases/download/v0.7.0/'
HASH = {
    KIT: '9feca05b3de6e506055e5a9d04f36146ecb7a69e5b407bdb5842277dd04283a4',
    SCENE: '2d7c7ca09f2ea7dd96bf4cb5586e6ac3219cf0459cfd43a2de91e1ccf4db72cb',
}

def check(path, digest):
    with path.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != digest:
            raise ValueError('SHA-256 mismatch: '+path.name)

def baseline(folder, name, download):
    p=folder/name
    if not p.exists():
        if not download:
            raise FileNotFoundError(f'Place {BASE+name} in {folder} or pass --download')
        folder.mkdir(parents=True,exist_ok=True)
        print('Downloading',BASE+name,flush=True)
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            candidate=Path(tmp)/name
            with urllib.request.urlopen(BASE+name,timeout=120) as src, candidate.open('xb') as dst:
                shutil.copyfileobj(src,dst,1024**2)
            check(candidate,HASH[name])
            candidate.rename(p)
    check(p,HASH[name])
    return p

def rebuild(src, patch, target, key, digest):
    chunks=json.loads(patch.read(key+'.json'))
    with target.open('xb') as dst, patch.open(key+'.dat') as extra:
        for offset,length in chunks:
            if length<0 or length>1024**3 or offset < -1:
                raise ValueError('Invalid segment')
            if offset>=0:src.seek(offset)
            stream=src if offset>=0 else extra
            while length:
                b=stream.read(min(length,1024**2))
                if not b:raise ValueError('Truncated model data')
                dst.write(b)
                length-=len(b)
    check(target,digest)

def restore(folder, output, archive, mode, download=False):
    output.mkdir(parents=True,exist_ok=True)
    dest=output/(ROOT if mode=='kit' else SCENE)
    if dest.exists():raise FileExistsError('Choose another output directory: '+str(dest))
    base=baseline(folder,KIT if mode=='kit' else SCENE,download)
    with tempfile.TemporaryDirectory(dir=output) as temp, ZipFile(archive) as patch:
        out=Path(temp)/dest.name
        meta=json.loads(patch.read('MAP.json'))
        if mode=='scene':
            with base.open('rb') as src:
                rebuild(src,patch,out,'scene',meta['map']['sha256'])
        else:
            out.mkdir()
            (out/'MAP.json').write_bytes(patch.read('MAP.json'))
            with ZipFile(base) as bundle:
                old=Path(temp)/'base.glb'
                with bundle.open(ROOT+'/'+LIBRARY) as src,old.open('xb') as dst:
                    shutil.copyfileobj(src,dst,1024**2)
                for path,info in meta['files'].items():
                    rel=PurePosixPath(path)
                    if rel.is_absolute() or '..' in rel.parts or ':' in path or '\\' in path:
                        raise ValueError('Invalid relative path')
                    f=out/rel
                    if not f.resolve().is_relative_to(out.resolve()):raise ValueError(path)
                    f.parent.mkdir(exist_ok=True,parents=True)
                    if path==LIBRARY:
                        with old.open('rb') as src:rebuild(src,patch,f,'library',info['sha256'])
                    else:
                        file,member=(patch,'update/'+path) if 'update/'+path in patch.NameToInfo else (bundle,ROOT+'/'+path)
                        with file.open(member) as src,f.open('xb') as dst:
                            shutil.copyfileobj(src,dst,1024**2)
                        check(f,info['sha256'])
        out.rename(dest)
    print('Verified',meta['tag'],meta['revision'],dest)

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('mode',choices=['kit','scene'])
    cli.add_argument('--base',type=Path,default=Path.cwd())
    cli.add_argument('--output',type=Path,default=Path.cwd())
    cli.add_argument('--download',action='store_true',help='Fetch the missing v0.7.0 base from GitHub')
    args=cli.parse_args()
    restore(args.base,args.output,Path(__file__).with_name('update.zip'),args.mode,args.download)
