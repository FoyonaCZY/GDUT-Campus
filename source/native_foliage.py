"""Geometry and texture processing of the engine-only plant assets.

Coordinates are already in glTF Y-up metres. Keep the modelled branching,
texture islands and leaf curvature. Repeated instances share one prototype.
"""
import io
from PIL import Image
from pbr import basis

import numpy as np
import json
class Asset:
    """Read the local, digest-checked Poly Haven exports used for planting."""
    def __init__(self,folder,name):
        self.root=folder/name;self.name=name
        self.g=json.loads((self.root/(name+'_2k.gltf')).read_bytes())
        self.blob=(self.root/self.g['buffers'][0]['uri']).read_bytes()
    def acc(self,i):
        a=self.g['accessors'][i]
        v=self.g['bufferViews'][a['bufferView']]
        dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        width={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4}[a['type']]
        stride=v.get('byteStride',np.dtype(dtype).itemsize*width)
        return np.ndarray((a['count'],width),dtype,buffer=self.blob,
            offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(stride,np.dtype(dtype).itemsize))
    def section(self,i,mesh=0):
        p=self.g['meshes'][mesh]['primitives'][i]
        attrs=p['attributes']
        xyz=self.acc(attrs['POSITION'])
        uv=self.acc(attrs['TEXCOORD_0'])
        normals=self.acc(attrs['NORMAL'])
        ix=self.acc(p['indices']).reshape(-1,3)
        slot=self.g['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']
        tr=slot.get('extensions',{}).get('KHR_texture_transform')
        if tr:
            uv=uv*np.float32(tr['scale'])+np.float32(tr['offset'])
        return xyz,normals,uv,ix

def unit(v):
    lengths=np.linalg.norm(v,axis=-1,keepdims=True)
    return np.divide(v,np.maximum(lengths,1.e-12))

def compact(triangles,*arrays):
    ids,flat=np.unique(triangles.ravel(),return_inverse=True)
    return tuple(v[ids] for v in arrays)+(flat.reshape(-1,3).astype('u4'),)

def thin_wood(data,cell):
    """Locally collapse sub-centimetre edges, retaining UV seams."""
    xyz,n,uv,ix=data
    if not cell:return data
    step=np.floor((xyz-xyz.min(0))/cell).astype('i8')
    key=(step[:,0]*65536+step[:,1])*65536+step[:,2]
    # A texture discontinuity stays split. A normal on the back of a
    # branch must never be welded to one on the front.
    key=key*16+np.floor(uv[:,0]*3).astype('i8')%16
    key=key*8+(n>=0).astype('i8')@np.array([1,2,4])
    _,first,back=np.unique(key,return_index=True,return_inverse=True)
    faces=back[ix].astype('u4')
    faces=faces[(faces[:,0]!=faces[:,1])&(faces[:,1]!=faces[:,2])&(faces[:,0]!=faces[:,2])]
    return compact(faces,xyz[first],n[first],uv[first])

def clusters(count,ix):
    # Connected components on the original edge graph, not a random subset
    # of triangles. Keep or omit a complete petiole/leaf surface at once.
    parent=np.arange(count,dtype='i4')
    while True:
        head=parent[ix]
        lo=head.min(1)
        changed=False
        for col in range(3):
            high=head[:,col];select=high>lo
            if select.any():
                changed=True
                np.minimum.at(parent,high[select],lo[select])
        if not changed:break
        while True:
            roots=parent[parent]
            if np.array_equal(parent,roots):break
            parent=roots
    ids,inv=np.unique(parent,return_inverse=True)
    return inv,len(ids)

def thin_leaves(data,ratio,spread,seed):
    xyz,n,uv,ix=data
    rng=np.random.default_rng(seed)
    if ratio>=.999:return data
    ids,count=clusters(len(xyz),ix)
    keep=rng.random(count)<ratio
    totals=np.bincount(ids)
    centre=np.stack([np.bincount(ids,weights=q)/totals for q in xyz.T],1).astype('f4')
    offsets=xyz-centre[ids]
    # Preserve projected area at distance without expanding the trunk or
    # adding flat crossed planes. This is still the curved source geometry.
    extent=np.sqrt(np.bincount(ids,weights=(offsets**2).sum(1))/totals)
    scale=1.+(spread-1.)*np.clip(1.6-extent*2.,0.,1.)
    xyz=xyz+offsets*(scale[ids,None].astype('f4')-1.)
    return compact(ix[keep[ids[ix[:,0]]]],xyz,n,uv)

def image_source(asset,slot):
    tex=asset.g['textures'][slot['index']]
    return asset.root/asset.g['images'][tex['source']]['uri']

def alpha_mask(asset):
    with Image.open(asset.root/'textures'/(asset.name+'_alpha.png')) as im:
        data=np.asarray(im)
        if data.ndim==3:data=data[:,:,0]
        return np.uint8(data/257 if data.dtype==np.uint16 else data)

class Nursery:
    def __init__(self,sc):
        self.sc=sc;self.refs={};self.mat_cache={}
    def texture(self,asset,path,mask,kind):
        key=(str(path),mask)
        if key in self.refs:return self.refs[key]
        mime='image/jpeg'
        if mask:
            # The upstream glTF export points to RGB JPEGs. Its separate
            # coverage channel is packed into glTF alpha during this build.
            with Image.open(path) as img:
                rgba=img.convert('RGBA')
                a=Image.fromarray(alpha_mask(asset))
                if a.size!=img.size:a=a.resize(img.size,Image.Resampling.LANCZOS)
                rgba.putalpha(a)
                dst=io.BytesIO()
                rgba.save(dst,format='PNG',compress_level=3)
                raw=dst.getvalue()
            mime='image/png'
        else:raw=path.read_bytes()
        name='UE_'+asset.name+'_'+str(len(self.refs))+'_'+kind
        img=self.sc.add('images',dict(bufferView=self.sc.view(raw),mimeType=mime,name=name))
        index=self.sc.add('textures',{'source':img,'sampler':0})
        self.refs[key]=index
        return index
    def finish(self,asset,index,leaves):
        key=(asset.name,index,leaves)
        if key in self.mat_cache:return self.mat_cache[key]
        row=asset.g['materials'][index]
        pbr=row['pbrMetallicRoughness']
        def slot(src,part,mask=False):
            return {'index':self.texture(asset,image_source(asset,src),mask,part)}
        area=slot(pbr['metallicRoughnessTexture'],'arm')
        metallic=dict(metallicFactor=0.,roughnessFactor=.881 if leaves else .962,
                      baseColorTexture=slot(pbr['baseColorTexture'],'diff',leaves),
                      metallicRoughnessTexture=area)
        name=('实景枝叶' if leaves else '实景木质')+'_'+row['name']
        info=dict(name=name,doubleSided=leaves,pbrMetallicRoughness=metallic,
                  normalTexture=dict(**slot(row['normalTexture'],'n'),scale=.543 if leaves else .818),
                  occlusionTexture=dict(**area,strength=.75))
        if leaves:info.update(alphaMode='MASK',alphaCutoff=.42)
        idx=self.sc.add('materials',info)
        self.mat_cache[key]=idx
        return idx
    def pack(self,parts,name,source):
        sc=self.sc
        prims=[];nt=0
        for arrays,mat,shade in parts:
            p,n,uv,ix=arrays
            p=np.ascontiguousarray(p,'f4');uv=np.ascontiguousarray(uv,'f4')
            ix=ix.astype('u2' if len(p)<65536 else 'u4')
            a,b,c=ix.T
            cross=np.cross(p[b]-p[a],p[c]-p[a])
            ix=ix[(cross**2).sum(1)>1.e-16]
            if not len(ix):continue
            sc.ntri+=len(ix);nt+=len(ix)
            col=np.ones((len(p),4),'u1')*255
            col[:,:3]=np.clip(shade*255,0,255).astype('u1')
            normal,tan=basis(p,uv,ix)
            length=np.linalg.norm(n,axis=1)>1.e-6
            normal[length]=unit(n[length])
            # Non-uniform height adjustments need re-orthogonalisation.
            tangent=tan[:,:3];tangent-=(tangent*normal).sum(1,keepdims=True)*normal
            short=np.linalg.norm(tangent,axis=1)<1.e-6
            if short.any():
                q=normal[short]
                tangent[short]=np.cross(q,np.eye(3)[np.argmin(np.abs(q),axis=1)])
            tan[:,:3]=unit(tangent)
            indices=sc.acc(ix.ravel(),5123 if ix.dtype.itemsize==2 else 5125,'SCALAR')
            attrs={'POSITION':sc.acc(p,5126,min=p.min(0).tolist(),max=p.max(0).tolist()),
                   'NORMAL':sc.acc(normal,5126),'TANGENT':sc.acc(tan,5126,'VEC4'),
                   'TEXCOORD_0':sc.acc(uv,5126,'VEC2'),'COLOR_0':sc.acc(col,5121,'VEC4',normalized=True)}
            prims.append(dict(attributes=attrs,material=mat,indices=indices))
        if not prims:raise ValueError('Missing plant geometry: '+name)
        print('Native',source,name,nt,'triangles',flush=True)
        return sc.add('meshes',dict(name=name,primitives=prims))

# Source prototypes vary in age and native units. The model uses their
# branching and foliage as visual approximations, not a tree census.
CULTIVARS={
    'jacaranda_tree':('大冠乔木',1,2,.473,.651,.214,1.756,.129,.051),
    'tree_small_02':('小叶乔木',2,1,2.047,2.282,.277,1.523,.031,.008),
    'island_tree_02':('斜干乔木',0,1,1.543,1.987,.363,1.387,.041,.009)
}

def tree(nursery,root,name):
    title,trunk,leaf,s,h,ratio,spread,thin,bark=CULTIVARS[name]
    a=Asset(root,name)
    raw=a.section(trunk)[0]
    low=raw[:,1]<np.percentile(raw[:,1],4.)
    centre=np.zeros(3,'f4')
    centre[[0,2]]=np.median(raw[low],axis=0)[[0,2]]
    result=[]
    for i in (trunk,3-trunk-leaf,leaf):
        foliated=i==leaf
        data=a.section(i)
        if foliated:data=thin_leaves(data,ratio,spread,17691+trunk)
        else:data=thin_wood(data,bark if i==trunk else thin)
        p,n,uv,ix=data
        scale=np.float32([s,h,s])
        pos=(p-centre)*scale
        normal=unit(n/scale)
        if name=='jacaranda_tree':
            # Preserve head clearance beneath the broad branches.
            orig=pos[:,1].copy()
            pos[:,1]=np.interp(orig,[-1.,0.,1.62,8.,14.],[-.68,0.,3.43,8.59,13.68])
            normal[:,1]*=np.where(orig<1.62,.48,1.182)
            normal=unit(normal)
        if foliated:
            radiance=unit(pos-np.array([0.,pos[:,1].mean()*.88,0.],'f4'))
            normal=unit(normal*.79+radiance*.29+np.float32([0.,.16,0.]))
            shade=np.clip(.652+normal[:,1:2]*.126+pos[:,1:2]/pos[:,1].max()*.235,.45,1.)
            shade=shade*np.float32([.918,.976,.887])
        else:shade=np.ones(3,'f4')*.893
        mat=nursery.finish(a,a.g['meshes'][0]['primitives'][i]['material'],foliated)
        part=((pos,normal,uv,ix),mat,shade)
        if not foliated:result.append(part)
        else:crown=part
    # Only the woody mesh participates in blocking. Alpha-tested branches
    # cannot obstruct a corridor or prevent walking through the shade.
    return (nursery.pack(result,title+' · 干枝',name),nursery.pack([crown],title+' · 树冠',name))

def shrub(nursery,root,index=0):
    a=Asset(root,'searsia_lucida')
    parts=[]
    for i in range(3):
        p,n,uv,ix=a.section(i,index)
        p=p*np.float32([.76,.503,.769])
        n=unit(n/np.float32([.76,.503,.769]))
        material=nursery.finish(a,i,i>0)
        parts.append(((p,n,uv,ix),material,np.float32([.826,.932,.809])))
    return nursery.pack(parts,'绿篱 · '+str(index),a.name)

def bundle(parts):
    blocks=[];offset=0
    for p,n,uv,ix in parts:
        blocks.append((p,n,uv,ix.astype('u4')+offset))
        offset+=len(p)
    return tuple(np.concatenate(t,axis=0) for t in zip(*blocks))

def grass_strip(nursery,root):
    a=Asset(root,'grass_bermuda_01')
    material=nursery.finish(a,0,True)
    rng=np.random.default_rng(24901)
    parts=[];tones=[]
    for j in range(136):
        index=rng.integers(3,len(a.g['meshes']))
        xyz,n,uv,ix=a.section(0,index)
        theta=rng.uniform(0.,6.283185)
        sn=np.sin(theta);cs=np.cos(theta)
        r=np.float32([[cs,0.,sn],[0.,1.,0.],[-sn,0.,cs]])
        n=unit(n@r+np.float32([0,.62,0]))
        p=xyz@r*rng.uniform(.804,1.45)
        p+=np.float32([rng.uniform(-.587,.581),-.007,rng.uniform(-.253,.257)])
        tones.append(np.tile([.785,.927,.744],(len(p),1))*rng.uniform(.735,1.03))
        parts.append((p,n,uv,ix))
    return nursery.pack([(bundle(parts),material,np.vstack(tones))],'草坪 · 混生叶丛',a.name)

def fan(nursery,root):
    a=Asset(root,'shrub_04')
    p,n,uv,ix=a.section(0)
    mat=nursery.finish(a,0,True)
    xyz=(p-np.float32([-.271,0.,0.]))*np.float32([1.27,1.42,1.238])
    return nursery.pack([((xyz,n,uv,ix),mat,np.float32([.841,.919,.797]))],
                         '路边 · 低灌木',a.name)
