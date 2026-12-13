import os
from unittest.mock import patch
import hashlib
import io
import json
from pathlib import Path
import tempfile
import tarfile
import unittest

from deploy import receive
from source.public_archive import build

def asset(blob, ext):
    return 'assets/'+hashlib.sha256(blob).hexdigest()[:24]+'.'+ext

def data(tag=b'1'):
    body=b'content'+tag
    icon=b'ico'
    script=asset(body,'bin').encode()
    html=('广东工业大学<script src="./'+asset(script,'js')+'"></script>').encode()
    return {'index.html':html,'credits.txt':b'credits',asset(icon,'ico'):icon,
            asset(script,'js'):script,asset(body,'bin'):body}

def archive(files, extra=None):
    buf=io.BytesIO()
    with tarfile.open(mode='w',fileobj=buf) as tf:
        for name,raw in files.items():
            info=tarfile.TarInfo(name)
            info.size=len(raw)
            tf.addfile(info,io.BytesIO(raw))
        if extra:tf.addfile(extra)
    return buf.getvalue()

class Release(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.base=Path(t.name)
        self.root=self.base/'automation'
        for p in ('releases','state','staging'):(self.root/p).mkdir(parents=True)
        self.first=self.base/'releases'/'aabbcc112233'
        (self.first/'assets').mkdir(parents=True)
        for name,raw in data(b'old').items():(self.first/name).write_bytes(raw)
        if os.name=='nt':
            # Windows without Developer Mode cannot create symbolic links.
            # Linux CI always runs the real os.replace and symlink implementation.
            current={}
            def swap(target,root):current[root]=target
            stub=patch.multiple(receive,atomic_link=swap,active=lambda root: current[root])
            stub.start()
            self.addCleanup(stub.stop)
        receive.atomic_link(self.first,self.root)

    def publish(self,i,verify=None):
        buf=archive(data(str(i).encode()))
        cmd=receive.parse(f'publish {i} 1 {i:040x} '+receive.sha(buf))
        return receive.transaction(self.root,cmd,io.BytesIO(buf),verify or self.compare)

    def compare(self,files):
        for name,digest in files.items():
            self.assertEqual(receive.sha((receive.active(self.root)/name).read_bytes()),digest)

    def package(self,payload):
        tar=self.base/'sample.tar'
        tar.write_bytes(payload)
        return tar

    def test_only_declared_commands(self):
        for bad in ['publish','publish 1 1 x y','status extra','rollback','status\n','']:
            with self.subTest(bad=bad),self.assertRaises(ValueError):receive.parse(bad)
        self.assertEqual(receive.parse('status'),('status',))

    def test_reject_bad_archive_and_limit(self):
        for item in ['../other','assets/extra.jpg','index.html','assets/'+'0'*24+'.bin']:
            with self.subTest(item=item),self.assertRaises(ValueError):
                receive.unpack(self.package(archive(data(),tarfile.TarInfo(item))),self.base/('bad'+str(len(list(self.base.iterdir())))))
        ln=tarfile.TarInfo('assets/'+'c'*24+'.bin')
        ln.type=tarfile.SYMTYPE
        ln.linkname='elsewhere'
        with self.assertRaises(ValueError):
            receive.unpack(self.package(archive(data(),ln)),self.base/'symlink')
        with self.assertRaises(ValueError):
            receive.receive(io.BytesIO(b'abc'),'a'*64,self.base/'bad.tar')

    def test_incomplete_model(self):
        files={k:v for k,v in data().items() if not k.endswith('.bin')}
        with self.assertRaises(ValueError):
            receive.unpack(self.package(archive(files)),self.base/'incomplete')

    def test_automatic_recovery(self):
        self.publish(1)
        current=receive.active(self.root)
        def fail(_):raise ValueError('failed origin')
        with self.assertRaises(ValueError):self.publish(2,fail)
        self.assertEqual(receive.active(self.root),current)

    def test_order_retry_and_rollback(self):
        self.publish(1)
        previous=receive.active(self.root)
        self.assertEqual(self.publish(1)['verified'],previous.name)
        self.publish(2)
        self.assertTrue((receive.active(self.root)/asset(b'content1','bin')).is_file())
        with self.assertRaises(ValueError):self.publish(1)
        with self.assertRaises(ValueError):
            receive.transaction(self.root,('rollback','d'*40),None,self.compare)
        receive.transaction(self.root,('rollback',f'{2:040x}'),None,self.compare)
        self.assertEqual(receive.active(self.root),previous)
        self.assertTrue((self.first/'index.html').exists())

    def test_retention(self):
        for i in range(1,9):self.publish(i)
        self.assertEqual(len(list((self.root/'releases').iterdir())),5)
        self.assertTrue((self.first/'index.html').exists())

    def test_real_site(self):
        receipt=Path('.work/release.json')
        if not receipt.exists():self.skipTest('Run the web build for the integration check')
        prior=json.loads(receipt.read_bytes())
        generated=build()
        self.assertEqual(prior,generated)
        files=receive.unpack(Path('.work/campus.tar'),self.base/'real-site')
        self.assertEqual(files,prior['files'])
        self.assertEqual(files['index.html'],prior['page'])
        catalog=json.loads(Path('.work/browser/catalog.json').read_bytes())
        index=json.loads(Path('.work/site-index.json').read_bytes())
        self.assertEqual(receive.sha(Path('model/GDUT.glb').read_bytes()),catalog['source'])
        self.assertEqual(receive.sha(Path('.work/browser/base.glb').read_bytes()),index['manifest']['data']['digest'])
        from source.web_budget import run,evaluate
        budget=run()
        self.assertGreater(budget['nearCells'],10)
        self.assertGreater(budget['hdSurfaces'],4)
        with self.assertRaisesRegex(ValueError,'startupMiB'):
            evaluate(index,catalog,30*1024*1024,budget['limits'],sum(m.get('raw',0) for m in index['manifest'].values()))
        with self.assertRaisesRegex(ValueError,'incomplete partition'):
            evaluate(index,dict(catalog,nearTriangles=0),0,budget['limits'],0)
        starts=json.loads(Path('data/startpoints.json').read_bytes())
        self.assertEqual(len(starts),20)
        self.assertTrue({'图书馆','南门','文化活动中心','求是科技楼'}.issubset(starts))
        self.assertGreater(len(json.loads(Path('data/locations.json').read_bytes())),80)

if __name__=='__main__':unittest.main()
