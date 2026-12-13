"""Verify every release asset over HTTP. Does not need any credentials."""
import time, json,sys,hashlib,gzip
import urllib.request as request
import concurrent.futures
from pathlib import Path
root=Path('site')
base='https://gdut.czy.ee/'
meta=json.loads(Path('.work/site-index.json').read_bytes())
entries=['index.html','credits.txt',meta['entry'],meta['icon']]+[part['path']for lib in meta['manifest'].values()for part in lib['chunks']]
def download(name):
    sha=lambda data:hashlib.sha256(data).hexdigest()
    expected=sha((root/name).read_bytes())
    url=base+('' if name=='index.html' else name)
    for attempt in range(3):
        t=time.monotonic()
        try:
            with request.urlopen(request.Request(url,headers={'User-Agent':'Campus deployment verification','Accept-Encoding':'identity'}),timeout=120) as r:
                b=r.read()
                if r.headers.get('Content-Encoding')=='gzip':b=gzip.decompress(b)
                if r.status!=200 or sha(b)!=expected:raise ValueError('hash mismatch on '+name)
                return dict(file=name,bytes=len(b),valid=True,seconds=round(time.monotonic()-t,2),cache=r.headers.get('EO-Cache-Status'),contentType=r.headers.get('Content-Type'))
        except Exception as exc:
            if attempt==2:return dict(file=name,valid=False,error=str(exc))
            time.sleep(1+attempt)
with concurrent.futures.ThreadPoolExecutor(5)as pool:
    result=list(pool.map(download,entries))
Path('.work/live-check.json').write_text(json.dumps(result,indent=2))
print(sum(r['valid'] for r in result),'of',len(result),'files match;',sum(r.get('bytes',0)for r in result),'bytes')
print([r for r in result if not r['valid']])
sys.exit(0 if all(r['valid']for r in result)else 1)
