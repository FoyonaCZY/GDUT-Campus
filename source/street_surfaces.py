"""Close-range surface maps for the west arcade. No video pixels are shipped."""
import numpy as np
from PIL import Image,ImageDraw
from textures import materials,folder,font
from surface_finish import field,maps,write

PORCELAIN='arcade_panel'
STONE='salt_granite'
STOCK='shelf_stock'

def register(key,name,strength):
    materials[key]=dict(name=name,tex=key+'_base.jpg',rough=.985,finish=key,normal=strength)

def joint(q,pitch):
    r=(q+.5)%pitch
    return np.minimum(r,pitch-r)

def panels():
    # The full wall height has five courses of rectangular tile. The bottom
    # runs into the drainage channel. UV seams meet at real grout lines.
    register(PORCELAIN,'西六浅灰大面砖',.43)
    w,h=1920,480
    rng=np.random.default_rng(803)
    y,x=np.indices((h,w),dtype=np.float32)
    jx=joint(x,w//10);jy=joint(y,h//5)
    dist=np.minimum(jx,jy)
    grout=np.clip(1.32-dist,0,1)
    bevel=np.exp(-.48*dist)
    stripes=field(rng,h,w,175,3)
    fog=field(rng,h,w,17,8)
    noise=rng.normal(0,1,(h,w)).astype('f')
    grain=field(rng,h,w,53,12)
    panels=rng.uniform(-3.,3.,(5,10)).astype('f')[y.astype(int)//96,x.astype(int)//192]
    exposed=(np.exp(-y/24)+np.exp((y-h)/38))
    trail=np.maximum(0,stripes-.64)*np.exp(-y/193)
    dirty=exposed*(8+2.1*grain)+np.clip(fog-1.,0,1.4)*4.+trail*7.2
    # Discontinuous adhesive residue and small chips. Avoid repeating logos.
    residue=np.zeros((h,w),'f')
    for i in range(16):
        x0=int(rng.integers(0,w-87));y0=int(rng.integers(13,h-92))
        dx=rng.integers(12,74);dy=rng.integers(11,81)
        for a,b in ((0,0),(dx-3,0),(0,dy-2)):
            residue[y0+b:y0+dy,x0+a:x0+a+3]=1.
        residue[y0:y0+3,x0:x0+dx]=1.
    residue*=np.clip(.41+grain*.36+noise*.21,0,1)
    value=panels+noise*1.84+grain*.93+fog*1.54-32*grout-9*bevel-13*residue
    base=np.array([206,211,215],dtype='f')+value[:,:,None]-dirty[:,:,None]*[.81,1.,1.22]
    write(PORCELAIN,'base',base,96)
    bump=1.17-1.5*grout-.88*bevel+.013*noise+panels*.028+residue*.064
    maps(PORCELAIN,bump,251-25*grout-bevel*11-exposed*18,
         98+5.1*noise+4.2*grain+grout*91+bevel*43+dirty*2+residue*61,np.zeros_like(x))

def paving():
    # Fine aggregate, imperfect edges and old shoe marks on grey stone.
    register(STONE,'商街芝麻灰花岗岩',.565)
    rng=np.random.default_rng(44713)
    w=1536
    y,x=np.indices((w,w),dtype=np.float32)
    wave=field(rng,w,w,24,24)
    pits=field(rng,w,w,443,443)
    clouds=field(rng,w,w,9,9)
    scatter=rng.standard_normal(x.shape,dtype=np.float32)
    veins=field(rng,w,w,119,96)
    d=np.minimum(joint(x,256),joint(y,256))
    groove=np.clip(1.94-d-pits*.25,0.,1.)
    lip=np.exp(-.61*d)
    dirt=np.exp(-d/13)*np.clip(.76+wave*.21+veins*.11,.08,1.4)
    chips=np.maximum(0.,-pits-.86)*24.+np.maximum(0.,-scatter-1.05)*21.
    marks=field(rng,w,w,5,7)
    water=np.clip((marks-.47)*.58+veins*.059,0.,1.)
    stone=rng.normal(0,4.,(6,6)).astype('f')[y.astype(int)//256,x.astype(int)//256]
    v=169+stone+10.9*scatter+wave*2.3+8*pits+clouds*3.5-chips-46*groove-11*lip-15*dirt-water*12.
    write(STONE,'base',np.stack([v+2.1*veins,v-1.,v-4.-2.2*veins],axis=2),95)
    maps(STONE,.14*pits+.105*scatter+.017*veins-.92*groove-.45*lip-.007*chips,
         249-55*groove-17*lip-7*dirt,141+10*pits+6.5*scatter+39*dirt+42*groove-43*water,np.zeros_like(x))

def wrappers():
    # A single atlas covers cans, fruit packs and frozen desserts. The rack
    # geometry stays independent of text resolution and product placement.
    materials[STOCK]=dict(name='饮品及冷柜包装',tex=STOCK+'.jpg',rough=.337,metal=.036)
    im=Image.new('RGB',(1024,512))
    draw=ImageDraw.Draw(im)
    rng=np.random.default_rng(81023)
    tones=['267a4d','b72935','1f6287','daa537','973329','a66696','3d6b99','79a697',
           'd5842c','64643c','6f9cc1','ab5c42','da915b','436c57','935737','674b89']
    words=['鲜橙','草莓','牛奶','芒果','红茶','葡萄','苏打','薄荷',
           '柠檬','乌龙','冰泉','咖啡','蜜桃','椰香','可可','蓝莓']
    for i,c in enumerate(tones):
        u=(i%8)*128;v=(i//8)*256
        draw.rectangle((u,v,u+127,v+255),fill='#'+c)
        draw.rectangle((u,v+156,u+127,v+244),fill='#f3eadd')
        draw.polygon([(u,v+141),(u+127,v+118),(u+127,v+168),(u,v+161)],'#e5d6a8')
        for j in range(9):
            px=u+int(rng.integers(5,121));py=v+int(rng.integers(70,126))
            draw.ellipse((px-2,py-3,px+2,py+3),outline='#e7d8be',width=1)
        draw.ellipse((u+33,v+105,u+97,v+169),fill='#f8efde',outline='#dec28b',width=2)
        draw.ellipse((u+38,v+110,u+92,v+164),fill='#'+tones[(i+7)%16])
        draw.pieslice((u+46,v+114,u+87,v+158),40,158,fill='#ffc96f')
        draw.text((u+64,v+47),words[i],font=font(39),anchor='mm',fill='#fff6db')
        draw.text((u+64,v+85),'果 茶' if i%3 else '冷 藏',font=font(17),anchor='mm',fill='#fffefd')
        draw.text((u+64,v+191),('轻甜','清爽','冰凉','醇香')[i%4],font=font(24),anchor='mm',fill='#'+c)
        for j in range(11):
            px=u+11+j*4
            draw.line((px,v+211,px,v+232),fill='#514c4b',width=1+j%3)
        draw.text((u+90,v+223),str(250+50*(i%4)),font=font(16),anchor='mm',fill='#514d4e')
        for border in (9,238):
            draw.line((u+7,v+border,u+120,v+border),fill='#e2b974',width=2)
    im.save(folder/(STOCK+'.jpg'),quality=96,subsampling=0)

def prepare():
    if PORCELAIN in materials:return
    folder.mkdir(parents=True,exist_ok=True)
    panels();paving();wrappers()
