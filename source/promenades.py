"""Outdoor study spaces, paired white roofs and the swimming terrace."""
from frontage import *

def planter_tree(m,d,x,y,z,size,seed):
    from canopy import sprays,paint
    paint()
    rng=random.Random(seed)
    m.pole(x,y,z,.451,.707,'928e7b',20,.641)
    m.pole(x,y,z+.675,.674,.065,'b2b09e',20)
    d.pole(x,y,z+.744,.579,.022,'766557',20)
    d.pole(x,y,z+.14,.496,.034,'d3c9b6',18)
    for i in range(15):
        a=2*pi*i/15
        span=rng.uniform(.43,1.216)*size
        height=rng.uniform(.894,2.49)*size
        b=(x+.186*cos(a),y+.173*sin(a),z+.846)
        c=(x+span*.53*cos(a-.21),y+span*.53*sin(a-.21),z+height*.817+.61)
        tip=(x+span*cos(a),y+span*sin(a),z+height+.708)
        d.rod(b,c,.041,'584538',6,.021)
        d.rod(c,tip,.023,'725340',5,.009)
        sprays(d,tip,(.428,.482,.476),rng.choice(['5b6c34','4d682d','825037']),rng,4)
        for j in range(5):
            angle=a+j*1.257
            u,v=cos(angle),sin(angle)
            sx=tip[0]+u*.36;sy=tip[1]+v*.36
            level=tip[2]+rng.uniform(-.26,.271)
            w=rng.uniform(.14,.317)
            def pt(s,h):return (sx+w*(s*v+h*u*.44),sy+w*(-s*u+h*v*.44),level+h*w)
            d.tile([pt(-1,-1),pt(1,-1),pt(1,1),pt(-1,1)],
                   rng.choice(['e372af','f585bb','c16794']),'trumpet',.5,.5,.5*(j%2),.5*(i%2))

def open_axis(sc):
    from innovation_court import WELL,column_x
    m=Mesh('02 教学楼','中轴白棚 · 座椅和花台')
    d=Mesh(TRIM_LAYER,'中轴白棚 · 棚架、花木和地砖')
    # Square tile bays and two green-grey side bands. Matching ceiling
    # lights and the planter are centred on the uncovered lane.
    m.poly(rect(204.18,-54.21,234.36,14.06)-WELL,3.351,'e5e5da','west_tile',3.342)
    for x in (211.23,216.72,221.823,227.19):d.poly(rect(x-.067,-53.225,x+.067,6.185)-WELL,3.362,'788b82')
    for s,xx in [(-1,214.297),(1,224.21)]:
        for k,y in enumerate(seq(-53.63,5.38,10)):
            for side in (-1,1):
                u=column_x(xx+side*2.122,y)
                m.pole(u,y,3.352,.138,.189,'c3c5bc',8,.094)
                d.pole(u,y,3.508,.086,2.45,'d2d4cd',9)
                for dy in (-1,1):
                    d.rod((u,y,5.31),(u,y+dy*.436,5.57),.057,'d8d9da',6)
                    d.rod((u,y+dy*.436,5.57),(u,y+dy*1.13,5.66),.053,'e2e1d4',6)
            if k==10:break
            sx=xx+s*1.083;sy=y+2.95
            m.box(sx,sy,3.716,.661,2.651,.128,'a07d58')
            m.box(sx+s*.301,sy,4.078,.087,2.651,.266,'a88958')
            for q in range(4):d.box(sx+(q-1.5)*.141,sy,3.844,.121,2.644,.047,'bf9460')
            for q in (-1,1):
                d.box(sx,sy+q*.906,3.347,.477,.105,.405,'516251')
                d.box(sx+.281*s,sy+q*.906,3.692,.087,.093,.631,'56675b')
            # White double-sided light boxes on dark posts throughout both rows.
            u=column_x(xx-s*2.126,y)
            d.pole(u,y,3.361,.108,1.798,'385862',10)
            d.box(u,y,4.393,.271,.247,1.329,'465959')
            for w in (-.124,.124):d.box(u+w,y,4.479,.043,.197,1.147,'eedfae',mat='west_lamp')
            for w in (-.123,.123):d.box(u,y+w,4.479,.192,.042,1.147,'eedfae',mat='west_lamp')
            m.meta.setdefault('soffit',[]).append([round(u,3),5.507,round(y-.074,3),'cool'])
    # The route around the pots remains wide enough for two walkers.
    for j,(sy,s) in enumerate([(-17.37,.856),(-27.714,1.032),(-43.112,.78)]):
        planter_tree(m,d,219.196,sy,3.358,s,917+j)
    sc.finish(m);sc.finish(d)

def swimming(sc):
    m=Mesh('07 体育场地','泳池 · 池沿和看台')
    d=Mesh(TRIM_LAYER,'泳池 · 泳道线、扶梯和灯柱')
    for cx in (-354.,-314.):
        pool=rect(cx-13.1,-59,cx+13.1,-9.)
        m.prism(frame(dil(pool,1.114),1.089),4.495,.157,'a0a9ae','e6e1d1')
        m.poly(frame(dil(pool,.476),.342),4.668,'587c8f')
        for lane in range(10):
            u=cx+(lane-4.5)*2.5
            d.box(u,-34.,4.558,.166,46.57,.015,'175676')
            for sy in (-56.85,-11.15):d.box(u,sy,4.558,1.71,.149,.016,'205269')
        for u in seq(cx-12.51,cx+12.51,10):
            for j in range(5):
                d.box(u,-54.+j*10,4.595,.098,9.966,.077,'9fc1bf' if j%2 else '326991')
            for sy in (-56.6,-11.4):d.box(u,sy,4.669,.112,4.757,.062,'d78c42')
        for s in (-1,1):
            u=cx+s*13.113
            for sy in [-53.12,-29.92,-14.4]:
                for dy in (-.313,.313):
                    a=(u+.49*s,sy+dy,5.102);b=(u-.38*s,sy+dy,5.102)
                    d.rod((u+.49*s,sy+dy,4.622),a,.034,'c5d3d4')
                    d.rod(a,b,.034,'e7e6dc')
                    d.rod(b,(u-.38*s,sy+dy,4.532),.034,'bec3bc')
        for y in (-59.98,-7.62):
            for x in (cx-9.,cx+9.):
                m.pole(x,y,4.586,.102,7.67,'d8d3c4',10)
                d.box(x,y,12.132,1.224,.261,.092,'9b9b93')
                for s in (-1,1):d.box(x+s*.35,y,12.21,.444,.178,.477,'e8ece6')
    # Small stepped spectator gallery along the long east pool edge.
    for j in range(7):
        x=-299.21+j*.751
        m.box(x,-34.,4.48,.769,48.63,.277+j*.318,'939697','c3d0cf')
        for sy in (-53.26,-43.84,-34.42,-25.,-15.58):
            d.box(x,sy,4.768+j*.318,.578,8.48,.148,'456988')
            d.box(x+.263,sy,4.905+j*.318,.071,8.483,.263,'486a84')
    sc.finish(m);sc.finish(d)

def create(sc):
    prepare()
    open_axis(sc)
    swimming(sc)
    import learning_walk
    learning_walk.create(sc)
