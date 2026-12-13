"""Package the public page and the exact files in its graph. No directory walks."""
from pathlib import Path
import hashlib,gzip,json,re,tarfile

def require(test,msg):
    if not test:raise ValueError(msg)

def sha(blob):return hashlib.sha256(blob).hexdigest()

def build(root=Path('.')):
    folder=root/'site'
    work=root/'.work'
    config=json.loads((work/'site-index.json').read_bytes())
    files={'index.html','credits.txt',config['entry'],config['icon']}
    html=(folder/'index.html').read_bytes()
    require(config['entry'].encode() in html,'Page is missing the entry bundle')
    required={'data','walkdata','day','evening'}
    require(required.issubset(config['manifest']),'Missing asset group')
    for name,meta in config['manifest'].items():
        if name not in required:
            expected={'detail':r'cell_-?[0-9]+_-?[0-9]+','surface':r'hd_[a-z]+','ground':r'walk_-?[0-9]+_-?[0-9]+'}.get(meta.get('kind'))
            require(expected and re.fullmatch(expected,name),'Unknown asset group')
        digest=hashlib.sha256()
        offset=0
        for block in meta['chunks']:
            f=block['path']
            require(re.fullmatch(r'assets/[a-f0-9]{24}\.bin',f),'Invalid chunk name')
            data=(folder/f).read_bytes()
            require(len(data)==block['len'] and offset==block['start'],'Invalid chunk offset')
            raw=gzip.decompress(data) if block['compressed'] else data
            offset+=len(raw)
            digest.update(raw)
            files.add(f)
        require(offset==meta['size'] and digest.hexdigest()==meta['digest'],'Bad data in '+name)
    receipts={}
    for f in sorted(files):
        require(f in {'index.html','credits.txt'} or re.fullmatch(r'assets/[0-9a-f]{24}\.(bin|ico|js)',f),'Bad path')
        p=folder/f
        require(p.resolve().is_relative_to(folder.resolve()) and p.is_file() and not p.is_symlink(),'Bad asset')
        raw=p.read_bytes()
        receipts[f]=sha(raw)
        if f.startswith('assets/'):require(p.stem==sha(raw)[:24],'Bad asset digest')
        if p.suffix in ('.js','.html'):
            require(not re.search(rb'(?:-----BEGIN [^-\n]*PRIVATE KEY|[a-zA-Z]:\\Users\\|root@|file:///|SecurityToken=)',raw),'Found local configuration')
    archive=work/'campus.tar'
    with tarfile.open(archive,'w',format=tarfile.USTAR_FORMAT)as out:
        for f in sorted(files):
            p=folder/f
            info=tarfile.TarInfo(f)
            info.size=p.stat().st_size
            info.mode=0o644
            info.mtime=0
            with p.open('rb') as stream:out.addfile(info,stream)
    meta={'archive':sha(archive.read_bytes()),'page':sha(html),'files':receipts}
    (work/'release.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
    print('Release',meta['page'][:12],len(files),'files',archive.stat().st_size,'bytes')
    return meta

if __name__=='__main__':build()
