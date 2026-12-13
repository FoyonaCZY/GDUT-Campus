"""Compare the HTTPS website with the local receipt. No deployment credentials."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import re
import sys
import time
import urllib.request

BASE='https://gdut.czy.ee/'
def check(item):
    name,expected=item
    if not re.fullmatch(r'index\.html|credits\.txt|assets/[a-f0-9]{24}\.(?:ico|bin|js)',name):
        raise ValueError('Unexpected file name')
    url=BASE+('' if name=='index.html' else name)
    for i in range(5):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'GDUT Campus Release Check','Accept-Encoding':'identity','Cache-Control':'no-cache'})
            with urllib.request.urlopen(req,timeout=45) as resp:
                if resp.status!=200:raise ValueError('Status '+str(resp.status))
                raw=resp.read(4194305)
            if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('Digest did not match')
            return len(raw)
        except (OSError,ValueError) as e:
            if i==4:raise RuntimeError('Public verification failed for '+name) from e
            time.sleep(2**i)

def main(path):
    files=json.loads(path.read_bytes())['files']
    if 'index.html' not in files or len(files)<5:raise ValueError('Incomplete receipt')
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        sizes=list(pool.map(check,files.items()))
    print(f'Public HTTPS: verified {len(files)} files, {sum(sizes)} bytes.')

if __name__=='__main__':main(Path(sys.argv[1] if len(sys.argv)>1 else '.work/release.json'))
