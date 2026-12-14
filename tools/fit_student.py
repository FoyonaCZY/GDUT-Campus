"""Bake exposed skin from MakeHuman's CC0 HM08 mesh and system assets.
Only dressed-avatar components are exported. Coordinates are metres.
Usage: python tools/fit_student.py path/to/makehuman/data path/to/system_assets_cc0.zip
"""
import base64, json, sys, zipfile, zlib
from pathlib import Path
from io import BytesIO
import numpy as np
from PIL import Image

p=Path(sys.argv[1])
archive=zipfile.ZipFile(sys.argv[2])
def read(name):
    f=p/name
    if not f.exists():f=p/Path(name).name
    return f.read_text(encoding='utf8').splitlines()

def obj(lines):
    coords=[];uv=[];faces=[];groups={}
    group=groups.setdefault('',set())
    for row in lines:
        parts=row.split()
        if not parts:continue
        if parts[0]=='v':coords.append(list(map(float,parts[1:4])))
        elif parts[0]=='vt':uv.append(list(map(float,parts[1:3])))
        elif parts[0]=='g':group=groups.setdefault(parts[1],set())
        elif parts[0]=='f':
            face=[tuple(int(i)-1 for i in x.split('/')[:2]) for x in parts[1:]]
            group.update(i for i,_ in face)
            if group is groups.get('body'):faces.append(face)
    return np.array(coords),np.array(uv),faces,groups

pts,uv,faces,groups=obj(read('3dobjs/base.obj'))
for name in ['asian-female-young','universal-female-young-averagemuscle-averageweight']:
    for row in read('targets/macrodetails/'+name+'.target'):
        if row and row[0].isdigit():
            i,*xyz=row.split()
            pts[int(i)]+=np.array(xyz[:3],float)

def joint(key):return pts[list(groups['joint-'+key])].mean(0)
def unit(v):return v/np.linalg.norm(v)
def part(test):
    f=[face for face in faces if test(pts[[j for j,_ in face]].mean(0))]
    lookup={}
    tris=[]
    for face in f:
        idx=[lookup.setdefault(pair,len(lookup)) for pair in face]
        for j in range(2,len(idx)):tris.append([idx[0],idx[j-1],idx[j]])
    a,b=np.array(list(lookup)).T
    return pts[a].copy(),uv[b],np.array(tris)

def refine(x,u,t):
    e=np.sort(np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]])),axis=1)
    pairs,inv=np.unique(e,axis=0,return_inverse=True)
    a,b,c=(inv+len(x)).reshape(3,-1)
    i,j,k=t.T
    faces=np.vstack([np.column_stack(f) for f in [(i,a,c),(a,j,b),(c,b,k),(a,b,c)]])
    return np.vstack((x,x[pairs].mean(1))),np.vstack((u,u[pairs].mean(1))),faces

out={}
def pack(name,x,c,t):
    # Millimetric sub-steps, 8-bit sRGB, compact 16-bit indices.
    assert len(x)<65535 and np.abs(x).max()<1 and t.max()<len(x)
    v=np.round(x*32000).astype('<i2')
    rgb=np.clip(np.round(c),0,255).astype('u1')
    data=v.T.tobytes()+rgb.T.tobytes()+t.astype('<u2').tobytes()
    out[name]=[len(x),base64.b64encode(zlib.compress(data,9)).decode()]
    print(name,len(v),len(t),len(out[name][1]))
tex=np.asarray(Image.open(BytesIO(archive.read('skins/young_asian_female/young_lightskinned_female_diffuse3.png'))).convert('RGB'))
def skin(uv):
    h,w=tex.shape[:2]
    pixels=tex[np.clip(np.rint((1-uv[:,1])*h).astype(int),0,h-1),np.clip(np.rint(uv[:,0]*w).astype(int),0,w-1)]
    # Remove some of the original baked-in yellow light.
    return pixels.astype(float)*[.91,.89,.91]+[28,28,25]
def portrait(v):
    return np.column_stack(((v[:,2]-.306)*.113,v[:,0]*.113,(v[:,1]+.545)*.109))
def features(v):
    lat,y,z=v.T
    r=np.abs(lat)
    # Soft smile, slightly open upper lids.
    v[:,1]+=.057*np.exp(-((r-.173)/.073)**2-((y-5.16)/.069)**2)*np.clip(z*4-4,0,1)
    v[:,1]+=.013*np.exp(-((r-.28)/.14)**2-((y-5.837)/.045)**2)*np.clip(z*5-5,0,1)
    # Preserve the neck seam under the collar while fitting the jaw.
    v[:,0]*=1-.082*np.exp(-((y-5.21)/.46)**2)
    return v
x,u,t=part(lambda q:q[1]>4.08 and abs(q[0])<.66)
x,u,t=refine(features(x),u,t)
if len(x)<15100:x,u,t=refine(x,u,t)
q=portrait(x)
neck=np.clip((.588-q[:,2])/.061,0,1)
q[:,0]=q[:,0]*(1-.44*neck)+.004*neck
q[:,1]*=1-.47*neck
q[:,2]-=neck*.035
complexion=skin(u)
for h in (-1,1):
    weight=np.exp(-((q[:,1]-h*.043)/.019)**2-((q[:,2]-.663)/.013)**2)*np.clip((q[:,0]-.035)*27,0,1)
    complexion+=weight[:,None]*[9,-9,-5]
pack('head',q,complexion,t)
# Arm from the elbow through the finger tips. Bind the actual palm plane
# using the MCP joints to avoid arbitrary twist near a vertical forearm.
for side,h in [('l',1),('r',-1)]:
    def j(name):return joint(side+'-'+name)
    origin=j('elbow')
    along=unit(j('hand')-origin)
    across=unit(j('finger-2-1')-j('finger-5-1'))
    normal=unit(np.cross(along,across))
    across=unit(np.cross(normal,along))
    x,u,t=part(lambda q:q[0]*h>2.23 and (q-origin)@along>-.22)
    base=(x-origin)@np.column_stack([across,normal,along])*.109
    wrist=np.linalg.norm(j('hand')-origin)*.109
    base[:,0]-=.009*np.clip((base[:,2]-wrist)/.06,0,1)
    base[:,1]-=h*.018*np.clip((base[:,2]-wrist)/.098,0,1)
    # Round off the elbow where the two moving cuts overlap.
    base[:,:2]*=np.minimum(1,.032/np.maximum(.001,np.linalg.norm(base[:,:2],axis=1)))[:,None]*np.clip((.10-base[:,2:3])/.04,0,1)+np.clip((base[:,2:3]-.06)/.04,0,1)
    base[:,:2]*=np.clip((base[:,2:3]+.023)/.026,.12,1)
    base[:,2]=np.maximum(-.023,base[:,2])
    base[:,:2]*=.92
    # Relaxed fingers. Shift the wrist to the forearm centre line.
    base[:,0]-=.018*np.clip((base[:,2]-wrist)/.14,0,1)
    pack('hand'+side.upper(),base,skin(u),t)
# The opaque tights follow the lower limbs. Keep the shoes separate.
for side,h in [('l',1),('r',-1)]:
    for name,a,b in [('thigh','upper-leg','knee'),('shin','knee','ankle')]:
        origin=joint(side+'-'+a);end=joint(side+'-'+b)
        along=unit(end-origin);dist=np.linalg.norm(end-origin)
        normal=unit(np.cross(along,[0,0,1]))
        x,u,t=part(lambda q:q[0]*h>.08 and -.33<(q-origin)@along<dist+.19 and q[1]<-.02 and q[0]*h<2.36)
        base=(x-origin)@np.column_stack([np.cross(normal,along),normal,along])*.111
        base[:,2]*=(.417 if name=='thigh' else .395)/(.111*dist)
        z=base[:,2]
        if name=='thigh':
            base[:,0]-=np.clip(z/.19,0,1)*np.clip((.417-z)/.17,0,1)*.019
            base[:,:2]*=np.clip((z[:,None]+.042)/.079,.08,1)*.79
            base[:,2]=np.maximum(z,-.043)
            taper=np.clip((.455-z)/.039,.05,1)
            base[:,:2]*=taper[:,None]
        else:
            base[:,:2]*=.8
            base[:,1]+=h*.009*np.clip(z/.12,0,1)
            base[:,:2]*=np.clip((z[:,None]+.043)/.046,.04,1)
            base[:,2]=np.clip(z,-.043,.408)
            base[:,0]=np.minimum(base[:,0],.021+np.clip(.383-z,0,1))
            base[:,:2]*=(1-.36*np.clip((z[:,None]-.365)/.04,0,1))
        color=np.tile([234,232,233],(len(x),1))
        pack(name+side.upper(),base,color,t)

dest=Path('source/student_data.js')
dest.write_text('// MakeHuman HM08, CC0. Regenerate with tools/fit_student.py.\nexport default '+json.dumps(out,separators=(',',':'))+'\n',encoding='utf8')
