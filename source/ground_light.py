"""Bake contact light on ground in plan space, independently of sun direction.

A shared 1.5 texel/metre texture models canopy and structural sky occlusion.
World-aligned second UVs allow each original PBR tile to stay at full detail.
"""
from math import hypot
import io
import numpy as np
from PIL import Image,ImageDraw,ImageFilter

WIDTH,HEIGHT=2304.,1728.
SCALE=1.5
SIZE=(int(WIDTH*SCALE),int(HEIGHT*SCALE))
GROUND={'road','lawn','walk','brick','plaza','asphalt','grass','pavers','stone','concrete'}

def coords(vertices, template):
    uv=np.empty((len(vertices),2),dtype='f4')
    uv[:,0]=vertices[:,0]/WIDTH+.5
    uv[:,1]=vertices[:,2]/HEIGHT+.5
    # Tiles higher than grade do not inherit the shadow of the floor below.
    uv[(vertices[:,1]>1.72)|(vertices[:,1]<-1.2)]=(.008,.008)
    if template:uv[:]=(.008,.008)
    np.clip(uv,.001,.999,out=uv)
    return uv

def pixel(x,y):
    return round((x+WIDTH*.5)*SCALE),round((y+HEIGHT*.5)*SCALE)

def make(scene):
    from layout import built,parts,water,plantbeds
    blocks=Image.new('L',SIZE,0)
    draw=ImageDraw.Draw(blocks)
    for g in built:
        for pg in parts(g):
            draw.polygon([pixel(*pt)for pt in pg.exterior.coords],fill=233)
            for ring in pg.interiors:draw.polygon([pixel(*pt)for pt in ring.coords],fill=0)
    shadow=np.float32(blocks.filter(ImageFilter.GaussianBlur(8.6)))*.275
    shadow+=np.float32(blocks.filter(ImageFilter.GaussianBlur(1.82)))*.243
    mask=Image.new('L',SIZE,0)
    draw=ImageDraw.Draw(mask)
    for pg in list(parts(water))+[p for b in plantbeds for p in parts(b)]:
        draw.line([pixel(*pt)for pt in pg.exterior.coords],fill=123,width=3,joint='curve')
    shadow+=np.float32(mask.filter(ImageFilter.GaussianBlur(2.44)))*.33
    # Stampless soft contact profiles. Falloff remains continuous in overlapping shade.
    profiles={}
    def stamp(x,y,radius,strength,shape=1.):
        k=max(2,round(radius*SCALE))
        idx=(k,shape)
        if idx not in profiles:
            v=np.arange(-k,k+1,dtype=np.float32)/k
            s=np.maximum(0,1-v[None,:]**2-(v[:,None]/shape)**2)
            profiles[idx]=s*s
        u,v=pixel(x,y)
        if k<=u<SIZE[0]-k and k<=v<SIZE[1]-k:
            shadow[v-k:v+k+1,u-k:u+k+1]+=profiles[idx]*strength
    for node in scene.g['nodes']:
        if 'translation' not in node:continue
        x,z,y=node['translation'];name=node['name'];s=node.get('scale',[1])[0]
        if name in ('常绿乔木','花木','棕榈'):
            palm=name=='棕榈'
            r=s*(3.6 if palm else 6.15 if name=='常绿乔木' else 4.8)
            stamp(x,y,r*1.4,33 if palm else 51)
            stamp(x,y,r*.81,44 if palm else 56)
            stamp(x,y,1.34,116)
        elif name=='灌木':
            stamp(x,y,s*1.58,94)
        elif name=='单车':
            stamp(x,y,1.23,49)
        elif name=='停车':
            stamp(x,y,3.1,137)
        elif name in ('路灯','景观灯','分类垃圾箱') or '长椅' in name:
            stamp(x,y,1.24,86)
    # Broad low contrast variation prevents visible repetitions at aerial scales.
    rng=np.random.default_rng(3571)
    factor=np.ones(shadow.shape,dtype='f4')
    for f,k in [(51,.095),(147,.074),(492,.042),(1354,.021)]:
        a=Image.fromarray(rng.uniform(-1,1,(round(f*.75),f)).astype('f4'))
        factor+=np.asarray(a.resize(SIZE,Image.Resampling.BICUBIC))*k
    gain=np.clip((229.-174.*(1.-np.exp(-shadow/159.)))*factor,49,255).astype('u1')
    gain[:52,:52]=255
    out=io.BytesIO()
    Image.fromarray(gain).convert('RGB').save(out,'JPEG',quality=90,subsampling=2,optimize=True)
    tex=scene.add('images',dict(name='Campus_Ambient',bufferView=scene.view(out.getvalue()),mimeType='image/jpeg'))
    key=scene.add('textures',dict(source=tex,sampler=0))
    applied=0
    for name,mid in scene.mats.items():
        if name not in GROUND:continue
        scene.g['materials'][mid]['occlusionTexture']=dict(index=key,texCoord=1,strength=.96)
        applied+=1
    print('Contact map',SIZE,applied,'surfaces',len(out.getvalue()),'bytes')
