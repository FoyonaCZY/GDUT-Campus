"""Small mesh compiler. Drawing coordinates are east, south, elevation in metres.
The GLB writer performs the single handedness switch to right-handed Y-up.
"""
from math import sin,cos,pi,hypot,atan2,sqrt,ceil
from collections import defaultdict
from functools import lru_cache
from array import array
from pathlib import Path
import json,struct
import numpy as np
import mapbox_earcut
from shapely.geometry import Polygon,Point,LineString,box as rect,shape
from shapely.geometry.polygon import orient
from shapely.ops import unary_union as union
from shapely import set_precision,make_valid,affinity
from textures import materials
from pbr import sets,basis
import ground_light

def parts(g):
    if g.is_empty:return
    if g.geom_type=='Polygon':
        if g.area>.0001:yield g
    elif hasattr(g,'geoms'):
        for part in g.geoms:yield from parts(part)
def clean(g,step=.02):
    if g.is_empty:return Polygon()
    if not g.is_valid:g=make_valid(g).buffer(0)
    return set_precision(g,step).simplify(.01)
def dil(g,d):return g.buffer(d,join_style=2,mitre_limit=2)
def disk(x,y,r,n=24):return Point(x,y).buffer(r,quad_segs=n)
def frame(a,w):return a.difference(dil(a,-w))
def seq(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def path(points,w,rounded=True):
    return LineString(points).buffer(w/2,join_style=1 if rounded else 2,cap_style=2,quad_segs=6)
def perp(a,b):
    x,y=b[0]-a[0],b[1]-a[1]
    l=max(.0001,hypot(x,y))
    return y/l,-x/l
def at(a,b,t):return tuple(u+(v-u)*t for u,v in zip(a,b))
def offset(a,v,d):return a[0]+v[0]*d,a[1]+v[1]*d
def edges(poly):
    for p in parts(poly):
        p=orient(p,1)
        for r in [p.exterior,*p.interiors]:
            pts=list(r.coords)
            for a,b in zip(pts,pts[1:]):
                l=hypot(b[0]-a[0],b[1]-a[1])
                if l>.005:yield a,b,l,perp(a,b)
def tint(c,f):
    if isinstance(c,str):c=bytes.fromhex(c)
    return tuple(min(255,max(0,int(x*f))) for x in c[:3])
@lru_cache(12000)
def linear(c):
    if isinstance(c,str):c=bytes.fromhex(c)
    return bytes([min(255,round(255*((v/255+.055)/1.055)**2.4)) for v in c[:3]]+[255])

class Batch:
    def __init__(self):
        self.verts=array('f')
        self.uv=array('f')
        self.colors=bytearray()
        self.tris=array('I')
    def add(self,ps,ix,color,uv):
        k=len(self.verts)//3
        self.verts.extend(v for p in ps for v in (p[0],p[2],p[1]))
        self.colors.extend(linear(color)*len(ps))
        self.tris.extend(k+i for i in ix)
        if uv is not None:self.uv.extend(v for p in uv for v in p)

class Mesh:
    def __init__(self,layer,name,**meta):
        self.layer=layer
        self.name=name
        self.meta=meta
        self.batches=defaultdict(Batch)
        self.fittings=[]
    def fitting(self,part,x,y,z,angle=0.,scale=1.,height=None):
        # Tiny repeating parts keep a true local pivot. They share a prototype
        # in all viewers and never add a box collider across an open passage.
        self.fittings.append((part,x,y,z,angle,scale,height))
    def face(self,ps,col,mat="base",uv=None):
        if mat in materials and materials[mat].get('tex') and not uv:
            uv=[(p[0]/8,-p[1]/8) for p in ps]
        self.batches[mat].add(ps,(0,1,2,0,2,3) if len(ps)==4 else (0,1,2),col,uv)
    def tile(self,ps,col,mat,u=1,v=1,du=0,dv=0):
        self.face(ps,col,mat,[(du,dv+v),(du+u,dv+v),(du+u,dv),(du,dv)])
    def poly(self,g,z,c,mat="base",scale=8,flip=False):
        for pg in parts(g):
            pts=[];ends=[]
            for ring in [pg.exterior,*pg.interiors]:
                pts.extend(list(ring.coords)[:-1]);ends.append(len(pts))
            ix=mapbox_earcut.triangulate_float64(np.asarray(pts),np.array(ends,dtype=np.uint32)).tolist()
            if flip:ix.reverse()
            if not ix:continue
            uv=[(x/scale,y/scale) for x,y in pts] if materials[mat].get("tex") else None
            self.batches[mat].add([(x,y,z(x,y) if callable(z) else z) for x,y in pts],ix,c,uv)
    def wall(self,a,b,z,h,c,mat="base",u=1,v=1,du=0,dv=0):
        if h<=0:return
        ps=[(*a,z),(*b,z),(*b,z+h),(*a,z+h)]
        if materials[mat].get("tex"):self.tile(ps,c,mat,u,v,du,dv)
        else:self.face(ps,c,mat)
    def surface(self,g,z,key,tone=None):
        label,stem,s,strength,c=sets[key]
        self.poly(g,z,tone or c,key,s)
    def prism(self,g,z,h,c,roof=None,mat="base",bottom=False,scale=6):
        if g.is_empty or h<=0:return
        for a,b,d,n in edges(g):self.wall(a,b,z,h,c,mat,d/scale,h/scale)
        if roof!=False:self.poly(g,z+h,roof or c)
        if bottom:self.poly(g,z,c,flip=True)
    def box(self,x,y,z,w,d,h,c,roof=None,angle=0,mat="base"):
        if min(w,d,h)<=0:return
        a=cos(angle)*w*.5;b=sin(angle)*w*.5
        e=-sin(angle)*d*.5;f=cos(angle)*d*.5
        p=[(x-a-e,y-b-f),(x+a-e,y+b-f),(x+a+e,y+b+f),(x-a+e,y-b+f)]
        v=[(*a,z) for a in p]+[(*a,z+h) for a in p]
        if roof is None:
            self.batches[mat].add(v,(0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7),c,None)
        else:
            for i in range(4):self.wall(p[i-1],p[i],z,h,c)
            self.face(v[4:],roof)
            self.face(v[3::-1],c)
    def beam(self,a,b,z,w,h,col,extra=0):
        x,y=at(a,b,.5)[:2]
        self.box(x,y,z,hypot(b[0]-a[0],b[1]-a[1])+extra,w,h,col,angle=atan2(b[1]-a[1],b[0]-a[0]))
    def pole(self,x,y,z,r,h,c,n=10,r2=None):
        self.rod((x,y,z),(x,y,z+h),r,c,n,r2)
    def column(self,x,y,z,r,h,key='stucco',taper=1.0,n=14):
        s=sets[key][2]
        for i in range(n):
            a=2*pi*i/n;b=2*pi*(i+1)/n
            points=[(x+r*cos(t)*k,y+r*sin(t)*k,z+l) for t,k,l in [(a,1,0),(b,1,0),(b,taper,h),(a,taper,h)]]
            self.tile(points,'ffffff',key,u=max(1,round(2*pi*r/s))/n,v=h/s,du=max(1,round(2*pi*r/s))*i/n)
        self.poly(disk(x,y,r*taper,n//4),z+h,'b3ab99')
    def rod(self,a,b,r,c,n=6,r2=None):
        if r2 is None:r2=r
        x,y,z=(b[i]-a[i] for i in range(3))
        l=sqrt(x*x+y*y+z*z)
        if l<.001:return
        d=hypot(x,y)
        u=(-y/d,x/d,0) if d>.00001 else (1,0,0)
        v=(-z*u[1]/l,z*u[0]/l,(x*u[1]-y*u[0])/l)
        ps=[]
        for o,rad in [(a,r),(b,r2)]:
            for i in range(n):
                t=2*pi*i/n
                ps.append(tuple(o[k]+rad*(cos(t)*u[k]+sin(t)*v[k]) for k in range(3)))
        ix=[]
        for i in range(n):
            j=(i+1)%n
            ix.extend((i,j,j+n,i,j+n,i+n))
            if 0<i<n-1:ix.extend((0,i+1,i,n,n+i,n+i+1))
        self.batches["base"].add(ps,ix,c,None)
    def stroke(self,pts,z,w,c,closed=False):
        if closed:pts=[*pts,pts[0]]
        for a,b in zip(pts,pts[1:]):
            n=perp(a,b)
            self.face([(*offset(a,n,w/2),z),(*offset(b,n,w/2),z),(*offset(b,n,-w/2),z),(*offset(a,n,-w/2),z)],c)
    def arc(self,x,y,z,r,w,c,t=0,end=2*pi,n=48):
        self.stroke([(x+r*cos(a),y+r*sin(a)) for a in seq(t,end,n)],z,w,c)

class Scene:
    def __init__(self):
        self.meshes=[]
        self.placements=[]
        self.landmarks=[]
        self.data=bytearray()
        self.g={'asset':{'version':'2.0','generator':'GDUT Campus | metres | source/geometry.py'},
            'scene':0,'scenes':[{'name':'大学城校区','nodes':[]}],'nodes':[],'materials':[],'meshes':[],
            'accessors':[],'bufferViews':[],'images':[],'textures':[],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}]}
        self.groups={};self.mats={};self.lighting={};self.fitting_library={}
        self.ntri=0
    def add(self,key,obj):
        self.g[key].append(obj)
        return len(self.g[key])-1
    def view(self,raw,**kw):
        while len(self.data)%4:self.data.append(0)
        v=self.add("bufferViews",dict(buffer=0,byteOffset=len(self.data),byteLength=len(raw),**kw))
        self.data.extend(raw)
        return v
    def acc(self,v,k,typ='VEC3',**kw):
        return self.add('accessors',dict(bufferView=self.view(v.tobytes(),target=34963 if typ=='SCALAR' else 34962),componentType=k,count=len(v),type=typ,**kw))
    def material(self,key):
        if key in self.mats:return self.mats[key]
        m=materials[key]
        pbr={'metallicFactor':m.get('metal',0),'roughnessFactor':m.get('rough',.89)}
        info={'name':m.get('name',key),'doubleSided':m.get('double',False),'pbrMetallicRoughness':pbr}
        if m.get('tex'):
            file=Path('data/textures')/m['tex']
            img=self.add('images',dict(bufferView=self.view(file.read_bytes()),mimeType="image/png" if file.suffix=='.png' else "image/jpeg",name=key))
            pbr["baseColorTexture"]={'index':self.add('textures',{'source':img,'sampler':0})}
        if m.get('pbr') or m.get('finish'):
            def texture(name):
                if m.get('finish'):
                    name='orm' if name=='arm' else 'relief'
                    f=Path('data/textures')/(m['finish']+'_'+name+'.jpg')
                else:
                    f=Path('data/pbr')/(m['pbr']+'_'+name+'.jpg')
                im=self.add('images',dict(bufferView=self.view(f.read_bytes()),mimeType="image/jpeg",name=key+'_'+name))
                return self.add('textures',{'source':im,'sampler':0})
            arm=texture('arm')
            pbr['metallicRoughnessTexture']={'index':arm}
            info['occlusionTexture']={'index':arm,'strength':.85}
            info['normalTexture']={'index':texture('normal'),'scale':m['normal']}
        if m.get('light'):
            file=Path('data/textures')/m['light']
            if file not in self.lighting:
                img=self.add('images',dict(bufferView=self.view(file.read_bytes()),mimeType='image/jpeg',name=file.stem))
                self.lighting[file]=self.add('textures',{'source':img,'sampler':0})
            info['emissiveTexture']={'index':self.lighting[file]}
            info['emissiveFactor']=[0.,0.,0.]
        if 'opacity' in m:
            info['alphaMode']='BLEND'
            pbr['baseColorFactor']=[1.,1.,1.,m['opacity']]
        if m.get('cut'):
            info.update(alphaMode='MASK',alphaCutoff=.42)
        self.mats[key]=self.add('materials',info)
        return self.mats[key]
    def node(self,layer,name,**attrs):
        if layer not in self.groups:
            g=self.add('nodes',{'name':layer,'children':[]})
            self.g['scenes'][0]['nodes'].append(g)
            self.groups[layer]=g
        k=self.add('nodes',dict(name=name,**attrs))
        self.g['nodes'][self.groups[layer]]['children'].append(k)
    def finish(self,m,template=False):
        for part,*placement in m.fittings:
            if part not in self.fitting_library:
                prop=Mesh('15 近景配件','近景件 · '+part.__name__)
                part(prop)
                self.fitting_library[part]=self.finish(prop,template=True)
            label='近景件 · '+part.__name__+' '+str(len(self.g['nodes']))
            self.place(self.fitting_library[part],'15 近景配件',label,*placement)
        m.fittings.clear()
        if 'shop_glass' in m.batches and not m.layer.startswith(('14 ','16 ')):
            # The glass has its own non-Nanite components and collision sheet.
            # A translucent material must not force the entire building to its fallback mesh.
            glazing=Mesh('16 玻璃隔断',m.name+' · 门口清玻璃')
            glazing.batches['shop_glass']=m.batches.pop('shop_glass')
            self.finish(glazing)
        batches=[a for a in m.batches.values() if a.tris]
        if not batches:return None
        v=[np.frombuffer(b.verts,np.float32).reshape(-1,3) for b in batches]
        low=np.min([p.min(0) for p in v],axis=0)
        high=np.max([p.max(0) for p in v],axis=0)
        centre=(high+low)/2
        centre[1]=low[1]
        if template:centre*=0
        prims=[]
        for key,b in m.batches.items():
            if not b.tris:continue
            pos=np.frombuffer(b.verts,np.float32).reshape(-1,3)-centre
            ix=np.frombuffer(b.tris,np.uint32).reshape(-1,3)[:,::-1]
            e=pos[ix[:,1]]-pos[ix[:,0]]
            f=pos[ix[:,2]]-pos[ix[:,0]]
            cr=np.cross(e,f)
            ix=ix[(cr**2).sum(1)>1e-14]
            if not len(ix):continue
            self.ntri+=len(ix)
            ismall=len(pos)<=65535
            it=self.acc(ix.ravel().astype(np.uint16 if ismall else np.uint32),5123 if ismall else 5125,"SCALAR")
            attrs={'POSITION':self.acc(pos,5126,min=pos.min(0).tolist(),max=pos.max(0).tolist()),
                   'COLOR_0':self.acc(np.frombuffer(b.colors,np.uint8).reshape(-1,4),5121,'VEC4',normalized=True)}
            if b.uv:
                assert len(b.uv)==len(pos)*2,(key,m.name)
                uv=np.frombuffer(b.uv,np.float32).reshape(-1,2)
                if key=='sprig':
                    normals=np.frombuffer(b.leaf_normals,np.float32).reshape(-1,3)
                    assert len(normals)==len(pos)
                    attrs['NORMAL']=self.acc(normals,5126)
                if key in sets or materials[key].get('finish'):
                    normals,tangents=basis(pos,uv,ix)
                    attrs['NORMAL']=self.acc(normals,5126)
                    attrs['TANGENT']=self.acc(tangents,5126,'VEC4')
                attrs['TEXCOORD_0']=self.acc(uv,5126,'VEC2')
                if key in ground_light.GROUND:
                    world=np.frombuffer(b.verts,np.float32).reshape(-1,3)
                    attrs['TEXCOORD_1']=self.acc(ground_light.coords(world,template),5126,'VEC2')
            prims.append(dict(attributes=attrs,indices=it,material=self.material(key)))
        k=self.add('meshes',dict(name=m.name,primitives=prims))
        if not template:
            self.node(m.layer,m.name,mesh=k,translation=centre.tolist(),extras=m.meta)
        m.batches.clear()
        return k
    def place(self,k,group,name,x,y,z=0,angle=0,s=1,h=None):
        if h is None:h=s
        self.node(group,name,mesh=k,translation=[round(x,3),round(z,3),round(y,3)],rotation=[0,-sin(angle/2),0,cos(angle/2)],scale=[s,h,s])
    def poi(self,name,x,y,h,r=170,az=.35,el=.48,cat='教学区',alias=''):
        self.landmarks.append(dict(name=name,x=round(x,2),y=round(y,2),h=round(h,2),r=r,az=az,el=el,cat=cat,alias=alias))
    def save(self,file):
        while len(self.data)%4:self.data.append(0)
        self.g['buffers']=[{'byteLength':len(self.data)}]
        if '12 校外远景' in self.groups:
            self.g['asset']['copyright']='Surroundings: © OpenStreetMap contributors · Overture Maps · Q. Shi et al. / ODbL. See github.com/FoyonaCZY/GDUT-Campus/blob/main/data/NOTICE.md'
        data=json.dumps(self.g,ensure_ascii=False,separators=(',',':')).encode('utf8')
        data+=b' '*(-len(data)%4)
        with open(file,'wb') as f:
            f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(self.data),len(data),b'JSON'))
            f.write(data)
            f.write(struct.pack('<I4s',len(self.data),b'BIN\0'))
            f.write(self.data)
        print(file,len(self.g['meshes']),'meshes',len(self.g['nodes']),'nodes',self.ntri,'unique triangles',round(Path(file).stat().st_size/1e6,1),'MB',flush=True)
