"""Fetch the pinned CC0 scans used by the map. No network access at runtime."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import time
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data'/'pbr'
INDEX=OUT/'sources.json'

def verify(blob,row):
    return len(blob)==row['size'] and hashlib.sha256(blob).hexdigest()==row['sha256']

def fetch(item):
    name,row=item
    if not re.fullmatch(r'[a-z_0-9]+\.(jpg|hdr)',name) or not row['url'].startswith('https://dl.polyhaven.org/file/ph-assets/'):
        raise ValueError('Unexpected texture location')
    dst=OUT/name
    if dst.is_file() and verify(dst.read_bytes(),row):return
    temp=dst.with_suffix(dst.suffix+'.download')
    for attempt in range(4):
        try:
            request=urllib.request.Request(row['url'],headers={'User-Agent':'GDUT-Campus/1.0 (github.com/FoyonaCZY/GDUT-Campus)'})
            with urllib.request.urlopen(request,timeout=75) as r:
                data=r.read(row['size']+1)
            if not verify(data,row):raise ValueError('Digest mismatch: '+name)
            temp.write_bytes(data)
            os.replace(temp,dst)
            print('Fetched',name,flush=True)
            return
        except (OSError,ValueError):
            if attempt==3:raise
            time.sleep(2**attempt)

def prepare(full=False):
    files=json.loads(INDEX.read_bytes())
    selected=[(k,v)for k,v in files.items() if full or not k.endswith('4k.hdr')]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch,selected))
    print('Verified',len(selected),'Poly Haven assets')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--full',action='store_true',help='Include 4K sky maps for the Windows runtime')
    prepare(p.parse_args().full)
