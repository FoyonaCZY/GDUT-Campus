"""Shared tree meshes with branching, layered crowns, leaf clusters and arching palm fronds."""
from geometry import *
from textures import folder,materials
from PIL import Image,ImageDraw
import random
def leaf_texture():
    materials['sprig']={'name':'小叶榕枝叶','double':True,'cut':True,'tex':'twigs.png','rough':.94}
    if (folder/'twigs.png').exists():return
    rng=random.Random(244)
    im=Image.new('RGBA',(512,512),(111,117,91,0))
    d=ImageDraw.Draw(im)
    def twig(x,y,t,dist,level):
        xx=x+dist*cos(t);yy=y+dist*sin(t)
        d.line((x,y,xx,yy),fill=(136,125,99,255),width=level+1)
        if level==0:
            for i in range(8):
                u=xx+rng.uniform(-36,36);v=yy+rng.uniform(-32,32)
                p=rng.uniform(.0,pi)
                w=rng.uniform(2,5);h=rng.uniform(4,11)
                val=rng.randint(165,255)
                pts=[(u+w*cos(a)*cos(p)+h*sin(a)*sin(p),v+h*sin(a)*cos(p)-w*cos(a)*sin(p))for a in seq(0,pi*2,8)[:-1]]
                d.polygon(pts,fill=(int(val*.98),val,int(val*.96),255))
            return
        for a in [-1,0,1]:
            twig(xx,yy,t+rng.uniform(.33,.96)*a+rng.uniform(-.19,.19),dist*rng.uniform(.39,.91),level-1)
    for j in range(9):
        twig(255,251,2*pi*j/9,rng.uniform(45,74),4)
    im.save(folder/'twigs.png',optimize=True)

def cloud(m,o,d,c,rng):
    # Crown core, then textured twigs. Each cluster shares the same leaf material.
    x,y,z=o;w,b,h=d
    pts=[]
    for i in range(7):
        t=2*pi*i/7
        r=rng.uniform(.57,.93)
        pts.append((x+w*r*cos(t),y+b*r*sin(t),z+h*rng.uniform(-.21,.26)))
    for i in range(7):
        m.face([pts[i-1],pts[i],(x+.09*w,y-.1*b,z+h*.89)],tint(c,rng.uniform(.79,1.05)),'hedge')
        m.face([pts[i],pts[i-1],(x,y,z-h*.9)],tint(c,rng.uniform(.57,.84)),'hedge')
    for i in range(9):
        t=i*pi*2/9+rng.uniform(-.3,.3)
        p=rng.uniform(-.33,.65)
        if i>=7:p=1.35 if i==7 else -1.1
        cx=x+w*cos(t)*cos(p)*.78;cy=y+b*sin(t)*cos(p)*.78;cz=z+h*sin(p)*.79
        dx,dy=-sin(t),cos(t)
        s=rng.uniform(1.1,1.47)
        ps=[(cx+w*(dx*A-cos(t)*sin(p)*B)*s,cy+b*(dy*A-sin(t)*sin(p)*B)*s,cz+h*cos(p)*B*s)for A,B in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        m.tile(ps,tint(c,rng.uniform(1.17,1.53)),'sprig')

def crown(sc,idx,col,height,spread):
    rng=random.Random(221+idx)
    m=Mesh('09 绿化','乔木原型'+str(idx))
    m.column(0,0,0,.32,height*.54,'stem',.5,8)
    m.pole(0,0,0,.48,.88,'675648',7,.287)
    for i in range(7):
        t=i*2.4+rng.uniform(-.35,.35)
        v=height*(.52+i*.043)
        U=spread*(.71-i*.043)
        p=U*cos(t),U*sin(t),v
        m.rod((0,0,height*(.21+i*.033)),p,.162,'71604e',5,.075)
        for a in [-.69,.67]:
            u=at((0,0,height*.36),p,.74)
            m.rod(u,(p[0]+1.55*cos(t+a),p[1]+1.55*sin(t+a),v+.36),.075,'765f4f',4,.02)
        r=spread*rng.uniform(.49,.68)
        cloud(m,p,(r,r*.95,height*rng.uniform(.186,.24)),tint(col,.79+i*.047),rng)
    return sc.finish(m,True)
def palm(sc,idx):
    rng=random.Random(255+idx)
    m=Mesh('09 绿化','棕榈原型'+str(idx))
    m.column(0,0,0,.305,8.9,'stem',.52,10)
    for j in range(13):m.pole(0,0,.5+j*.61,.318-.011*j,.058,'6d6758',7)
    m.pole(0,0,8.2,.28,1.2,'665632',8)
    for i in range(15):
        t=i*2.4
        length=rng.uniform(3.05,4.8)
        slope=(i/15)*4.5-.98
        c=rng.choice(['58803d','658942','7d9846','668638','839345','577741'])
        def p(u,v=0):
            w=.51*(sin(u*pi)**.65 if 0<=u<=1 else 0)*v
            return (u*length*cos(t)-w*sin(t),u*length*sin(t)+w*cos(t),9.32+u*slope+1.11*sin(pi*u)-abs(v)*.27)
        for j in range(5):
            m.rod(p(j/5),p((j+1)/5),.081-j*.014,'73854e',4)
        for j in range(13):
            u=j/13
            for k in [-1,1]:
                m.face([p(u),p(u+.068),p(min(u+.15,1),k),p(min(u+.1,1),k)],tint(c,rng.uniform(.86,1.24)),'leaves')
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
