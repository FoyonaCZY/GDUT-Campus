"""Pinned, engine-only geometry. Nothing here is a dependency of the web build."""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import os
import re
import time
import urllib.request

HERE=Path(__file__).resolve().parent
CATALOG=HERE/'native_assets.json'
CACHE=HERE.parent/'data'/'native'

def valid(path,row):
    if not path.is_file() or path.stat().st_size!=row['size']:return False
    with path.open('rb') as source:
        return hashlib.file_digest(source,'sha256').hexdigest()==row['sha256']

def fetch(item):
    key,row=item
    if not re.fullmatch(r'[a-z0-9_]+/(?:textures/)?[a-z0-9_]+\.(?:gltf|bin|jpg|png)',key):
        raise ValueError('Invalid asset path '+key)
    if not row['url'].startswith('https://dl.polyhaven.org/file/ph-assets/'):
        raise ValueError('Expected a pinned Poly Haven download for '+key)
    file=CACHE/key
    if valid(file,row):return
    file.parent.mkdir(exist_ok=True,parents=True)
    temp=file.with_name(file.name+'.partial')
    for n in range(4):
        try:
            req=urllib.request.Request(row['url'],headers={'User-Agent':'GDUT-Campus/1.0 (github.com/FoyonaCZY/GDUT-Campus)'})
            with urllib.request.urlopen(req,timeout=108) as response, temp.open('wb') as f:
                while part:=response.read(512*1024):
                    if f.tell()+len(part)>row['size']:raise ValueError('Unexpected asset size '+key)
                    f.write(part)
            if not valid(temp,row):raise OSError('Invalid native asset digest '+key)
            os.replace(temp,file)
            return
        except OSError:
            if n==3:raise
            time.sleep(1+n)

def prepare():
    files=json.loads(CATALOG.read_bytes())
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        list(pool.map(fetch,files.items()))
    print('Verified',len(files),'native asset files',flush=True)
    return CACHE

if __name__=='__main__':prepare()
