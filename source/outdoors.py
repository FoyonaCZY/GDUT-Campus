"""Furnishing and deterministic planting. No surveyed tree or vehicle positions."""
from architecture import *
from trees import nursery
from shapely import prepare,contains_xy,intersects_xy
from shapely.strtree import STRtree
import layout as land
from arrivals import protected
from collections import Counter,defaultdict

def furniture(sc):
    m=Mesh('10 校园设施','双臂路灯')
    m.pole(0,0,0,.115,7.4,'869397',7,.075)
    m.pole(0,0,0,.195,.7,'676f75',8)
    m.rod((0,0,6.6),(1.37,0,7.56),.058,'9ba6a1')
    m.rod((0,0,7.25),(1.41,0,7.56),.049,'94a3a7')
    m.box(1.53,0,7.54,1.09,.397,.153,'9ba6a5',mat='extrusion')
    m.box(1.563,0,7.486,.896,.329,.068,'f8f7de',mat='west_strip')
    for x in (1.196,1.41,1.651,1.906):
        m.box(x,0,7.471,.018,.343,.039,'878e8d')
    for z in (.133,.688,5.912,6.61,7.231):
        m.pole(0,0,z,.139 if z<1. else .097,.061,'657475',10)
    m.box(0,0,.011,.463,.457,.077,'767d74')
    for x in (-.158,.158):
        for y in (-.157,.157):m.pole(x,y,.088,.026,.038,'929991',6)
    lamp=sc.finish(m,True)
    m=Mesh('10 校园设施','景观灯')
    m.pole(0,0,0,.081,4.66,'565e64')
    m.pole(0,0,4.64,.21,.36,'d2c9ae',12)
    for i in range(12):
        a=i*pi/6;b=a+pi/6
        m.wall((.221*cos(a),.221*sin(a)),(.221*cos(b),.221*sin(b)),4.653,.326,'ffe4a3','west_lamp')
        if i%3==0:m.pole(.219*cos(a),.219*sin(a),4.63,.014,.39,'536061',6)
    m.pole(0,0,4.579,.241,.087,'556061',14)
    m.pole(0,0,5,.3,.16,'515a61',8,.075)
    bollard=sc.finish(m,True)
    m=Mesh('10 校园设施','木长椅')
    for x in (-.72,.72):
        m.box(x,0,0,.12,.53,.43,'4f5d61')
        m.rod((x,-.24,0),(x,-.34,.88),.047,'485458')
    for j in range(5):m.box(0,-.244+j*.12,.43,1.84,.11,.063,'a57653')
    for j in range(3):m.box(0,-.31,.58+j*.117,1.85,.06,.106,'bb895f')
    bench=sc.finish(m,True)
    m=Mesh('10 校园设施','分类垃圾箱')
    for x,c in [(-.275,'416c7c'),(.275,'656b67')]:
        m.box(x,0,0,.49,.46,.84,c)
        m.box(x,0,.84,.52,.51,.19,'777f7e')
        m.box(x,.26,.9,.41,.03,.084,'202e2e')
        m.box(x,.233,.39,.23,.03,.24,'e2e1db')
    trash=sc.finish(m,True)
    lamps=[]
    for name,w,line,kind in roads:
        if kind=='lane' and line.length<100:continue
        for side in ([1,-1] if kind in ['cycle','axis','ring','main'] else [1]):
            stride=31 if kind!='walk' else 35
            for j in np.arange(12 if side==1 else 19,line.length-6,stride):
                v=line.interpolate(j).coords[0]
                v2=line.interpolate(j+1).coords[0]
                d=perp(v,v2)
                xy=offset(v,d,side*(w/2+(.55 if kind=='walk' else .83)))
                x,y=xy
                if protected(x,y,.252):continue
                if -595<x<-483 and -533<y<-388:continue
                if 51.<x<137.5 and -195.<y< -139.:continue
                if abs(x-96)<180 and abs(y+213)<23:continue
                if not land.clear.intersects(Point(x,y)) or land.roadway.contains(Point(x,y)):continue
                a=atan2(-d[1]*side,-d[0]*side)
                if any((u-x)**2+(v-y)**2<10**2 for u,v in lamps):continue
                lamps.append(xy)
                sc.place(bollard if kind=='walk' else lamp,'10 校园设施','景观灯' if kind=='walk' else '路灯',x,y,max(.075,land.zAt(x,y)-.015),a)
                if kind=='walk' and int(j//stride)%2==1:
                    xt,yt=offset(xy,d,side*.49)
                    sc.place(bench,'10 校园设施','湖畔长椅',xt,yt,land.zAt(xt,yt),a+pi*.5)
                if int(j//stride)%4==0 and kind in ('cycle','main','axis','walk'):
                    xt,yt=offset(xy,(d[1],-d[0]),1.5)
                    sc.place(trash,'10 校园设施','分类垃圾箱',xt,yt,.13,a-pi*.5)
    for y in [103,113,123,160,170,180]:
        sc.place(bench,'10 校园设施','广场长椅',338,y,.217,pi*.5)
        if y not in [123,160]:sc.place(bench,'10 校园设施','广场长椅',305,y,.217,-pi*.5)
    # Grounded free-standing wayfinding signs
    for i,(txt,x,y,ang) in enumerate([('图书馆',347,129,pi/2),('教学区',159,52,pi),('工学一号馆',425,414,-pi/2),
              ('东区',110,-264,pi),('体育馆',-477,-68,pi),('文化活动中心',73,-65,pi/2),
              ('行政楼',381,616,pi),('创新大道',348,99,pi),('团结湖',347,278,pi/2)]):
        # Angle follows wall tangent, so signs face the approaching path.
        v=(cos(ang),sin(ang));n=(v[1],-v[0])
        m=Mesh('10 校园设施','指示牌 · '+txt)
        m.box(x,y,.09,2.65,.27,2.07,'445457',angle=ang)
        m.box(x,y,2.16,2.65,.27,.24,'923f39',angle=ang)
        pos=offset((x,y),n,.14)
        sign(m,'dir'+str(i),txt,*pos,1.19,min(2.3,.41*len(txt)),.43,v,white)
        sc.finish(m)
    return lamps

def vehicles(sc):
    rng=random.Random(257)
    from transport import bicycle,car
    cycles=[bicycle(sc,c,i)for i,c in enumerate(['f9bd13','19bdab','f2a915','e3e8e9','188dd7'])]
    from west_quarter import parked_bikes
    parked_bikes(sc,cycles)
    from innovation_lab import parked as lab_bikes
    lab_bikes(sc,cycles)
    from bellflowers import bicycles
    bicycles(sc,cycles[0])
    park=[car(sc,c,i)for i,c in enumerate(['d2d5d0','536579','e5e4dd','565960','a2524b','eef2ef'])]
    from aerial import parked
    parked(sc,park)
    from west_faculty import parking
    parking(sc,park,cycles)
    from market_hall import bikes as market_bikes
    market_bikes(sc,cycles)
    m=Mesh('11 单车与停车','单车泊位')
    for x,y,n,d in [(239,92,31,0),(177,95,25,0),(158,173,14,0),(317,99,22,0),(179,46,24,0),(276,46,35,0),
                     (540,37,39,0),(473,37,24,0),(-118,-414,18,0),(-89,-414,30,0),(-71,-271,20,0),
                     (185,-270,21,0),(216,-270,16,0),(-673,-415,34,0),(-837,-415,24,0),(-703,-416,15,0),
                     (177,-509.1,23,0),(221.11,-508.97,18,0),(-575.3,-355,18,pi/2),(-929,-346,14,pi/2),
                     (-24.4,-374,18,pi/2),(-27.4,-374.5,18,pi/2),(-24.4,-350.7,18,pi/2),(-27.4,-351.5,19,pi/2),(119,-127,27,pi/2),
                     (285,-311,24,0),(21,-366,31,0),(-574,-354,23,pi/2),(291,-365,22,0),(-113,-326,14,0),
                     (485,216,34,0),(494,299,29,0),(520,379,25,0),(655,380,19,0),(461,478,22,0),
                     (-350,-183,47,0),(-445,32,15,0),(-107,-50,17,pi/2),(27,-34,27,0)]:
        # The curved stair follows the outer wall on the west side of
        # the forecourt. Keep the two bike rows on the street side.
        if x in (-24.4,-27.4) and -375<y<-347:x+=4.8
        u=(cos(d),sin(d));a0=(x,y);a1=offset(a0,u,n*.71)
        p=path([a0,a1],2.28)
        if p.intersects(land.roadway) or p.intersects(land.hard):continue
        # Two short banks flank the doorway; neither the paint nor
        # the parked-bike colliders should run straight across door 2.
        east_two=-23<x<-19 and -352<y<-350 and abs(d-pi/2)<.001
        strips=[(a0,a1)] if not east_two else [
            ((x,-352.91),(x,-347.71)),((x,-343.36),(x,-343.36+(n-8)*.65))]
        for start,end in strips:
            m.surface(path([start,end],2.28),.218,'walk','eef0f1')
            for sign1 in [-1,1]:
                v=perp(start,end)
                m.beam(offset(start,v,1.104*sign1),offset(end,v,1.104*sign1),.221,.045,.012,'e2e6df')
        for j in range(n):
            if rng.random()<.17:continue
            sx,sy=offset(a0,u,(j+.5)*.71)
            if east_two:
                sy=(-352.91 if j<8 else -343.36)+((j if j<8 else j-8)+.5)*.65
            if protected(sx,sy,.913):continue
            sc.place(rng.choice(cycles),'11 单车与停车','单车',sx+rng.uniform(-.08,.08),sy+rng.uniform(-.12,.12),.22,d+pi/2+rng.uniform(-.26,.26),rng.uniform(.93,1.04))
        reserve(p.buffer(.3))
    sc.finish(m)
    m=Mesh('11 单车与停车','停车区')
    for x,y,count,r in [(509,78,21,2),(673,461,18,2),(816,224,18,1),(-75,-29,31,1),
                       (-478,-192,38,1),(-912,-316,14,1),(-116,-613,24,1),(274,30,20,1),
                       (132,-158,26,1),(503,525,22,2),(33,-580,32,1),(514,-137,19,1)]:
        for row in range(r):
            sy=y+row*11.2
            for j in range(count):
                sx=x+2.65*j
                if protected(sx,sy,2.3):continue
                p=rect(sx-1.325,sy-2.76,sx+1.325,sy+2.76)
                if p.intersects(land.roadway) or p.intersects(land.hard) or not base.contains(p):continue
                m.poly(p,.151,'8c8f90','asphalt')
                m.stroke([(sx-1.31,sy-2.75),(sx-1.31,sy+2.75),(sx+1.31,sy+2.75)],.17,.092,white)
                if rng.random()<.66:
                    sc.place(rng.choice(park),'11 单车与停车','停车',sx,sy,.15,rng.choice([-1,1])*pi/2+rng.uniform(-.06,.06))
                reserve(p)
    sc.finish(m)

def populate(sc):
    rng=random.Random(1257)
    reserve(rect(107.2,49.1,115.7,57.7))
    reserve(rect(339.1,326.0,355.2,330.0))
    land.hard=union([*built,water,*land.plantbeds])
    prepare(land.hard)
    land.clear=clean(base-land.hard.buffer(.52)-rect(347,364,482,591))
    prepare(land.clear)
    def zAt(x,y):
        q=Point(x,y)
        if land.slopeMask.contains(q) and land.hillZ(x,y)>0:
            return max(.013,land.hillZ(x,y)*min(1,land.slopeMask.boundary.distance(q)/6)-.08)
        return .01
    land.zAt=zAt
    lamps=furniture(sc)
    vehicles(sc)
    from street_details import planted_medians,wayfinding,cycle_parking
    planted_medians(sc);cycle_parking(sc)
    table=nursery(sc)
    mask=clean(base.buffer(-2)-union([*reserved,*built,water]).buffer(.5,quad_segs=3))
    prepare(mask)
    grove=clean(union([rect(71,265,198,533),rect(7,412,92,583),rect(-144,-37,87,73),rect(-134,-192,-86,-34),
                       rect(-804,-274,-750,-229),rect(-172,456,-85,663),rect(432,461,888,633),rect(927,164,999,379),rect(771,21,880,150)]))
    prepare(grove)
    # Sample a canopy spacing rule using a grid to avoid overplanting.
    points=defaultdict(list)
    def scatter(x,y,kind,size,z,sep):
        if protected(x,y,.73):return False
        xx,yy=int(x//10),int(y//10)
        for i in range(xx-1,xx+2):
            for j in range(yy-1,yy+2):
                for a,b in points[(i,j)]:
                    if (x-a)**2+(y-b)**2<sep**2:return False
        points[xx,yy].append((x,y))
        if kind=='broad':kind=rng.randrange(8)
        if kind=='flower':kind=rng.choice([8,9,10])
        sc.place(table[kind],'09 乔木',('棕榈' if kind=='palm' else '花木' if kind in (8,9,10) else '常绿乔木'),
                 x,y,z,rng.uniform(0,6.28),round(size,3),round(size*rng.uniform(.87,1.12),3))
        return True
    treeBarrier=land.hard.buffer(1)
    prepare(treeBarrier)
    for x,y,k,s,z in talltrees:scatter(x,y,k,s,z,3)
    # Formal rows around the plaza, the main intersection and waterfront.
    for x,y,X,Y,n,k,s in [(124,51,331,51,18,'broad',.89),
        (128,82,324,82,17,'broad',.84),(343,97,343,188,8,'broad',.91),(336,196,275,196,6,'flower',.85),
        (170,201,139,175,3,'flower',.77),(110,202,137,228,3,'broad',.95),(107,531,143,545,4,'flower',.93),
        (454,148,454,11,12,'broad',.98),(-126,-115,-126,21,11,'broad',1.1),
        (-477,-45,-477,24,6,'palm',.87),(353,266,353,384,10,'broad',1.1)]:
        for t in seq(0,1,n):
            sx,sy=at((x,y),(X,Y),t)
            if 184<sx<252 and 36<sy<58:continue
            if not treeBarrier.contains(Point(sx,sy)) and not land.roadway.contains(Point(sx,sy)):
                scatter(sx,sy,k,s*rng.uniform(.9,1.09),max(zAt(sx,sy),.09),5.25)
    for name,w,l,k in roads:
        if k in ('lane','walk') and l.length<125:continue
        for side in (-1,1):
            gap=11.7 if k!='walk' else 15
            for j in np.arange(7,l.length-4,gap):
                p=l.interpolate(j).coords[0];q=l.interpolate(j+1).coords[0]
                x,y=offset(p,perp(p,q),side*(w/2+(5.5 if k in ('cycle','axis','ring') else 3.9)))
                if not contains_xy(mask,x,y) or (abs(x-96)<155 and abs(y+213)<22):continue
                t='palm' if name.startswith('挑战') or (k=='axis' and y<190) else 'broad'
                if k=='walk' and rng.random()<.2:t='flower'
                s=rng.uniform(.74,1.13) if k!='lane' else rng.uniform(.62,.84)
                scatter(x,y,t,s,zAt(x,y),7.2)
    # Additional irregular stands with denser planting on the wooded west shore.
    pts=np.random.default_rng(2014).uniform([-1060,-752],[1072,722],size=(84000,2))
    pts=pts[contains_xy(mask,pts[:,0],pts[:,1])]
    near=union(built).buffer(3.65,quad_segs=3)
    prepare(near)
    for x,y in pts:
        if contains_xy(near,x,y):continue
        forest=contains_xy(grove,x,y)
        if not forest and rng.random()<.69:continue
        sep=6.95 if forest else (12.7 if contains_xy(park,x,y) else 10.5)
        s=rng.uniform(.85,1.31) if forest else rng.uniform(.65,1.07)
        if x>117 and x<317 and y>160 and y<260 and rng.random()<.45:
            k='flower';s*=.73
        else:k=rng.randrange(8) if rng.random()>.04 else rng.choice([8,10,11])
        scatter(x,y,k,s,zAt(x,y),sep)
        if len(sc.g['nodes'][sc.groups['09 乔木']]['children'])>6490:break
    for sx,sy,scale,z in shrubs:
        if protected(sx,sy,.318):continue
        sc.place(table['bush1'],'09 灌木','灌木',sx,sy,z,rng.uniform(-1,1),scale)
    for x,y in pts[:4400]:
        if rng.random()>.47 or contains_xy(near,x,y) or protected(x,y,.41):continue
        col=rng.choice([0,0,1,2]) if rng.random()>.04 else 3
        sc.place(table['bush'+str(col)],'09 灌木','灌木',x,y,zAt(x,y),rng.uniform(-3,3),rng.uniform(.56,1.62))
    import basketball,volleyball
    basketball.planted_edges(scatter)
    volleyball.planted_edges(scatter)
    wayfinding(sc)
    from challenge import add_signs
    add_signs(sc)
    from surroundings import add_surroundings
    add_surroundings(sc)
    summary={'area_m2':round(campus.area,1),'plots_m2':{'west':round(west.area,1),'east':round(east.area,1),'academic':round(academic.area,1)},
        'lake_including_outlet_m2':round(lake.intersection(base).area,1),'points':len(sc.landmarks),
        'nodes':{k:len(sc.g['nodes'][v]['children'])for k,v in sc.groups.items()},
        'objects':dict(Counter(o['name'] for o in sc.g['nodes'] if 'mesh' in o)),'paths_m':round(sum(l.length for _,_,l,k in roads if k not in ('outer','ring')),2)}
    Path('data/summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
    print(summary['nodes'])
