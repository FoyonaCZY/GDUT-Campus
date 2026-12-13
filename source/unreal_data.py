"""Compile an instancing-friendly GLB mesh library and its verified transform manifest for UE5."""
import json,struct,hashlib,sys
from pathlib import Path
import numpy as np
root=Path('Unreal/GDUTWalk/SourceArt')
native='--native' in sys.argv
source='GDUT-UE.glb' if native else 'GDUT.glb'
src=(Path('model')/source).read_bytes()
n=struct.unpack_from('<I',src,12)[0]
gl=json.loads(src[20:20+n])
data=bytearray(src[28+n:])
nodes=gl['nodes']
manifest={'units':'metres','axes':['east','up','south'],'sha256':hashlib.sha256(src).hexdigest(),'meshes':[]}
manifest['source_model']=source
if native:
    from native_assets import CATALOG
    shared=gl['asset']['extras']['commonSHA256']
    with Path('model/GDUT.glb').open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=shared:raise ValueError('Stale common scene')
    manifest['common_sha256']=shared
    manifest['vegetation_sha256']=hashlib.sha256(CATALOG.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
for i,mesh in enumerate(gl['meshes']):
    manifest['meshes'].append({'id':i,'name':mesh['name'],'placements':[]})
    mesh['name']='CampusMesh_%03d'%i
for j in gl['scenes'][0]['nodes']:
    parent=nodes[j]
    for i in parent['children']:
        ob=nodes[i];k=ob['mesh']
        record=manifest['meshes'][k]
        record['layer']=parent['name']
        record['placements'].append([ob['name'],ob['translation'],ob.get('rotation',[0.,0.,0.,1.]),ob.get('scale',[1.,1.,1.])])
assert all(rec['placements'] for rec in manifest['meshes'])
from ue_surfaces import prepare
data=prepare(gl,data,manifest,root)
# Probe position lets the editor derive any axis conversion by the installed Interchange version.
def append(a,kind):
    while len(data)%4:data.append(0)
    acc={'bufferView':len(gl['bufferViews']),'componentType':5126 if kind=='VEC3' else 5123,'type':kind,'count':len(a)}
    if kind=='VEC3':acc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    gl['bufferViews'].append({'buffer':0,'byteOffset':len(data),'byteLength':a.nbytes,'target':34962 if kind=='VEC3' else 34963})
    gl['accessors'].append(acc)
    data.extend(a.tobytes())
    return len(gl['accessors'])-1
x,y,z=7.,13.,23.
verts=np.array([[x+dx,y+dy,z+dz] for dz in [-1,1] for dy in [-1,1] for dx in [-1,1]],'f4')
tris=np.array((0,2,1,2,3,1,4,5,6,6,5,7,0,1,4,4,1,5,1,3,5,3,7,5,3,2,7,2,6,7,2,0,6,6,0,4),'u2')
gl['meshes'].append({'name':'CampusAxisProbe','primitives':[{'attributes':{'POSITION':append(verts,'VEC3')},'indices':append(tris,'SCALAR'),'material':next(j for j,m in enumerate(gl['materials'])if m['name']=='立面与构件')}]})
gl['nodes']=[dict(name=m['name'],mesh=i) for i,m in enumerate(gl['meshes'])]
gl['scenes']=[dict(name='CampusMeshLibrary',nodes=list(range(len(gl['nodes']))))]
for i,m in enumerate(gl['materials']):m['name']='CampusMat_%03d'%i
for i,m in enumerate(gl['images']):m['name']='CampusTex_%03d'%i
gl['buffers'][0]['byteLength']=len(data)
s=json.dumps(gl,ensure_ascii=False,separators=(',',':')).encode('utf8')
s+=b' '*(-len(s)%4)
with (root/'Library.glb').open('wb')as f:
    f.write(struct.pack('<4sIII4s',b'glTF',2,len(data)+28+len(s),len(s),b'JSON'))
    f.write(s);f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)
(root/'placements.json').write_text(json.dumps(manifest,ensure_ascii=False,separators=(',',':')),encoding='utf8')
print(len(manifest['meshes']),'reusable assets and',sum(len(o['placements']) for o in manifest['meshes']),'placements')
