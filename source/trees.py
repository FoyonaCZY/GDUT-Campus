"""Tree canopy generator. Geometry remains instanced in both exported formats."""
from geometry import *
from textures import folder,materials
from PIL import Image,ImageDraw
import random
def leaf_texture():
    materials['sprig']={'name':'小叶榕枝叶','double':True,'cut':True,'tex':'broadleaf.png','rough':.88}
    if (folder/'broadleaf.png').exists():return
    r=random.Random(1547)
    im=Image.new('RGBA',(1024,1024),(162,179,149,0))
    d=ImageDraw.Draw(im)
    def leaf(x,y,a,factor):
        l=r.uniform(10,24)*factor
        w=r.uniform(.18,.33)*l
        x1,y1=x+l*cos(a),y+l*sin(a)
        def p(t,u):return x1+l*t*cos(a)-w*u*sin(a),y1+l*t*sin(a)+w*u*cos(a)
        v=r.randint(129,244)
        d.polygon([p(-1,0),p(-.69,-.65),p(-.23,-1),p(.26,-.83),p(1,0)],(v,int(v*.99),int(v*.91),255))
        v=min(255,v+19)
        d.polygon([p(-1,0),p(-.75,.53),p(-.24,.91),p(.39,.72),p(1,0)],(v,v,int(v*.89),255))
        d.line((p(-1,0),p(.79,0)),(v,v,v,255),width=1)
    def twig(x,y,t,dist,level):
        xx=x+dist*cos(t);yy=y+dist*sin(t)
        if max(abs(xx-512),abs(yy-512))>455:return
        d.line((x,y,xx,yy),fill=(112,121,93,255),width=level+1)
        if level<=1:
            for j in range(7):
                u,v=at((x,y),(xx,yy),.09+j*.14)
                leaf(u,v,t+(-1)**j*r.uniform(.56,1.41),r.uniform(.68,1.37))
        if level>0:
            for a in [-1,1,0]:
                twig(xx,yy,t+a*r.uniform(.36,1.1)+r.uniform(-.23,.23),dist*r.uniform(.53,.85),level-1)
    # Short inner shoots and a few longer, lopsided runs break up plant outlines.
    for j in range(16):
        t=j*2.4
        twig(502,520,t,r.uniform(67,174),3)
    for j in range(45):
        t=j*2.4+r.uniform(-.91,.91)
        x,y=508+cos(t)*r.uniform(-111,210),511+sin(t)*r.uniform(-143,218)
        twig(x,y,t+r.uniform(-1.94,2.87),r.uniform(27,109),r.choice([1,2]))
    for j in range(16):
        t=j*2.4
        twig(482+128*cos(t),506+120*sin(t),t+pi,r.uniform(46,76),1)
    im.save(folder/'broadleaf.png',optimize=True)

def cloud(m,o,d,c,rng,n=13):
    x,y,z=o;w,b,h=d
    # Interpenetrating clusters with upper and lower planes, avoiding solid angular cores.
    angle=rng.uniform(0,6.28)
    for i in range(n):
        t=i*2.4+angle
        p=rng.uniform(-1.46,1.46)
        a=i*2.4+angle+.7
        elevation=rng.uniform(-1.21,1.07)
        radius=rng.uniform(.16,.69)
        if i<4:radius=.19
        cx=x+w*cos(t)*cos(p)*radius;cy=y+b*sin(t)*cos(p)*radius;cz=z+h*sin(p)*radius
        size=rng.uniform(.68,1.04)
        dx,dy=-sin(a),cos(a)
        ps=[(cx+w*(dx*A-cos(a)*sin(elevation)*B)*size,cy+b*(dy*A-sin(a)*sin(elevation)*B)*size,cz+h*cos(elevation)*B*size)for A,B in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        color=tint(c,rng.uniform(1.07,1.52)+.15*sin(p))
        m.tile(ps,color,'sprig')

def crown(sc,idx,col,height,spread):
    rng=random.Random(221+idx)
    m=Mesh('09 绿化','乔木原型'+str(idx))
    m.column(0,0,-.21,.44,1.22,'stem',.66,10)
    m.column(0,0,.99,.294,height*.47,'stem',.53,9)
    roots=random.Random(800+idx)
    for i in range(6):
        t=1.048*i+roots.uniform(-.32,.32)
        e=roots.uniform(.49,1.02)
        q=(.366*cos(t),.37*sin(t),.205)
        m.rod((.222*cos(t),.22*sin(t),roots.uniform(.36,.71)),q,.105,'574834',6,.116)
        m.rod(q,(cos(t+.04)*e,sin(t+.04)*e,-.07),.116,'564332',6,.043)
    for i in range(9):
        t=i*2.4+rng.uniform(-.44,.44)
        z=height*(.57+i*.038)
        u=spread*(.6-i*.038)
        trunk=(0,0,height*(.235+i*.037))
        mid=(.61*u*cos(t-.28),.61*u*sin(t-.28),z*.78)
        top=(u*cos(t),u*sin(t),z)
        m.rod(trunk,mid,.159,'635041',5,.11)
        m.rod(mid,top,.11,'705c49',4,.05)
        for a in [-1,1]:
            v=t+a*rng.uniform(.55,1.55)
            L=rng.uniform(.19,.4)*spread
            p=(top[0]+L*cos(v),top[1]+L*sin(v),top[2]+rng.uniform(-1.25,.78))
            m.rod(at(mid,top,.58),p,.068,'695846',4,.029)
            r=spread*rng.uniform(.33,.52)
            cloud(m,p,(r,r*.99,height*rng.uniform(.138,.216)),tint(col,.86+i*.033),rng,8)
    cloud(m,(0,0,.64*height),(.59*spread,.59*spread,height*.29),col,rng,11)
    return sc.finish(m,True)
def palm(sc,idx):
    rng=random.Random(255+idx)
    m=Mesh('09 绿化','棕榈原型'+str(idx))
    m.column(0,0,-.12,.312,9.01,'stem',.52,12)
    for j in range(20):m.pole(0,0,.4+j*.401,.312-.007*j,.042,'6d6758',9)
    m.pole(0,0,8.2,.28,1.2,'665632',8)
    for i in range(20):
        t=i*2.4
        length=rng.uniform(3.05,4.72)
        slope=(i/20)*4.33-1.59
        c=rng.choice(['59813c','618342','7b963e','4e722d','748840','496839'])
        def p(u,v=0):
            w=.66*(max(0,sin(u*pi))**.65)*v
            return (u*length*cos(t)-w*sin(t),u*length*sin(t)+w*cos(t),9.32+u*slope+1.28*sin(pi*u)-abs(v)*.38)
        for j in range(5):
            m.rod(p(j/5),p((j+1)/5),.081-j*.014,'73854e',4)
        for j in range(34):
            u=j/34
            for k in [-1,1]:
                m.face([p(u),p(u+.031),p(min(u+.109,1),k*rng.uniform(.8,1.12)),p(min(u+.094,1),k*.94)],tint(c,rng.uniform(.81,1.26)),'leaves')
    return sc.finish(m,True)

def nursery(sc):
    leaf_texture()
    species={}
    for idx,(c,h,w) in enumerate([
        ('51743e',11.1,5.2),('486940',12,5.4),('60843e',10.4,4.2),('416e4c',13.6,5.1),
        ('537935',9.1,4.1),('638647',11.4,5.7),('788c42',9.65,4.51),('4d693b',12.15,5.9),
        ('d998a0',8.1,4.02),('cd7787',7.6,3.9),('ddba43',8.4,3.57),('85a039',9.4,3.7)]):
        species[idx]=crown(sc,idx,c,h,w)
    species['palm']=palm(sc,1)
    for i,color in enumerate(['749648','608039','91a850','a54859']):
        m=Mesh('09 绿化','灌木原型'+str(i))
        cloud(m,(0,0,.47),(1.28,1.22,.79),color,random.Random(47+i))
        species['bush'+str(i)]=sc.finish(m,True)
    return species
