"""Tree canopy generator. Geometry remains instanced in both exported formats."""
from geometry import *
from canopy import paint as leaf_texture,sprays as cloud
import random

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
            cloud(m,p,(r,r*.99,height*rng.uniform(.12,.19)),tint(col,.86+i*.033),rng,9)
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
        ('446a36',11.7,5.7),('3e6335',12.6,5.76),('527b39',10.4,4.68),('395e39',13.6,5.46),
        ('4f722d',9.92,4.52),('55743c',11.45,6.2),('637e39',9.65,4.95),('405f31',12.15,6.15),
        ('bb747e',8.1,4.02),('a95570',7.6,3.9),('ba9743',8.4,3.57),('85a039',9.4,3.7)]):
        species[idx]=crown(sc,idx,c,h,w)
    species['palm']=palm(sc,1)
    for i,color in enumerate(['749648','608039','91a850','a54859']):
        m=Mesh('09 绿化','灌木原型'+str(i))
        cloud(m,(0,0,.47),(1.28,1.22,.79),color,random.Random(47+i))
        species['bush'+str(i)]=sc.finish(m,True)
    return species
