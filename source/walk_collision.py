"""Prepare a compact, local, browser-only walk collider, in GLB coordinates."""
import struct,json,gzip,re,io
from pathlib import Path
import numpy as np
from math import sin,cos,atan2
from collections import Counter

src=Path('model/GDUT.glb').read_bytes()
n=struct.unpack_from('<I',src,12)[0]
j=json.loads(src[20:20+n])
data=src[28+n:]
def get(ii,dim):
    a=j['accessors'][ii];v=j['bufferViews'][a['bufferView']]
    return np.frombuffer(data,{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*dim,
                         offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,dim)

cube=np.array([[i&1,(i>>1)&1,(i>>2)&1] for i in range(8)],'f4')-.5
faces=np.array([0,2,1,2,3,1,4,5,6,6,5,7,0,1,4,4,1,5,1,3,5,3,7,5,3,2,7,2,6,7,2,0,6,6,0,4]).reshape(-1,3)
def proxy(w,h,d):
    a=cube*[w,h,d]+[0,h*.5,0]
    return a[faces]

clouds=[];lamps=[]
exterior={i for group in j['nodes'] if group['name'].startswith(('12 ','14 ')) for i in group.get('children',[])}
for index,nd in enumerate(j['nodes']):
    if 'mesh' not in nd or index in exterior:continue
    name=nd['name']
    if name in ('团结湖 · 河涌水面','灌木'):continue
    mesh=j['meshes'][nd['mesh']]
    p=np.asarray(nd['translation'],dtype='f4')
    if name in ['常绿乔木','花木','棕榈']:
        cloud=proxy(.55,3.0,.55)
    elif name in ['路灯','景观灯']:
        cloud=proxy(.247,4,.247)
    elif name=='单车':cloud=proxy(1.7,1,.44)
    elif name=='停车':cloud=proxy(4.48,1.46,1.86)
    elif '长椅' in name:cloud=proxy(1.8,.87,.55)
    elif name=='分类垃圾箱':cloud=proxy(1.01,1,.52)
    else:
        chunk=[]
        for prim in mesh['primitives']:
            v=get(prim['attributes']['POSITION'],3)
            f=get(prim['indices'],1).reshape(-1,3)
            above=v[f,1]+p[1]
            ceiling=40.0 if name=='图书馆 · 校史馆' else 18.8
            f=f[(above.min(1)<ceiling)&(above.max(1)>-.2)]
            if len(f):chunk.append(v[f])
        if not chunk:continue
        cloud=np.concatenate(chunk)
    if 'rotation' in nd:
        cloud=cloud*np.asarray(nd['scale'],dtype='f4')
        a=2*atan2(nd['rotation'][1],nd['rotation'][3])
        mat=np.asarray([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]])
        cloud=cloud@mat
        if name=='路灯':lamps.append(np.round(p+np.array([1.52,7.27,0])@mat,2).tolist())
    clouds.append(cloud+p)
arr=np.concatenate(clouds)
assert np.all(np.isfinite(arr))
# Raw, little endian millimetres. Separate arrays compress well, and maintain
# sub-centimetre precision even at the edge of the campus.
mm=np.rint(arr*1000).astype('<i4').reshape(-1,3).T.copy()
Path('data/Walking.bin.gz').write_bytes(gzip.compress(mm.tobytes(),compresslevel=4,mtime=0))
from west_quarter import fixture_centres
from junction import lights as junction_lights
from library_hall import lighting as reading_lights
lamps.extend([list(v) for v in fixture_centres()+junction_lights()+reading_lights()])
for node in j['nodes']:
    lamps.extend(node.get('extras',{}).get('soffit',[]))
Path('data/lamps.json').write_text(json.dumps(lamps,separators=(',',':')))
s=Path('game/campus.gd').read_text(encoding='utf8').split('const PLACES=')[1].split('var walker')[0].strip()
s=re.sub(r',\s*}', '}', s)
s=re.sub(r'(?<!\d)\.(\d)',r'0.\1',s)
s=re.sub(r'(\d)\.(?=\s*[,\]])',r'\1.0',s)
p=json.loads(s)
Path('data/startpoints.json').write_text(json.dumps(p,ensure_ascii=False),encoding='utf8')
print(len(arr),'triangles',round(Path('data/Walking.bin.gz').stat().st_size/1e6,2),'MB',len(lamps),'street lights',len(p),'entry points')
