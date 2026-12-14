"""Cross-check the metre model, Epic library, limits and first-person entry points."""
from pathlib import Path
import numpy as np
import struct,json,hashlib,math,copy,sys
import ast
from types import SimpleNamespace as NS

def read(path):
    b=Path(path).read_bytes()
    magic,v,n,j,tag=struct.unpack_from('<4sIII4s',b,0)
    assert magic==b'glTF' and v==2 and n==len(b) and tag==b'JSON'
    return json.loads(b[20:20+j]),memoryview(b)[j+28:]
def acc(g,d,idx):
    a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']]
    t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
    dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    return np.frombuffer(d,dtype=t,count=a['count']*dim,offset=v['byteOffset']).reshape(-1,dim)
def vec(x,y,z):return NS(x=x,y=y,z=z)
def xyz(v):return np.array([v.x,v.y,v.z])
def check_axes(active):
    # Test the exact transformation function used in the Editor for each
    # possible orientation in the horizontal plane.
    src=Path("Unreal/GDUTWalk/Tools/ImportCampus.py")
    fun=next(n for n in ast.parse(src.read_bytes()).body if isinstance(n,ast.FunctionDef) and n.name=="converter")
    env=dict(ue=NS(Vector=vec,Rotator=NS,Transform=NS),math=math,report={})
    exec(compile(ast.Module(body=[fun],type_ignores=[]),'probe','exec'),env)
    pts=np.array([[.15,.7,2.3],[1.3,.4,.08]],dtype=float)
    trials=0
    for order in [[0,2,1],[2,0,1]]:
        for sx in [-1,1]:
            for sy in [-1,1]:
                for unit in [1,100]:
                    def project(v):return np.asarray(v)[...,order]*[sx,sy,1]
                    signal=NS(origin=vec(*project([7,13,23])*unit),box_extent=vec(unit,unit,unit))
                    fn,make=env['converter'](NS(get_bounds=lambda:signal))
                    for idx in range(0,len(active),73):
                        row=active[idx]
                        pose=make(row)
                        theta=2*math.atan2(row[2][1],row[2][3])
                        cs=math.cos(theta);sn=math.sin(theta)
                        expected=project((pts*row[3])@np.array([[cs,0,-sn],[0,1,0],[sn,0,cs]])+row[1])*100
                        yaw=math.radians(pose.rotation.yaw)
                        cs=math.cos(yaw);sn=math.sin(yaw)
                        got=(project(pts)*unit*xyz(pose.scale))@np.array([[cs,sn,0],[-sn,cs,0],[0,0,1]])+xyz(pose.location)
                        assert np.allclose(got,expected,atol=1e-5)
                        trials+=1
    return trials

root=Path('Unreal/GDUTWalk/SourceArt')
d=json.loads((root/'placements.json').read_bytes())
limits=json.loads((root/'limits.json').read_bytes())
starts=json.loads((root/'starts.json').read_bytes())
source=d.get('source_model','GDUT.glb')
assert source in ('GDUT.glb','GDUT-UE.glb')
model=Path('model')/source
g1,b1=read(model)
if source=='GDUT-UE.glb':
    with Path('model/GDUT.glb').open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==g1['asset']['extras']['commonSHA256']==d['common_sha256']
    assert hashlib.sha256(Path('source/native_assets.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest()==d['vegetation_sha256']
    report=json.loads(Path('data/native-detail.json').read_bytes())
    assert report['nativeSHA256']==d['sha256']
    assert report['nativeTriangles']>report['sharedTriangles']
    assert report['rail']['modules']>10000
    assert all(report['greenery'][k]>0 for k in ('grass','oval','broad','bank','hedges'))
g2,b2=read(root/'Library.glb')
with model.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==d['sha256']
assert len(g1['meshes'])==len(d['meshes'])==len(g2['meshes'])-1
assert len(g2['materials'])==len(json.loads((root/'materials.json').read_bytes()))
placements=[];faces=0
for i,r in enumerate(d['meshes']):
    p1=g1['meshes'][i]['primitives']
    p2=g2['meshes'][i]['primitives']
    assert len(p1)==len(p2)==len(r['slots'])
    assert [p['material'] for p in p1]==[p['material']for p in p2]==r['slots']
    placements.extend(r['placements'])
    for a,b in zip(p1,p2):
        tri1=acc(g1,b1,a['indices']).ravel()
        tri2=acc(g2,b2,b['indices']).ravel()
        assert len(tri1)==len(tri2)
        faces+=len(tri2)//3
        for attr in ('POSITION','COLOR_0','TEXCOORD_0'):
            c=acc(g2,b2,b['attributes'][attr])
            assert np.all(np.isfinite(c))
            if attr in a['attributes']:assert np.array_equal(c[tri2],acc(g1,b1,a['attributes'][attr])[tri1])
        if 'TEXCOORD_1' in a['attributes']:
            uv0=acc(g1,b1,a['attributes']['TEXCOORD_1'])
            uv1=acc(g2,b2,b['attributes']['TEXCOORD_1'])
            assert np.allclose(uv0[tri1],uv1[tri2]) and uv1.min()>=0 and uv1.max()<=1
        ns=acc(g2,b2,b['attributes']['NORMAL'])
        assert np.allclose(np.linalg.norm(ns,axis=1),1.,atol=.00005)
assert len(placements)==sum('mesh' in n for n in g1['nodes'])
if source=='GDUT-UE.glb':
    from native_starts import starts as expected_starts
    assert starts==expected_starts() and len(starts)==33
else:assert len(starts)==20
assert len(limits)>200
images=json.loads((root/'texture-files.json').read_bytes())
assert len(images)==len(g2['images'])+1 and len(set(images))==len(images)
assert all((root/'Textures'/file).is_file()for file in images)
summary={'source_model':source,'meshes':len(d['meshes']),'placements':len(placements),'unique_model_triangles':faces,
         'transformation_tests':check_axes(placements),'source_texture_files':len(images),
         'start_count':len(starts),'shoreline_and_edge_segments':len(limits),'input_sha256':d['sha256']}
print(json.dumps(summary,indent=2))
Path('data/source-verification.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
