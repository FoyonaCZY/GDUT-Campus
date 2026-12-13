"""Deterministic procedural material library for the 3D model. No photographs embedded."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import random
import surface_finish
folder=Path("data/textures")
materials={
  'base':{'name':'立面与构件'},
  'leaves':{'name':'树冠','double':True},
  'metal':{'name':'金属','metal':.34,'rough':.38},
  'glass':{'name':'幕墙玻璃','rough':.23,'metal':.12},
  'fabric':{'name':'张拉膜与旗帜','double':True},
}
for key,title,rough in [
 ('asphalt','细粒沥青',.92),('grass','草地',.97),('stone','广场花岗岩',.86),('pavers','步道砖',.83),
 ('concrete','混凝土',.89),('copper','金属格栅',.55),('water','湖水',.25),('glazing','玻璃幕墙',.28),
 ('dorm','宿舍窗及空调机',.78),('office','教室窗',.55),('roof','屋面板',.88),('pool','泳池',.29),
 ('screen','图书馆穿孔遮阳屏',.184),('clad','浅石材挂板',.82),('balcony','金属横栏',.52),('net','球场围网',.8),
 ('bark','树皮',.97),('hedge','灌木',.92)]:
    cut=key in ('net','balcony')
    materials[key]={'name':title,'rough':rough,'tex':key+('.png' if cut else '.jpg'),'cut':cut,'double':cut}
for k in (*surface_finish.WINDOWS,'clad'):
    surface_finish.bind(k,materials[k])

def font(size,kai=False):
    from typefaces import choose
    path,index=choose(kai)
    return ImageFont.truetype(path,size,index=index)
def signtext(name,text,vertical=False,kai=False,ink='white',background=None):
    key='sign_'+name
    filename=key+'.png'
    if key not in materials:
        materials[key]=dict(name=text,cut=not background,double=False,tex=filename)
        size=152 if len(text)<10 else 100
        ft=font(size,kai)
        if vertical:
            im=Image.new('RGBA',(size+20,round((size+12)*len(text))),(255,255,255,0) if not background else background)
            d=ImageDraw.Draw(im)
            for k,c in enumerate(text):
                d.text((im.width/2,(k+.5)*(size+12)),c,font=ft,anchor='mm',fill=ink)
        else:
            w=round(ft.getlength(text))+14
            im=Image.new('RGBA',(w,round(size*1.22)),(255,255,255,0) if not background else background)
            ImageDraw.Draw(im).text((w/2,im.height*.45),text,font=ft,anchor='mm',fill=ink)
        im.save(folder/filename,optimize=True)
    return key

def generate():
    folder.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(1213)
    r=random.Random(589)
    def noise(h,w,grids):
        x=np.zeros((h,w),np.float32)
        for n,amp in grids:
            if isinstance(n,int):n=(n,n)
            a=rng.normal(size=n).astype(np.float32)
            t=Image.fromarray(np.pad(a,1,mode='wrap'))
            x+=amp*np.array(t.resize((w,h),Image.Resampling.BICUBIC,box=(1,1,n[1]+1,n[0]+1)))
        return x
    def save(k,im):
        if isinstance(im,np.ndarray):im=Image.fromarray(np.clip(im,0,255).astype('uint8'))
        im.save(folder/materials[k]['tex'],quality=93,subsampling=0,optimize=True)
    def gray(k,mean,grids):
        x=noise(768,768,grids)+mean
        save(k,x)
    gray("concrete",236,[(4,4),(28,4),(220,3),(768,6)])
    gray('asphalt',231,[(3,3),(31,4),(384,10),(768,14)])
    gray('bark',195,[((17,170),25),((2,95),21),(768,17)])
    gray("hedge",218,[(7,12),(28,21),(96,23),(240,18),(768,16)])
    grass=noise(1024,1024,[(5,11),(12,7),(48,10),(160,9),(512,13),(1024,15)])
    save('grass',np.stack([222+grass,232+grass*.76,213+grass*1.04],axis=2))
    gray("water",227,[((9,5),6),((85,19),7),((267,64),7),((455,173),4)])
    gray("pool",225,[(14,7),(45,12),(96,10)])
    for k,nx,ny,joint,variation in [('pavers',16,28,3,16),('stone',12,12,2,10),('roof',8,8,3,8),('clad',6,10,3,6),('copper',12,4,2,3)]:
        w=h=768
        canvas=Image.new("L",(w,h),148)
        d=ImageDraw.Draw(canvas)
        for j in range(ny):
            for i in range(-1,nx):
                x=(i+.5*(j%2) if k=='pavers' else i)*w/nx
                y=j*h/ny
                val=r.randint(232-variation,232+variation)
                d.rectangle((x,y,x+w/nx-joint,y+h/ny-joint),val)
                d.line((x,y,x+w/nx-joint,y),fill=251,width=1)
        if k=='copper':
            for x in range(0,w,8):d.line((x,0,x,h),fill=153,width=2)
        a=np.asarray(canvas)+noise(h,w,[(20,3),(384,4),(768,6)])
        if k=='clad':a=surface_finish.masonry(k,a)
        save(k,a)
    net=Image.new("RGBA",(256,256),(255,255,255,0))
    d=ImageDraw.Draw(net)
    for i in range(0,256,16):
        d.line((0,i,256,i),fill="white",width=2)
        d.line((i,0,i,256),fill="white",width=2)
    save("net",net)
    rail=Image.new("RGBA",(512,128),(255,255,255,0))
    d=ImageDraw.Draw(rail)
    for j in (2,32,62,92,119):
        d.line((0,j,512,j),fill=(255,255,255,255),width=7 if j==2 else 4)
    for i in range(0,512,128):
        d.line((i,0,i,128),fill="white",width=7)
    save('balcony',rail)
    for k in ('office','dorm','glazing','screen'):
        w=1536;h=384 if k in ('office','dorm') else 768
        im=Image.new('RGB',(w,h),'#e4dfd3')
        d=ImageDraw.Draw(im)
        def rec(x,y,X,Y,col):d.rectangle((x,y,X,Y),fill=col)
        panes=[]
        def glass(x,y,X,Y,nx,ny):
            rec(x,y,X,Y,'#243a45')
            for j in range(ny):
                for i in range(nx):
                    x1=int(x+i*(X-x)/nx);y1=int(y+j*(Y-y)/ny)
                    x2=int(x+(i+1)*(X-x)/nx);y2=int(y+(j+1)*(Y-y)/ny)
                    panes.append((x1,y1,x2,y2,i,j))
                    # A related set of panes belongs to the same opening.
                    # Keep the glazing gradient continuous through its transoms.
                    u=(i//3)+5*(j//3)+int(x/384)
                    shade=(u*31+11)%17-9
                    sky=[11,3,-8][j%3]
                    if k=='screen':shade=shade*.73-2;sky*=.27
                    if k=='dorm':shade-=12
                    if k=='office':shade-=7
                    v=int(shade+sky+r.uniform(-3.,3.))
                    base=(64,87,99) if k!='screen' else (88,113,135)
                    col=tuple(max(24,min(148,n+v)) for n in base)
                    darkcol=tuple(int(t*.53)for t in col)
                    rec(x1+2,y1+2,x2-3,y2-3,col)
                    # Deep reveal, a thin top reflection and lower gasket.
                    rec(x1+3,y1+3,x2-3,y1+7,darkcol)
                    rec(x1+3,y2-6,x2-3,y2-3,tuple(int(z*.8)for z in col))
                    rec(x1+1,y1+3,x1+2,y2-2,'#8e999a' if k!='screen' else '#63727c')
                    rec(x1+2,y1+1,x2-2,y1+2,'#849297' if k!='screen' else '#66757b')
                    if k in ('dorm','office','glazing') and (u*37+i//2)%8 in (2,4,7):
                        # Overlapping curtain pleats, interrupted below the transom.
                        start=y1+8 if j%3 else y1+(y2-y1)//2
                        limit=x2-4 if i%3!=1 else x1+(x2-x1)//2
                        for sx in range(x1+6,limit,4):
                            v0=round(136+shade+15*np.sin((sx-x1)*.23)+6*np.sin((sx-x1)*.09))
                            rec(sx,start,min(limit,sx+3),y2-7,(v0-4,v0+4,v0+6))
                    if k=='office' and j==0:
                        rec(x1+3,y2-7,x2-3,y2-2,'#242f33')
                        if i%4==2:rec(x1+8,y2-12,x2-5,y2-8,'#607376')
        if k=='glazing' or k=='screen':
            glass(0,0,w,h,12,6)
            if k=='screen':
                for x in range(0,w,128):
                    rec(x,0,x+2,h,'#344553')
                    for y in range(0,h,256):
                        rec(x+1,y+1,x+126,y+8,'#495a6b')
                for y in range(0,h,5):d.line((0,y,w,y),'#5f7487',1)
        if k=='office':
            glass(0,42,w,293,16,3)
            rec(0,293,w,302,'#989792')
            rec(0,303,w,309,'#f0efe6')
            for i in range(4):
                rec(i*384,0,i*384+16,384,'#cfcabf')
                rec(i*384+16,0,i*384+20,384,'#757772')
        if k=='dorm':
            for i in range(4):
                x=i*384
                glass(x+14,30,x+119,380,1,3)
                glass(x+128,39,x+329,257,3,2)
                rec(x+127,259,x+331,269,'#a6a297')
                rec(x+20,186,x+113,378,r.choice(['#747a79','#88a09e','#6c786e']))
                rec(x+99,200,x+112,207,'#cbccc9')
                rec(x+357,0,x+368,384,'#aba89f')
                rec(x+360,0,x+364,384,'#fefefe')
                rec(x+214,276,x+329,363,'#817c74')
                rec(x+210,273,x+326,353,'#f8f4e9')
                d.ellipse((x+216,277,x+284,345),'#797f7e')
                for m in range(9):d.ellipse((x+216+m*3,277+m*3,x+284-m*3,345-m*3),outline='#e4e2dc',width=1)
                rec(x+293,288,x+317,293,'#93715f')
        a=np.array(im).astype(float)
        a+=noise(h,w,[(13,3),(128,3),(384,2)])[:,:,None]
        # Small tile joints and streaks concentrate below the open gallery.
        if k in ('office','dorm'):
            period=32 if k=='office' else 36
            a[::period,:]*=.96
            a[:,::period]*=.95
            w0=(np.arange(w)/(w-1.0))
            depth=np.cos(w0*2*np.pi*16)**24
            a+=(-10*depth[None,:]*np.exp(-np.arange(h)[:,None]/120.))[:,:,None]
        elif k=='glazing':
            a*=np.tile(np.linspace(.79,1.05,h//2),2)[:,None,None]
        if k in ('office','dorm'):
            a*=np.minimum(1,.57+np.arange(h)/310)[:,None,None]
        if k=='screen':a=surface_finish.library_panels(a)
        if k in surface_finish.WINDOWS:a=surface_finish.windows(k,a,panes)
        save(k,a)
if __name__=="__main__":generate()
