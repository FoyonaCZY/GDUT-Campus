"""Shared human-scale elements. Front-local coordinates are visitor right,
out from the wall, and elevation. Structural and trim meshes are separate.
"""
import hashlib
from architecture import *
from textures import materials,folder,font
from PIL import Image,ImageDraw

SOUTH=(1.,0.);NORTH=(-1.,0.);EAST=(0.,-1.);WEST=(0.,1.)
INK='374346';STEEL='a4afaf';IVORY='e3dfd5';TEAL='39696b'
TRIM_LAYER='14 门窗细节'

def prepare():
    if 'entry_plaster' in materials:return
    from west_quarter import finishes
    from pathlib import Path
    import json
    lit=json.loads((Path(__file__).parent/'west_street.json').read_bytes())['shades']
    for title in lit:materials[title]=dict(name=title,rough=.573)
    finishes()
    materials['entry_plaster']=dict(name='门廊细面砖',tex='entry_plaster.jpg',rough=.763)
    materials['shop_glass']=dict(name='沿街清玻璃',double=True,rough=.128,metal=.14,opacity=.173)
    materials['extrusion']=dict(name='拉丝铝型材',rough=.365,metal=.593)
    materials['ceramic']=dict(name='釉面砖与搪瓷',rough=.281,metal=.017)
    materials['counter']=dict(name='展示柜玻璃',tex='retail.jpg',rough=.246,metal=.123)
    materials['display']=dict(name='橱窗灯箱',tex='display.jpg',rough=.273)
    # A small shared atlas of original price-card shapes, drinks and dry goods.
    rng=random.Random(5624)
    w=1024;h=512
    stock=Image.new('RGB',(w,h),'#534c40')
    d=ImageDraw.Draw(stock)
    palette=['#ede3b8','#d1a047','#bf5548','#35605f','#87ab60','#e3c9b2','#5e8398','#ad7450','#ddd8c5']
    for row in range(5):
        y=96*row+11
        for i in range(48):
            x=i*22; hh=rng.randrange(39,79);ink=rng.choice(palette)
            w1=rng.randint(15,20);dy=y+76-hh
            d.rounded_rectangle((x,dy,x+w1,y+81),radius=3,fill=ink)
            if (i//5)%2==0:d.rectangle((x+4,dy-4,x+w1-5,dy+2),fill='#d9d1bb')
            d.rectangle((x+2,dy+11,x+w1-2,dy+24),fill='#eadfc6')
            d.line((x+4,dy+14,x+w1-4,dy+14),'#6d5a47',2)
            d.line((x+4,dy+18,x+w1-6,dy+18),'#a0886e')
            d.line((x+2,dy+7,x+2,y+54),'#e4d1a8')
        d.rectangle((0,y+81,w,y+88),'#cfcec7')
        for t in range(13):
            v=t*81
            d.rectangle((v,y+81,v+28,y+87),'#f6e2ad')
            d.rectangle((v+1,y+81,v+8,y+86),'#b75238')
    stock.save(folder/'retail.jpg',quality=92)
    card=Image.new('RGB',(1024,512),'#ded9bd')
    d=ImageDraw.Draw(card)
    for i in range(4):
        x=i*256
        bg=['#344f51','#904433','#e0cba3','#6b8b7d'][i]
        d.rectangle((x,0,x+255,511),bg)
        fg='#fff5d6' if i!=2 else '#634928'
        d.rectangle((x+18,24,x+193,39),fg)
        d.line((x+16,63,x+232,63),fg,2)
        for n in range(2):
            cx=x+85+77*n
            d.ellipse((cx-46,255,cx+45,282),'#5a483b')
            d.polygon([(cx-45,111+n*29),(cx+44,111+n*29),(cx+32,267),(cx-33,267)],fill=rng.choice(['#c79552','#f5ddac','#c37c53']))
            d.rounded_rectangle((cx-46,101+n*29,cx+46,114+n*29),radius=6,fill='#f6e8cb')
            d.ellipse((cx-20,161+n*14,cx+20,203+n*14),'#792e24')
            d.line((cx-5,110+n*32,cx+11,83+n*16),fg,5)
        for j in range(6):
            v=314+j*24
            d.rectangle((x+26,v,x+rng.randrange(105,164),v+6),fg)
            d.rectangle((x+192,v,x+228,v+6),fg)
        d.line((x+20,489,x+232,489),fg,3)
    card.save(folder/'display.jpg',quality=90)
    # Scaled porcelain joints and mineral streaks towards the foot of the wall.
    a=np.full((512,512,3),(221.,217.,203.),np.float32)
    a[::24,:,:]*=.677;a[:,::48,:]*=.686
    noise=np.random.default_rng(616).normal(0.,4.,(512,512,1))
    a*=np.minimum(1.,.857+np.arange(512,0,-1)[:,None,None]*.0027)
    import surface_finish
    surface_finish.bind('entry_plaster',materials['entry_plaster'])
    Image.fromarray(surface_finish.masonry('entry_plaster',a+noise)).save(folder/'entry_plaster.jpg',quality=93)

class Front:
    def __init__(self,body,trim,x,y,right=SOUTH,floor=.16):
        self.m=body;self.d=trim
        self.x=x;self.y=y;self.h=floor
        self.r=right;self.n=(-right[1],right[0]);self.angle=atan2(right[1],right[0])
    def p(self,u,v):
        return (self.x+self.r[0]*u+self.n[0]*v,self.y+self.r[1]*u+self.n[1]*v)
    def point(self,u,v,z):
        return (*self.p(u,v),self.h+z)
    def block(self,u,v,z,w,d,h,c,solid=False,mat='base',rotation=0.):
        (self.m if solid else self.d).box(*self.p(u,v),self.h+z,w,d,h,c,angle=self.angle+rotation,mat=mat)
    def fit(self,part,u,v,z,rotation=0.,scale=1.,height=None):
        self.d.fitting(part,*self.point(u,v,z),self.angle+rotation,scale,height)
    def rod(self,a,b,r,c,n=6):
        self.d.rod(self.point(*a),self.point(*b),r,c,n)
    def poster(self,u,v,z,w,h,key,col='ffffff',repeat=1.,start=0.):
        self.d.wall(self.p(u+w*.5,v),self.p(u-w*.5,v),self.h+z,h,col,key,-repeat,1,start+repeat,0)
    def pane(self,u,v,z,w,h,solid=True):
        # One thin uninterrupted sheet, with its reflective edge held in the frame.
        mesh=self.m if solid else self.d
        mesh.wall(self.p(u+w*.5,v),self.p(u-w*.5,v),self.h+z,h,'9bb9be','shop_glass')
    def letters(self,text,u,v,z,w,h,col='fcf7e9',raised=False,kai=False):
        tag='face'+hashlib.sha1((text+str(kai)).encode('utf8')).hexdigest()[:13]
        for dep,tone in ([(v-.028,'4a4943'),(v,col)] if raised else [(v,col)]):
            sign(self.d,tag,text,*self.p(u,dep),self.h+z,w,h,(-self.r[0],-self.r[1]),tone,kai=kai)
    def glow(self,u,v,z,w,d,h,warm=True):
        self.block(u,v,z,w,d,h,'ffe6ad' if warm else 'e3f9ff',mat='west_amber' if warm else 'west_strip')
    def lintel(self,u,v,z,w,h,c,tag,color='fff9da',height=None,depth=.162,offset=0.):
        self.block(u,v,z,w,depth,h,c,True)
        for sy in (z+.021,z+h-.037):
            self.block(u,v+depth/2+.011,sy,w+.004,.044,.032,tint(c,.734))
        fh=height or .654*h
        self.letters(tag,u+offset,v+depth/2+.054,z+(h-fh)/2,min(w-.384,fh*len(tag)*.981),fh,color,True)
    def slab(self,u,v,z,w,d,c='c6bfb3',thick=.115):
        self.block(u,v,z-thick,w,d,thick,c,True)
        for sx in seq(u-w*.5,u+w*.5,max(1,round(w/.78))):
            self.block(sx,v,z+.001,.008,d,.007,'8e897d')
    def door(self,u,v,z,w,h,open_gate=True,frame='596262'):
        # Hinges and sliding leaves are fixed, with full-height clear passage
        # between the two leaves when an entrance is modelled as open.
        leaf=w*.492
        for s in (-1,1):
            self.block(u+s*w*.5,v,z,.088,.132,h+.082,frame,True)
            shift=(leaf*.5+.83*leaf if open_gate else leaf*.5)
            sx=u+s*shift
            self.block(sx,v-.067,z+.076,leaf-.063,.072,h-.113,'6d7a7b' if open_gate else '3a4549',True)
            self.poster(sx,v-.022,z+.185,leaf-.102,h-.291,'glazing','8ea7ad',.088,.088 if s>0 else 0.)
            for k in (-1,1):self.block(sx+k*(leaf*.5-.027),v+.015,z+.068,.047,.062,h-.09,frame)
            for zz,r in ((z+.097,.121),(z+h-.078,.087),(z+h*.807,.043)):
                self.block(sx,v+.004,zz,leaf-.013,.074,r,frame)
            self.block(sx,v+.019,z+.938,leaf-.032,.03,.059,'b74a3d')
            px=sx-s*(leaf*.5-.139)
            self.rod((px,v+.127,z+.71),(px,v+.127,z+1.624),.024,'d3cabc',8)
            for zz in (.75,1.55):
                self.rod((px,v+.024,z+zz),(px,v+.127,z+zz),.021,'bcbfc0')
        self.block(u,v,z+h,w+.171,.156,.095,frame,True)
        self.block(u,v,z+.009,w+.113,.176,.042,'8b8c80',True)
        self.block(u,v+.37,z+.004,w+.208,.58,.028,'55585a')
        for j in range(7):self.block(u,v+.143+j*.074,z+.029,w+.084,.023,.008,'434346')
    def info(self,u,v,z,w,h,accent='41818a',tone='edeada'):
        self.block(u,v,z,w,.068,h,accent)
        self.block(u,v+.041,z+.037,w-.078,.022,h*.762,tone)
        for j in range(6):
            self.block(u-.037*(j%3),v+.056,z+.115+j*h*.098,w*(.726-.073*(j%3)),.018,.026,'747c7b')
        self.block(u-w*.123,v+.041,z+h*.836,w*.608,.034,.068,'e6e0ba')
    def grille(self,u,v,z,w,h,c='a6b0ac',solid=False):
        self.block(u,v,z,w,.097,h,'404947',solid)
        self.poster(u,v+.052,z+.01,w-.046,h-.042,'west_louvre',c,max(.5,w/2.3))
        for s in (-1,1):self.block(u+s*(w/2-.036),v+.079,z,.07,.055,h,c)
    def fixture(self,u,v,z,warm=False):
        x,y,h=self.point(u,v,z)
        self.m.meta.setdefault('soffit',[]).append([round(x,3),round(h,3),round(y,3),'warm' if warm else 'cool'])
    def canopy(self,u,v,z,w,d,edge='b0b1a7',warm=False):
        for x in ([u] if w<7.1 else [u-w*.245,u+w*.245]):
            self.fixture(x,max(.928,v+.15),z-.356,warm)
        self.block(u,v,z,w,d,.147,edge,True)
        for j in seq(u-w/2+.26,u+w/2-.26,max(1,round(w/1.2))):
            self.block(j,v,z-.034,.039,d-.036,.064,tint(edge,.655))
        for j in seq(u-w/2+.77,u+w/2-.77,max(1,round(w/2.6))):
            self.block(j,v,z-.064,.353,.272,.058,'737673')
            self.glow(j,v,z-.08,.261,.201,.032,warm)
    def planter(self,u,v,z=0.,size=1.):
        from canopy import sprays
        x,y=self.p(u,v)
        self.m.pole(x,y,self.h+z,.22*size,.427*size,'81654c',12,.286*size)
        self.d.pole(x,y,self.h+z+.398*size,.304*size,.068*size,'b89a76',12)
        sprays(self.d,(x,y,self.h+z+.659*size),(.438*size,.384*size,.561*size),'577742',random.Random(round(x*130+y*42)),7)


def shop_clearance(cad):
    # The party walls of these surveyed bays take the place of the generic
    # pier grid. Keep service cores, utility stacks and plinths off the doors.
    box0={
        111:(-571.09,-422.32,-492.4,-417.08),
        73:(300.17,-328.6,325.84,-324.54),
        72:(-4.06,-344.84,1.09,-327.08),
        87:(-662.99,-422.51,-601.34,-417.53)
    }.get(cad)
    return rect(*box0) if box0 else None
