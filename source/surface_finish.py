"""Physical surface maps for the model's drawn facades and ceramic tiles.

Height, occlusion and room lighting are generated from the same mullion
coordinates as the diffuse texture. There are no photographs or door numbers
in the maps. Lit rooms follow an illustrative, deterministic evening pattern.
"""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageFilter

FOLDER=Path('data/textures')
WINDOWS=('office','dorm','glazing')
SCALES={'office':.46,'dorm':.39,'glazing':.274,'clad':.481,
        'west_tile':.51,'west_brick':.568,'entry_plaster':.368}

def bind(key,mat):
    mat.update(finish=key,rough=.98,normal=SCALES[key],metal=1. if key in WINDOWS else 0.)
    if key in WINDOWS:mat['light']=key+'_lamps.jpg'

def field(seed,h,w,nx,ny):
    """Bicubic noise with a seamless edge at every integer UV boundary."""
    g=seed.normal(size=(ny,nx)).astype('f4')
    padded=Image.fromarray(np.pad(g,2,mode='wrap'))
    return np.float32(padded.resize((w,h),Image.Resampling.BICUBIC,box=(2,2,nx+2,ny+2)))

def write(key,kind,arr,q=93):
    im=Image.fromarray(np.clip(arr,0,255).astype('u1'))
    im.save(FOLDER/(key+'_'+kind+'.jpg'),quality=q,optimize=True,subsampling=0)

def maps(key,height,ambient,rough,metal):
    # +U follows X, +V points down in the authored rasters. Sampling with
    # opposite taps produces the signed normal in the tangent frame of each face.
    x=np.roll(height,1,axis=1)-np.roll(height,-1,axis=1)
    y=np.roll(height,1,axis=0)-np.roll(height,-1,axis=0)
    v=np.dstack([x,y,np.ones_like(x)])
    v/=np.linalg.norm(v,axis=-1,keepdims=True)
    write(key,'relief',(1.+v)*127.5,97)
    write(key,'orm',np.dstack([ambient,rough,metal]),94)

def windows(key,albedo,panes):
    """The reveal remains dark at night, even beside a bright classroom."""
    rng=np.random.default_rng(5078+WINDOWS.index(key))
    src=np.float32(albedo)
    h,w=src.shape[:2]
    lit=np.zeros_like(src)
    material=np.zeros((h,w),dtype='f4')
    relief=field(rng,h,w,173,77)*.023
    spec=np.full((h,w),187.,dtype='f4')
    ang=field(rng,h,w,7,4)
    band=field(rng,h,w,98,5)
    grime=field(rng,h,w,271,29)
    y,x=np.mgrid[:h,:w].astype('f4')
    # Broken sky and warm ground tints are subordinate to the live reflection.
    reflection=ang*4.1+field(rng,h,w,19,11)*1.31
    transfer=np.zeros_like(src)
    offices=key=='office'
    dorm=key=='dorm'
    group={}
    for a,b,c,d,col,row in panes:
        # Dorm doors have an enamel kick panel. No light should bleed through it.
        if dorm and a%384<80:
            d=min(d,186)
        if c-a<8 or d-b<9:continue
        region=np.s_[b+4:d-4,a+3:c-3]
        local=x[region];v=y[region]
        if local.size==0:continue
        if dorm:room=(a//384,0)
        elif offices:room=(col//4,0)
        else:room=(col//3,row//3)
        if room not in group:
            idx=room[0]+4*room[1]
            on=((idx+2)%4 in (1,2)) if dorm else idx%4 in (0,1,3) if offices else idx in (1,3,4,6)
            warmth=(.62+rng.uniform(-.096,.09) if dorm else .93+rng.uniform(-.069,.063))
            color=np.array([1.,warmth**.42,warmth] if warmth<.894 else
                           [.944*warmth,1.,.987],dtype='f4')
            group[room]=(on,color,float(rng.uniform(.79,1.06)))
        on,color,level=group[room]
        dx=np.minimum(local-a,c-local)
        dy=np.minimum(v-b,d-v)
        # Less reflection and a soft occlusion gradient beneath the lintel.
        shade=(.63+.37*np.clip((v-b-2.)/18.,0.,1.))*(.78+.22*np.clip((dx-1.)/12.,0.,1.))
        reflect=reflection[region]+band[region]*1.216
        al=src[region]
        curtain=np.clip((al.mean(axis=2)-103.0)/21.,0.,1.)
        al*=((.973+.058*level)*shade+.088)[:,:,None]
        al+=np.dstack([reflect*.76,reflect,reflect*1.15])
        edges=np.minimum(dx,dy)
        spec[region]=51.+7.46*ang[region]+16.*np.exp(-edges/8.)+curtain*9.
        material[region]=48.+12.*shade
        relief[region]=-.655+np.clip(edges-3.,0.,8.)*.012
        # A narrow sunlit edge along reveal and frame returns.
        for part in (np.s_[b:b+4,a:c],np.s_[b:d,a:a+3]):
            relief[part]=.467
            spec[part]=117.
            material[part]=92.
        ambient=(39. if offices else 27. if dorm else 21.)
        if on:
            ambient+=(118 if offices else 116 if dorm else 81)*level
        # Ceiling, soffit, table silhouettes and transom strips. The same
        # source appears across neighbouring panes instead of a grid of lamps.
        hh=(v-b)/(d-b)
        top=row%3==0 if not dorm else row==0
        wall=ambient*(.967-.281*hh+.049*ang[region])
        if top and on:
            cutoff=.214+.121*np.sin((local%384)/384*math.pi)
            wall*=np.where(hh<cutoff,1.131,.863)
            strip=(abs(hh-cutoff-.088)<.065)&((local%151)>26)&((local%151)<123)
            wall[strip]=246.
        if row%3==2 and not dorm:
            wall*=np.where(hh>.551+.066*np.sin(local*.037),.412,1.)
            wall[(local%144<54)&(hh>.347)]*=.386
        if dorm and row==1:
            wall*=np.where(hh>.733,.32,.92)
        wall*=shade*(1.-.368*curtain)
        lit[region]=wall[:,:,None]*color[None,None,:]
        al+=lit[region]*.112
        # Deep interior falloff near the edge of the window.
        transfer[region]=((1.-curtain)*np.exp(-np.maximum(dx-1,0)/6.)*7.)[:,:,None]
    seam=16*np.clip(np.abs(np.roll(relief,1,axis=1)-relief),0.,1.)
    ambient=250.-seam-10.*np.clip(grime,0.,2.)*np.exp(-(y%384)/86.)
    maps(key,relief,ambient,spec,material)
    write(key,'lamps',lit,96)
    return np.clip(src-transfer,0,255).astype('u1')

def masonry(key,albedo):
    """Scale minor imperfections by fabrication process, keep grout continuous."""
    rgb=np.float32(albedo)
    h,w=rgb.shape[:2]
    rng=np.random.default_rng(10783+list(SCALES).index(key))
    broad=field(rng,h,w,11,9)
    fine=rng.normal(size=(h,w)).astype('f4')
    med=field(rng,h,w,79,93)
    tile=key=='west_tile'
    vertical=key in ('clad','entry_plaster')
    y,x=np.mgrid[:h,:w].astype('f4')
    if key=='entry_plaster':
        joints=(x%48<1)|(y%24<1)
    elif key=='clad':
        joints=(x%128>=126)|(y%76.8>=74.7)
    else:
        width=64 if tile else 128
        xx=x if tile else x+((y//64)%2)*64.
        joints=(xx%width<2)|(xx%width>=width-1)|(y%64<2)|(y%64>=63)
    mask=joints.astype('f4')
    blur=np.float32(Image.fromarray((mask*255).astype('u1')).filter(ImageFilter.GaussianBlur(1.22)))/255.
    streak=field(rng,h,w,111,5)*np.exp(-y/139.) if vertical else 0.
    weather=broad*2.677+med*1.526+fine*2.116-streak*5.161-blur*6.71
    # Chipping around the grout, polished centres, and variable wetness in
    # the ceramic walk under the canteen. Vertical joints stay much drier.
    height=-mask*.714-blur*.511+(med*.04+fine*.041)*(.73+blur)
    rough=(104 if tile else 178 if vertical else 165)+mask*73.+blur*21.+broad*11.+med*7.3+fine*6.8
    maps(key,height,249.-mask*41.-blur*18.,rough,np.zeros_like(fine))
    if rgb.ndim==3:weather=weather[:,:,None]
    return np.clip(rgb+weather,0,255).astype('u1')


def library_panels(albedo):
    """Panel-scale changes of reflection angle in the library sunscreen."""
    rng=np.random.default_rng(329188)
    a=np.asarray(albedo,dtype='f4')
    h,w=a.shape[:2]
    y,x=np.mgrid[:h,:w].astype('f4')
    u=(x%128)/127.;v=(y%128)/127.
    edge=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))
    change=rng.normal(0.,1.,(h//128,w//128,3))[y.astype(int)//128,x.astype(int)//128]
    tint=field(rng,h,w,7,3)*3.65+change[:,:,2]*3.219
    angle=(field(rng,h,w,5,4)*.007+change[:,:,0]*.021)
    waviness=(np.sin(u*math.pi)*np.sin(v*math.pi))
    depth=waviness*(1.14+change[:,:,1]*.46)+(u-.5)*angle*23.
    depth=np.where(edge<.018,-.346,depth*.561).astype('f4')
    grime=np.clip(field(rng,h,w,232,12),-.3,2.1)*np.exp(-v*6.)
    rough=57.+grime*18.+np.clip(change[:,:,1]*8.,-15,15)
    maps('screen',depth,249.-np.where(edge<.024,32.,0.),
         np.where(edge<.026,139.,rough),np.where(edge<.026,55.,113.+change[:,:,0]*6.))
    # Leave broad changes of colour to the live environment reflection.
    a=a*.288+np.float32([33.,48.,65.])+tint[:,:,None]-5.12*grime[:,:,None]
    a[edge<.011]*=.535
    a[(y.astype('i4')%5)==0]*=.865
    return a
