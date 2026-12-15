"""Tuanjie Lake, based on the surveyed bank, nadir reference 001 and views 005/006.

The shoreline is still the one from the campus drawing. Walk widths,
benches, the low ridge and vegetation are estimated from the views.
"""
from math import sin,cos,atan2,pi,hypot,ceil
from functools import lru_cache
from random import Random
from shapely.ops import substring,triangulate
from shapely import segmentize
from shapely.geometry import MultiPoint
from layout import (lake,water,base,footbridges,rect,union,path,clean,dil,disk,
                    Point,LineString,Polygon,orient,parts,edges,perp,at,offset,
                    seq,tree,hedge,reserve,paved,Mesh,tint,smooth)

# The first path runs up to the forecourt. A second passes the narrow
# peninsula and continues along the eastern shore toward the civic buildings.
north_mask=union([rect(97,133,179,237),rect(124,188,347.8,387)])
lakewalk_mask=north_mask-rect(101.7,128,113,144)
west_mask=Polygon([(48,152),(84,152),(95,187),(149,220),(206,238),
  (249,279),(254,346),(268,405),(239,466),(153,461),(110,302),(47,245)])
@lru_cache(maxsize=1)
def waterside():
    band=clean((lake.buffer(4.32,quad_segs=9)-lake)&lakewalk_mask)
    # Preserve continuous pedestrian connections at both ends.
    tails=union([path(smooth(ps),w) for ps,w in [
        ([(143,225),(162,207),(182,198)],7.25),
        ([(182,235),(198.3,211),(204,194)],5.65),
        ([(226,258),(219.6,235.3),(219.2,198)],11.4),
        ([(281,209),(299,200),(319,200),(347.8,184.5)],3.85),
        ([(344.7,357),(344.7,375),(349.,395),(362,399)],4.3),
        ([(124,210),(140,188),(141,157)],4.7)]])
    near=clean(((band|tails)&base)-water)
    west=clean(((lake.buffer(6.32)-lake.buffer(3.22))&west_mask)-rect(210,394,260,454))
    # The orange lane winds through the trees above the water's edge.
    red=clean(path(smooth([(69,119),(70,151),(75,187),(90,220),(127,255),
               (168,275),(204,301),(218,331),(237,378),(235,403),(232,425)],3),3.46)
               .difference(water.buffer(1.45)))
    return near,band,west,red

def bridges(m):
    for i,(a,b) in enumerate(footbridges):
        w=3.76 if i<2 else 3.66
        span=LineString([a,b]);n=perp(a,b)
        gap=span.intersection(water)
        if gap.geom_type!='LineString' or gap.is_empty:raise ValueError('Footbridge is off the water')
        left,right=[span.project(Point(p)) for p in (gap.coords[0],gap.coords[-1])]
        u,v=[span.interpolate(t).coords[0] for t in (max(.01,left-.45),min(span.length-.01,right+.45))]
        crossing=path([a,b],w)
        m.prism(crossing,-.09,.302,'817366','9f896d',bottom=True)
        reserve(crossing.buffer(.64));paved(crossing.buffer(.64))
        for s in (-1,1):
            edge=w/2-.084
            begin=offset(u,n,s*edge);end=offset(v,n,s*edge)
            m.beam(begin,end,-.41,.25,.49,'5e5547')
            m.beam(begin,end,.211,.16,.105,'806244')
            for h,t,c in ((.48,.035,'64564e'),(.88,.036,'594f45'),(1.17,.055,'6f4b38')):
                m.beam(begin,end,h,t*1.52,t*1.42,c)
            for t in seq(0,1,ceil(gap.length/1.82)):
                xy=at(begin,end,t)
                m.pole(*xy,.174,.052,1.062,'60564e',7)
                m.pole(*xy,.19,.092,.095,'706454',7)
            for t in seq(0,1,max(2,ceil(gap.length/9.4))):
                m.pole(*offset(at(u,v,t),n,s*1.2),-1.31,.23,1.34,'888578',9)
        for t in seq(0,1,ceil(span.length/.29)):
            here=at(a,b,t)
            m.beam(offset(here,n,-w/2),offset(here,n,w/2),.212,.015,.004,'5b4b3c')
        for pos in (a,b):
            m.surface(disk(*pos,w*.56,8)-water,.201,'plaza','c6c3b5')

def stone_seat(m,pos,angle):
    x,y=pos
    for s in (-1,1):
        m.box(x+s*.66*cos(angle),y+s*.66*sin(angle),.18,.28,.49,.43,'938f80',angle=angle)
    m.box(x,y,.58,2.24,.59,.116,'c7bfaa','d8d4cb',angle)
    m.box(x,y,.57,2.21,.56,.032,'908977',angle=angle)

def ridge(m,paths):
    # A shallow grass ridge makes the peninsula rise above its paved edge.
    region=rect(209.1,218,286,301)-water.buffer(4.55)
    area=clean(region.difference(paths.buffer(.25)))
    boundary=area.boundary
    def top(x,y):
        k=max(0,1-((x-249.-.37*(y-249))/24.5)**2-((y-248.)/40.8)**2)
        return .106+1.6*k*k*min(1.,boundary.distance(Point(x,y))*.27)
    pts=[(x,y)for x in range(212,285,3) for y in range(218,300,3) if area.contains(Point(x,y))]
    seed=union([segmentize(boundary,2.4),MultiPoint(pts)])
    for face in triangulate(seed):
        if not area.covers(face):continue
        vals=list(orient(face,1).exterior.coords)[:3]
        m.face([(x,y,top(x,y))for x,y in vals],'c5dcaa','lawn',[(x/4.16,y/4.16)for x,y in vals])
    reserve(area)
    for x,y,size,kind in [(239,234,.64,'broad'),(256,242,.74,'broad'),(247,250,.55,'flower'),
                          (266,254,.55,'broad'),(258,269,.69,'broad'),(254,235,.6,'broad')]:
        if area.contains(Point(x,y)):tree(x,y,kind,size,top(x,y)-.13)

def promenade(sc):
    m=Mesh('08 道路桥梁','团结湖 · 环水石径和半岛草坡')
    near,band,west,red=waterside()
    cross=union([path([a,b],5.35) for a,b in footbridges])
    m.surface(near,.189,'plaza','ede4ca')
    m.surface(west,.153,'walk','cabca8')
    m.poly(red,.169,'b86146','asphalt',3.52)
    m.poly(red-dil(red,-.107),.176,'f0dfba')
    # Granite coping follows every measured segment along the pool.
    coping=((lake.buffer(.41)-lake)&lakewalk_mask)-cross
    m.poly(coping,.222,'ccbfaa')
    m.poly(((lake.buffer(4.34)-lake.buffer(4.13))&lakewalk_mask)-cross,.194,'bdb4a0')
    reserve(union([near,west,red]).buffer(.44))
    paved(near)
    rng=Random(8372)
    for edge in (lake.exterior,):
        for i in range(ceil(edge.length/2.01)):
            pt=edge.interpolate(i*2.01)
            if not lakewalk_mask.contains(pt):continue
            a=pt.coords[0];b=edge.interpolate(i*2.01+.56).coords[0]
            n=perp(a,b)
            if water.contains(Point(offset(a,n,.4))):n=(-n[0],-n[1])
            c=offset(a,n,3.76)
            if not near.covers(Point(c)) or cross.intersects(Point(c)):continue
            if i%2==0:
                m.stroke([offset(a,n,.07),offset(a,n,4.21)],.198,.022,'958c80')
            if i%9==4 and near.buffer(-.14).contains(Point(c)):
                if abs(c[0]-265.9)<5 and c[1]>285:continue
                m.poly(disk(*c,1.,10)&near,.207,'978674')
                tree(*c,'broad',rng.uniform(.44,.66),.182)
            if i%11==6 and i%9!=4 and near.contains(Point(c)) and 168<c[1]<372 and not 285<c[1]<299:
                pos=offset(a,n,3.60)
                if cross.distance(Point(pos))>2.8:stone_seat(m,pos,atan2(b[1]-a[1],b[0]-a[0]))
    for a,b,d,n in edges(water):
        if d<.26 or not north_mask.contains(Point(at(a,b,.5))):continue
        q=offset(a,n,-.024);w=offset(b,n,-.024)
        m.wall(w,q,-.91,.46,'657565')
        m.wall(w,q,-.583,.651,'b4ad96','wall',d/3,.34)
        m.wall(w,q,.06,.16,'aaa18d')
        for t in seq(0,1,max(1,round(d/1.87)))[:-1]:
            p=at(q,w,t)
            m.box(*p,-.54,.045,.045,.76,'676b60')
    # The green belt on the east and the two wooded sides of the forecourt.
    for y in range(211,387,9):
        if abs(y-328.)<=2.5:continue
        x=348.44+rng.uniform(-1.72,1.5)
        if min(near.distance(Point(x,y)),cross.distance(Point(x,y)))<.7:continue
        tree(x,y,'broad',rng.uniform(.87,1.16),.09)
    for y in [95.1,190.5]:
        for x in seq(274,343,10):
            tree(x+rng.uniform(-.9,.9),y+rng.uniform(-1.,1.),'broad',rng.uniform(.82,1.06),.07)
    for sx in [172.4,181.8,260.4,270.7]:
        for sy in seq(207.8,224.8,3):
            q=Point(sx,sy)
            if water.distance(q)>6 and near.distance(q)>2.4:tree(sx,sy,'broad',.78,.05)
    ridge(m,near)
    sc.finish(m)
