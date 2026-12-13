"""UE import prep for the campus. Split hard edges, add planar UVs for bare
concrete, and emit a texture/slot catalogue independent of Interchange names.
This does not change the source model used by the two earlier viewers.
"""
import numpy as np
import json
from pathlib import Path
from PIL import Image
from pbr import basis

def prepare(gl, data, manifest, root):
    old_acc, old_views = gl['accessors'],gl['bufferViews']
    acc=[];views=[];blob=bytearray()
    def src(idx):
        a=old_acc[idx]
        v=old_views[a['bufferView']]
        n={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1}[a['type']]
        dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(data,dtype=dtype,count=n*a['count'],
                             offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
    def chunk(raw,target=None):
        blob.extend(b'\0'*(-len(blob)%4))
        views.append(dict(buffer=0,byteOffset=len(blob),byteLength=len(raw)))
        if target:views[-1]['target']=target
        blob.extend(raw)
        return len(views)-1
    def add(ar,ty,pos=False,normalized=False):
        ar=np.ascontiguousarray(ar)
        typ={'f':5126,'B':5121,'H':5123,'I':5125,'L':5125}[ar.dtype.char]
        a=dict(bufferView=chunk(ar.tobytes(),34963 if ty=='SCALAR' else 34962),
               componentType=typ,count=len(ar),type=ty)
        if pos:a.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
        if normalized:a['normalized']=True
        acc.append(a)
        return len(acc)-1
    images=root/'Textures'
    images.mkdir(exist_ok=True)
    filenames=[]
    for i,im in enumerate(gl['images']):
        v=old_views[im['bufferView']]
        raw=data[v['byteOffset']:v['byteOffset']+v['byteLength']]
        im['bufferView']=chunk(raw)
        fn='CampusTex_%03d%s'%(i,'.png' if im['mimeType']=='image/png' else '.jpg')
        (images/fn).write_bytes(raw)
        filenames.append(fn)
    (root/'texture-files.json').write_text(json.dumps(filenames+['Lake_Ripple_N.png']),encoding='utf8')
    def texture(texinfo):
        if texinfo is None:return None
        return gl['textures'][texinfo['index']]['source']
    meta=[]
    for k,m in enumerate(gl['materials']):
        pbr=m['pbrMetallicRoughness']
        meta.append(dict(id=k,title=m['name'],mask=m.get('alphaMode')=='MASK',two_sided=bool(m.get('doubleSided')),
            opacity=pbr['baseColorFactor'][3] if m.get('alphaMode')=='BLEND' else None,
            ground_radiance=m.get('emissiveTexture',{}).get('texCoord')==1,
            light=texture(m.get('emissiveTexture')),
            albedo=texture(pbr.get('baseColorTexture')),normal=texture(m.get('normalTexture')),
            orm=texture(pbr.get('metallicRoughnessTexture')),roughness=pbr['roughnessFactor'],
            contact=texture(m['occlusionTexture']) if m.get('occlusionTexture',{}).get('texCoord')==1 else None,
            metal=pbr['metallicFactor']))
    for i,mesh in enumerate(gl['meshes']):
        slots=[]
        for p in mesh['primitives']:
            attrs=p['attributes']
            pos=src(attrs['POSITION'])
            col=src(attrs['COLOR_0'])
            ix=src(p['indices']).astype('u4').reshape(-1,3)
            mat=p['material']
            slots.append(mat)
            uv=src(attrs['TEXCOORD_0']) if 'TEXCOORD_0' in attrs else None
            if 'NORMAL' in attrs:
                normals=src(attrs['NORMAL'])
                if 'TANGENT' in attrs:tangent=src(attrs['TANGENT'])
                else:
                    t=np.cross(normals,[0.,0.,1.])
                    t/=np.maximum(np.linalg.norm(t,axis=1)[:,None],1.e-8)
                    tangent=np.column_stack([t,np.ones(len(t))]).astype('f4')
            else:
                # Vertices of our box geometry are indexed. Do not average across
                # perpendicular faces: the original GLB, too, uses flat shading.
                a,b,c=ix.T
                n=np.cross(pos[b].astype(float)-pos[a],pos[c].astype(float)-pos[a])
                n=n/np.maximum(1e-12,np.linalg.norm(n,axis=1)[:,None])
                if uv is None:
                    axis=np.argmax(abs(n),axis=1)
                    # Index by original vertex + signed dominant axis; one UV frame per face.
                    face_id=axis*2+(n[np.arange(len(n)),axis]>0)
                    key=ix*6+face_id.astype('u4')[:,None]
                    ids,back=np.unique(key,return_inverse=True)
                    orig=ids//6;direction=ids%6
                    pos=pos[orig];col=col[orig]
                    ix=back.reshape(-1,3).astype('u4')
                    ax=direction//2
                    u=np.where(ax==0,pos[:,2],pos[:,0])
                    v=np.where(ax==1,pos[:,2],-pos[:,1])
                    uv=np.column_stack((u*np.where(direction%2==0,1.,-1.),v)).astype('f4')/3.15
                normals,tangent=basis(pos,uv,ix)
                if meta[mat]['title']=='小叶榕枝叶':
                    # Smooth the leaf cards as a single canopy, independent of card orientation.
                    # Normals are bent up and slightly out so dappled shade does not
                    # expose individual billboards in the near field.
                    origin=(pos.max(0)+pos.min(0))*.5
                    n=(pos-origin).astype('f8')
                    n[:,1]+=max(.28,(pos.max(0)[1]-pos.min(0)[1])*.46)
                    n=n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1.e-7)
                    normals=n.astype('f4')
                    t=np.cross(n,[0.,0.,1.])
                    t/=np.maximum(np.linalg.norm(t,axis=1)[:,None],1.e-8)
                    tangent=np.column_stack([t,np.ones(len(n))]).astype('f4')
            p['attributes']={'POSITION':add(pos,'VEC3',pos=True),'NORMAL':add(normals,'VEC3'),
                             'TANGENT':add(tangent,'VEC4'),'TEXCOORD_0':add(uv,'VEC2'),
                             'COLOR_0':add(col,'VEC4',normalized=True)}
            if 'TEXCOORD_1' in attrs:
                p['attributes']['TEXCOORD_1']=add(src(attrs['TEXCOORD_1']),'VEC2')
            p['indices']=add(ix.ravel().astype('u2' if len(pos)<65536 else 'u4'),'SCALAR')
        manifest['meshes'][i]['slots']=slots
    gl['accessors']=acc;gl['bufferViews']=views
    (root/'materials.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
    water_tex(images/'Lake_Ripple_N.png')
    return blob

def water_tex(path):
    # Continuous, tileable normal map. Frequencies are integral over the tile.
    a,b=np.meshgrid(np.arange(1024)*np.pi/512,np.arange(1024)*np.pi/512)
    u=0.;v=0.
    for k,(x,y,amp) in enumerate([(7,17,.004),(12,-4,.002),(5,3,.006),
                                 (3,37,.001),(19,32,.001),(-32,13,.0006),
                                 (-8,71,.00029),(4,-63,.00041),(53,1,.00033)]):
        p=(a*x+b*y)+.6*np.sin(k+a*2+3*b)
        u=u+x*amp*np.cos(p);v=v+y*amp*np.cos(p)
    n=np.stack((u,v,np.ones_like(u)),axis=-1)
    n/=np.linalg.norm(n,axis=2,keepdims=True)
    Image.fromarray(np.rint(127.5*(1.+n)).astype('u1')).save(path)
