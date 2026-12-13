#!/usr/bin/env python3
"""Forced SSH command for the GDUT static site. Runs as an unprivileged user.

Install a reviewed copy outside the document root. Never execute scripts from
the received artifact. The only accepted files are the page, credits and
content-addressed static assets.
"""
from contextlib import contextmanager
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import shutil
import socket
import ssl
import sys
import tarfile
import tempfile

ROOT = Path('/srv/gdut.czy.ee/automation')
SITE = 'gdut.czy.ee'
LIMIT = 128 * 1024 * 1024
MAX_FILES = 180
ASSET = re.compile(r'assets/([0-9a-f]{24})\.(?:bin|ico|js)')
ID = re.compile(r'[1-9][0-9]{0,12}\.[1-9][0-9]{0,6}-[0-9a-f]{40}')

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def parse(command):
    require(len(command) <= 200, 'invalid request')
    match = re.fullmatch(r'publish ([1-9]\d{0,12}) ([1-9]\d{0,6}) ([a-f0-9]{40}) ([a-f0-9]{64})',command,re.ASCII)
    if match:
        return ('publish',*match.groups())
    match = re.fullmatch(r'rollback ([0-9a-f]{40})',command)
    if match:
        return ('rollback',match[1])
    if command == 'status':
        return ('status',)
    raise ValueError('unknown command')

def receive(stream, expected, dst):
    digest = hashlib.sha256()
    total = 0
    with dst.open('xb') as f:
        while block := stream.read(1024*512):
            total += len(block)
            require(total <= LIMIT, 'archive too large')
            digest.update(block)
            f.write(block)
    require(total>0 and digest.hexdigest()==expected,'wrong archive digest')

def unpack(source, dest):
    """Reject all links, sparse data, archive metadata paths and unexpected files."""
    dest.mkdir(mode=0o755)
    (dest/'assets').mkdir(mode=0o755)
    files = {}
    size = 0
    with tarfile.open(source,mode='r:',errorlevel=2) as tf:
        for member in tf:
            name = member.name
            match = ASSET.fullmatch(name)
            require(len(files)<MAX_FILES and name not in files,'duplicate or excessive files')
            require(member.type in (tarfile.REGTYPE,tarfile.AREGTYPE) and not member.issparse() and not member.linkname,'regular files only')
            require(match or name in ('index.html','credits.txt'),'unexpected file')
            require(0<member.size<=4*1024*1024,'wrong file size')
            size+=member.size
            require(size<=LIMIT,'unpacked data too large')
            with tf.extractfile(member) as f:
                raw=f.read(member.size+1)
            require(len(raw)==member.size,'short file')
            digest=sha(raw)
            if match:
                require(match.group(1)==digest[:24],'bad asset hash')
            files[name]=digest
            # Use only the validated path, with no tar permissions or ownership.
            target=dest/name
            with target.open('xb') as out:
                out.write(raw)
            target.chmod(0o644)
    require({'index.html','credits.txt'}<=files.keys(),'missing page')
    scripts=[n for n in files if n.endswith('.js')]
    require(len(scripts)==1 and any(n.endswith('.ico') for n in files),'missing bundle')
    html=(dest/'index.html').read_text(encoding='utf8')
    require('广东工业大学' in html and ('./'+scripts[0]) in html,'incorrect entry')
    code=(dest/scripts[0]).read_text(encoding='utf8')
    chunks=set(re.findall(r'assets/[0-9a-f]{24}\.bin',code))
    require(chunks and chunks=={n for n in files if n.endswith('.bin')},'incomplete model')
    return files

def atomic_link(target, root):
    path=root/('.next-'+str(os.getpid()))
    path.symlink_to(os.path.relpath(target,root),target_is_directory=True)
    try:
        os.replace(path,root/'current')
    finally:
        path.unlink(missing_ok=True)

def write_json(path, document):
    tmp=path.with_suffix('.tmp')
    with tmp.open('w',encoding='utf8') as f:
        json.dump(document,f,sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp,path)

def origin(files):
    """Verify the served HTTPS origin, excluding external CDN caches."""
    class Local(http.client.HTTPSConnection):
        def connect(self):
            tcp=socket.create_connection(('127.0.0.1',443),timeout=15)
            self.sock=self._context.wrap_socket(tcp,server_hostname=self.host)
    client=Local(SITE,timeout=20,context=ssl.create_default_context())
    try:
        for name,digest in files.items():
            client.request('GET','/' if name=='index.html' else '/'+name,headers={'Accept-Encoding':'identity'})
            response=client.getresponse()
            raw=response.read(4*1024*1024+1)
            require(response.status==200 and sha(raw)==digest,'origin verification failed')
    finally:
        client.close()

def assets_of(folder):
    return sorted('assets/'+p.name for p in (folder/'assets').iterdir()
                  if ASSET.fullmatch('assets/'+p.name) and p.is_file() and not p.is_symlink())

def preserve(folder, dest, names):
    for name in names:
        if not ASSET.fullmatch(name):continue
        src=folder/name
        if (dest/name).exists():continue
        require(src.is_file() and not src.is_symlink(),'invalid previous asset')
        try:os.link(src,dest/name)
        except OSError:shutil.copyfile(src,dest/name)

def active(root):
    path=(root/'current').resolve(strict=True)
    require(path.parent in (root/'releases',root.parent/'releases'),'invalid live directory')
    return path

@contextmanager
def lock(root):
    import fcntl
    with (root/'state'/'publish.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        yield

def transaction(root, command, stream, verify=origin):
    """Call under lock. A release is visible only after all hashes pass."""
    statefile=root/'state'/'live.json'
    state=json.loads(statefile.read_bytes()) if statefile.exists() else {}
    current=active(root)
    if command[0]=='status':
        return {'current':current.name,'previous':state.get('previous',''),'page':sha((current/'index.html').read_bytes())}
    require(state.get('current',current.name)==current.name,'state is inconsistent')
    if command[0]=='rollback':
        require(ID.fullmatch(current.name) and current.name.endswith('-'+command[1]),'not the current revision')
        parent=state.get('previous','')
        require(ID.fullmatch(parent) or re.fullmatch('[a-f0-9]{12}',parent),'no previous revision')
        dest=root/'releases'/parent if ID.fullmatch(parent) else root.parent/'releases'/parent
        require((dest/'index.html').is_file(),'missing previous release')
        files={'index.html':state['previous_page']}
        new={**state,'current':dest.name,'previous':'','page':files['index.html']}
    else:
        _,run,attempt,rev,digest=command
        order=[int(run),int(attempt)]
        name=f'{run}.{attempt}-{rev}'
        require(ID.fullmatch(name),'invalid name')
        if state.get('current')==name and state.get('archive')==digest:
            verify({'index.html':state['page']})
            return {'verified':name,'page':state['page']}
        require(order>state.get('order',[0,0]),'outdated build')
        dest=root/'releases'/name
        require(not dest.exists(),'release name already used')
        with tempfile.TemporaryDirectory(dir=root/'staging') as stage:
            tar=Path(stage)/'campus.tar'
            receive(stream,digest,tar)
            candidate=Path(stage)/'web'
            files=unpack(tar,candidate)
            # Preserve resources referenced by pages already open during the switch.
            old_manifest=root/'state'/(current.name+'.json')
            old_files=json.loads(old_manifest.read_bytes()) if old_manifest.exists() else assets_of(current)
            preserve(current,candidate,old_files)
            os.replace(candidate,dest)
        write_json(root/'state'/(name+'.json'),files)
        new={'order':order,'current':name,'previous':current.name,'archive':digest,
             'page':files['index.html'],'previous_page':sha((current/'index.html').read_bytes())}
    atomic_link(dest,root)
    try:
        verify(files)
        write_json(statefile,new)
    except BaseException:
        atomic_link(current,root)
        raise
    # Keep several earlier CI releases, never touch the original manual releases.
    paths=[p for p in (root/'releases').iterdir() if ID.fullmatch(p.name) and p.is_dir() and not p.is_symlink()]
    for saved in sorted(paths,key=lambda p:p.stat().st_mtime,reverse=True)[5:]:
        if saved.name in (new['current'],new['previous'],current.name):continue
        if saved.resolve().parent==root/'releases':
            try:
                shutil.rmtree(saved)
                (root/'state'/(saved.name+'.json')).unlink(missing_ok=True)
            except OSError:pass
    return {'current':dest.name,'previous':current.name,'files':len(files),'page':new['page']}

def main():
    os.umask(0o022)
    command=parse(os.environ.get('SSH_ORIGINAL_COMMAND',''))
    with lock(ROOT):
        print(json.dumps(transaction(ROOT,command,sys.stdin.buffer)))

if __name__=='__main__':main()
