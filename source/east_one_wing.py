"""East Dining 1 south wing. One geometry carries both the frontage and the bend.

The survey fixes the tangency at the long dining gallery. The upper glazing
projects beyond the lower one and turns back behind the balcony. The radii
of the exposed edge and separate glass lines are inferred from the street.
"""
from math import sin,cos,pi,ceil
from shapely.geometry import Polygon,box
from geometry import Mesh,edges,dil,seq,tint
from architecture import rail
from sections import profile,tube,sweep,band,elbow_path,panel
from library_steps import guard

NAME='东一食堂 · 弧形南翼'
CX,CY=232.38,-529.92
X0=177.93
RETURN=-542.44
START=-1.078
END=pi*.5
BELOW=13.87
ABOVE=15.57
EDGE=18.03
APRON=.613
LOUNGE=1.543
UPPER=5.522
CAP=11.052
FRAME='394249'
SILVER='858d8b'
BRICK='b54332'
MINT='6aab9f'
OFFWHITE='ded9c7'


def cutoff():
    return box(X0,RETURN,257,-507)


def xy(r,a):
    return CX+r*cos(a),CY+r*sin(a)


def xyz(r,a,z):return (*xy(r,a),z)


def arc(r,n,lo=START,hi=END):
    return [xy(r,q) for q in seq(lo,hi,n)]


def arc_section(m,path,col,fine,a=START,b=END,mat='base'):
    """Loft the same section around the arc including its two ends."""
    n=max(3,ceil((b-a)*(61 if fine else 22)))
    for i,t in enumerate(seq(a,b,n)):
        ring=[xyz(r,t,z)for r,z in path]
        if i:band(m,prior,ring,col,mat)
        if i==0 or i==n:
            import mapbox_earcut as ear
            import numpy as np
            ids=ear.triangulate_float64(np.ascontiguousarray(path,dtype=float),np.array([len(path)],'u4'))
            m.batches[mat].add(ring,ids if i==0 else ids[::-1],col,None)
        prior=ring


def apron_levels(m,fine):
    """Two short stone flights separated by a wide level apron and return."""
    # The old long tread and the upper gallery end at a transverse movement
    # joint. The final landing meets the higher, curved return on its left.
    def run(x,width,y,n,z1,z2,step):
        for i in range(n):
            z=z1+(z2-z1)*(i+1)/n
            m.box(x,y-step*(i+.5),.092,width,step+.002,z-.092,'797672','c7c2b5')
            if fine:
                section=[(-.104,.004),(.012,.004),(.021,-.003),(.021,-.024),(.014,-.029),(-.003,-.029),(-.003,-.004),(-.104,-.004)]
                sweep(m,[(x-width*.5,y-step*i+d,z+h)for d,h in section],(width,0,0),'d6d2c5')
                for k in (.021,.036):
                    m.beam((x-width*.5,y-step*i-k),(x+width*.5,y-step*i-k),z+.004,.008,.005,'454849')
                for u in seq(-width*.5,width*.5,7)[1:-1]:
                    m.beam((x+u,y-step*i-.003),(x+u,y-step*(i+1)+.004),z,.004,.002,'81766b')
    run(228.992,5.798,-508.23,3,.148,APRON,.393)
    m.prism(box(226.09,-511.889,231.893,-509.406),.109,APRON-.109,'bdbaad','d8d5c8')
    run(228.995,4.546,-511.885,6,APRON,LOUNGE,.359)
    m.prism(box(226.713,-516.174,231.268,-514.038),.389,LOUNGE-.389,'bdb7aa','d7d1bf')
    # Open-topped, tapered cheek walls are swept against the actual risers.
    for x in (226.62,231.37):
        pts=[(x,-511.83,.592),(x,-511.83,1.161),(x,-514.07,2.1),(x,-516.14,2.1),
             (x,-516.14,.563)]
        sweep(m,pts,(.184,0.,0.),OFFWHITE)
        for y,z,y1,z1 in [(-511.83,1.161,-514.07,2.1),(-514.07,2.1,-516.14,2.1)]:
            tube(m,[(x+.092,y,z+.013),(x+.092,y1,z1+.013)],.048,'a49d91',n=12 if fine else 6)
    # Two planter returns meet the stair ends. A continuous stone kerb
    # runs round each planting pocket and overlaps the soil all the way.
    from shapely.geometry import LineString
    for side in (-1,1):
        x=228.992+side*3.018
        axis=[(x,-511.879),(x,-509.84)]
        for j in range(1,13):
            a=j*pi/24
            axis.append((x+side*1.294*(1-cos(a)),-509.84+1.294*sin(a)))
        axis.append((x+side*3.12,-508.546))
        if side<0:
            # Keep the existing continuous shopfront steps clear.
            axis[-1]=(x+side*1.88,-508.546)
        outside=LineString(axis).buffer(.109,quad_segs=3,cap_style=2)
        cap=LineString(axis).buffer(.132,quad_segs=3,cap_style=2)
        m.prism(outside,.096,.457,'c2b49f','b5a995')
        m.prism(cap,.553,.074,'dcd5c7','eee7d6')
        if side>0:
            garden=Polygon(axis+[(237.032,-508.546),(237.032,-512.18),(x,-512.18)])
            m.prism(garden-outside,.101,.409,'beb69c','7d8751')


def curve_glass(m,glass,r,bottom,top,panels,rows,fine):
    """Polygonal insulated leaves, rebated mullions and top-hung fanlights."""
    levels=seq(bottom+.063,top-.078,rows)
    angles=seq(START,END,panels)
    for z in levels:
        sec=[(r-.097,z-.031),(r+.032,z-.031),(r+.041,z-.017),(r+.041,z+.021),
             (r+.039,z+.034),(r-.097,z+.034)]
        if not fine:sec=[(r-.094,z-.03),(r+.043,z-.03),(r+.043,z+.034),(r-.094,z+.034)]
        arc_section(m,sec,FRAME,fine,mat='extrusion')
    for i,t in enumerate(angles):
        u,v=xy(r-.021,t)
        m.box(u,v,bottom,.137,.059,top-bottom,FRAME,angle=t,mat='extrusion')
        if fine:
            x,y=xy(r+.051,t)
            m.box(x,y,bottom+.019,.024,.043,top-bottom-.031,SILVER,angle=t,mat='extrusion')
        if not i:continue
        a=angles[i-1]+.022/r;b=t-.022/r
        for j,(z,h) in enumerate(zip(levels,levels[1:])):
            open_leaf=(j==rows-1 and i%9==6)or(rows==4 and j==2 and i in (8,25))
            toe=.307 if open_leaf else 0.
            z0=z+.016+(.056 if open_leaf else 0)
            z1=h-.02
            # All four edge points follow the same tilt, no fixed pane
            # hidden through the open leaf. Match the chord width exactly.
            pts=[xyz(r+toe,b,z0),xyz(r+toe,a,z0),xyz(r,a,z1),xyz(r,b,z1)]
            glass.face(pts,'9ab0b9','shop_glass')
            if open_leaf:
                for k in range(4):m.rod(pts[k-1],pts[k],.031,FRAME,8 if fine else 5)
                for q in [a,b]:
                    m.rod(xyz(r,q,z+.42),xyz(r+.28,q,z0+.094),.012,SILVER,7)
    # Reveal cappings die against the rear wall instead of stopping in air.
    for t in (START,END):
        if t==END and r==BELOW:continue
        m.beam(xy(r,t),xy(r-3.24,t),bottom,.078,top-bottom,'c4b59e')
    for t,t1 in zip(angles,angles[1:]):
        R=r-3.44
        m.wall(xy(R,t),xy(R,t1),bottom,top-bottom,'636859')


def pier(m,r,t,z,h,c,fine):
    x,y=xy(r,t)
    section=[(.376,z),(.391,z+.053),(.388,z+.106),(.339,z+.148),
             (.333,h-.512),(.35,h-.41),(.402,h-.307),(.523,h-.24),(.561,h-.203),
             (.561,h-.044),(.518,h-.021),(.553,h)]
    if not fine:section=section[::2]+[section[-1]]
    n=44 if fine else 14
    for i,(rad,k) in enumerate(section):
        ring=[(x+rad*cos(j*2*pi/n),y+rad*sin(j*2*pi/n),k) for j in range(n)]
        if i:band(m,prior,ring,c,reverse=True)
        prior=ring
    if fine:
        for j in range(36):
            a=j*pi/18
            m.pole(x+.561*cos(a),y+.561*sin(a),h-.196,.016,.131,tint(c,.87),6)


def balcony(m,z,upper,fine):
    # Continuous bullnose profile and a lip folding back behind the drip.
    tone='d16d54' if not upper else 'eee8dd'
    arc_section(m,[(EDGE-.117,z-.529),(EDGE+.028,z-.529),(EDGE+.068,z-.507),
                   (EDGE+.087,z-.467),(EDGE+.087,z-.036),(EDGE+.055,z+.01),
                   (EDGE-.086,z+.01)],tone,fine)
    rr=EDGE-.212
    for j,h in enumerate((.223,.456,.744,1.074)):
        rad=.045 if j==3 else .031
        path=[xyz(rr,t,z+h) for t in seq(START,END,127 if fine else 42)]
        path.append((CX-1.014,-512.20,z+h))
        tube(m,path,rad,'78675f' if upper else MINT,n=10 if fine else 5)
    for t in seq(START,END,24):
        m.pole(*xy(rr,t),z,.034,1.083,'716561' if upper else MINT,9 if fine else 5)
        if fine:m.pole(*xy(rr,t),z,.073,.045,SILVER,14,.054)
    # Radial soffit ribs have a short haunch at the column, not a beam
    # carried across the entire clear-glass opening.
    for t in seq(START+.007,END-.006,12):
        inner=ABOVE if upper else BELOW
        sec=[(r,z+h) for r,h in [(EDGE-.203,-.505),(EDGE-.226,-.646),(EDGE-1.029,-.846),
                                 (inner+.127,-.885),(inner+.127,-.507)]]
        nx,ny=-sin(t),cos(t)
        sweep(m,[(CX+r*cos(t)-nx*.104,CY+r*sin(t)-ny*.104,h)for r,h in sec],
              (nx*.208,ny*.208,0.),'d1ccc0')


def curved_seats(m,r,z,fine):
    for j in range(10):
        a=-.84+j*.242
        x,y=xy(r,a)
        # Round laminate tables with flared cast pedestals and formed shells.
        m.pole(x,y,z,.196,.05,'4a4a46',12,.173)
        m.pole(x,y,z+.05,.056,.697,'6c6d6a',10)
        m.pole(x,y,z+.747,.389,.043,'b89262',28 if fine else 12)
        if fine:
            m.pole(x,y,z+.788,.399,.011,'dbc49e',28,.392)
            for side in (-1,1):
                t=a+side*.055
                p=xy(r,t)
                m.pole(*p,z,.032,.43,'635b54',10)
                m.pole(*p,z+.41,.204,.062,'965137',18,.198)
                for k in range(9):
                    t0=a+side*.075
                    def pt(q,h):
                        dx,dy=xy(r+q*.185,t0-side*q*q*.008)
                        return dx,dy,z+h-.027*q*q
                    s=k*2/9.-1.;s1=s+2/9.
                    m.face([pt(s,.438),pt(s1,.438),pt(s1,.893),pt(s,.893)],'965137','fabric')


def entry(m,glass,fine):
    # A fan-out from street steps, an actual opening behind the red columns
    # and a second glazed line. Retain the sheltered passage past the seats.
    axis=208.48;face=-516.05
    for depth,w in ((.31,2.537),(-2.628,2.126)):
        y=face+depth
        for s in (-1,1):
            a=axis+s*w;b=axis+s*(w+1.319)
            for x in (a,b):m.box(x,y,.613,.081,.106,3.096,FRAME)
            glass.wall((max(a,b),y),(min(a,b),y),.695,2.897,'a5bec1','shop_glass')
            for z,h,col in ((.61,.151,FRAME),(1.583,.064,BRICK),(3.447,.144,FRAME)):
                m.beam((a,y+.009),(b,y+.009),z,.061,h,col)
            if fine:
                x=a+s*.122
                tube(m,elbow_path([(x,y,1.397),(x,y+.091,1.397),(x,y+.091,2.23),
                                   (x,y,2.23)],.029,4),.016,SILVER,n=10)
        m.box(axis,y,3.609,8.07,.314,.327,FRAME)
    for sign in (-1,1):
        m.box(axis+sign*4.016,-520.014,.61,.148,8.386,4.41,'dbceb6')
        for i in range(3):
            y=-517.25-2.233*i
            m.box(axis+sign*3.917,y,1.814,.108,1.6,1.944,'957c60')
            m.box(axis+sign*3.85,y,1.898,.051,1.477,1.779,'6a7979')
    for i in range(6):
        m.box(axis,-516.97-i*1.345,4.301,8.024,.123,.682,'c6c3b5')
    # The lobby opens to a wider transverse walk. Frame a short, visible
    # interior behind it instead of closing the opening on the outer doors.
    m.box(axis,-531.614,APRON,23.319,.216,4.386,'8a8e86')
    for s in (-1,1):
        x=axis+7.856*s
        for z in (APRON,2.68,4.688):m.box(x,-524.183,z,7.853,.196,.261,'a47851')
        for u in seq(4.147,11.44,6):
            m.box(axis+s*u,-524.14,APRON,.082,.136,4.374,'766557')
        glass.wall((x+3.726,-524.151),(x-3.726,-524.151),APRON+.167,3.951,'abb0a7','shop_glass')
        for q in (-525.839,-529.391):
            xx=axis+s*4.758
            m.pole(xx,q,APRON,.299,4.371,'d6c9ac',24 if fine else 10)
            m.pole(xx,q,APRON,.343,.184,'ab9c87',20 if fine else 8,.336)
            m.pole(xx,q,4.574,.309,.42,'ddd3c0',24 if fine else 8,.447)
            m.box(xx,q,4.457,9.52,.359,.537,'cdbca1')
        for n in range(4):
            xx=axis+s*(2.806+2.382*n)
            m.box(xx,-530.497,APRON,2.28,.672,.851,'80593b')
            m.box(xx,-530.468,1.46,2.34,.774,.085,'d3c8b4')
            for side in (-1,1):m.pole(xx+side*1.009,-530.241,1.541,.034,1.362,FRAME,8)
            m.box(xx,-530.266,2.898,2.36,.436,.245,'9c875b')
    for t in range(5):
        y=-525.047-1.354*t
        m.box(axis,y,4.122,3.711,.149,.806,'bfad8c')
    # Twin door returns tied into the fascia, with recessed pivot cases.
    for s in (-1,1):
        x=axis+s*1.971
        m.beam((x,-530.04),(x,-528.89),APRON,.141,3.501,FRAME)
        m.box(x,-529.414,3.98,.259,1.42,.255,OFFWHITE)
        m.beam((x,-530.04),(x,-528.89),APRON+.434,.184,1.087,'777e7a')
    glass.wall((axis+1.93,-530.04),(axis-1.93,-530.04),APRON,3.405,'a1b3b5','shop_glass')
    for j in (-1,0,1):
        m.box(axis+j*1.948,-530.04,APRON,.078,.145,3.48,FRAME)
    for h in (.676,1.684,4.01):
        m.box(axis,-530.04,h,3.893,.112,.081,FRAME)
    # Lifted return from the lower glazed lounge into the southern gallery.
    # A real glazed return. The front leaves close at the stair landing;
    # the separate inner space turns around the corner behind them.
    cx=228.982
    for x in (226.423,231.531):
        m.beam((x,-516.083),(x,-519.503),LOUNGE,.18,3.454,'c8bfab')
    for lo,hi in ((226.1,cx-1.98),(cx+1.98,CX)):
        m.box((lo+hi)*.5,-516.066,LOUNGE,hi-lo,.225,4.994-LOUNGE,'ccbaa2')
    for i in range(4):
        x=cx+(i-1.5)*.99
        glass.wall((x+.463,-515.933),(x-.463,-515.933),1.729,2.889,'9fbcc2','shop_glass')
        for h in (1.606,2.562,4.19,4.61):
            m.box(x,-515.921,h,.986,.101,.067,FRAME)
        for s in (-1,1):
            m.box(x+.473*s,-515.921,1.607,.043,.113,3.025,FRAME)
        m.box(x,-515.957,1.541,.984,.071,.188,FRAME)
        if i in (1,2):
            u=cx+(i-1.5)*.257
            tube(m,elbow_path([(u,-515.92,2.245),(u,-515.794,2.245),
                               (u,-515.794,3.21),(u,-515.92,3.21)],.051,4),.019,'c7cac6',n=10)
    m.box(cx,-516.023,4.647,4.185,.331,.367,FRAME)
    # The counter wraps round its waiting bay; the front and top have
    # independent radii. Leave the central sight line clear to the back.
    plan=Polygon(profile(cx,-521.814,4.281,1.489,.47,7 if fine else 3))
    m.prism(plan,LOUNGE,.954,'946551','c9bea5')
    m.prism(plan.buffer(.072,quad_segs=3),LOUNGE+.947,.078,'bcb293','e2d7bc')
    for k in range(2):
        x=cx-1.033+2.066*k
        m.box(x,-521.433,LOUNGE+1.027,.364,.287,.05,FRAME)
        m.pole(x,-521.429,LOUNGE+1.052,.028,.201,FRAME,10)
        panel(m,(x,-521.426,LOUNGE+1.286),.427,.331,.057,.027,.007,'303a40',mat='base',n=2)
    for x in (cx-1.832,cx+1.832):
        m.pole(x,-521.899,LOUNGE+1.014,.028,2.485,'695a47',10)
    m.box(cx,-521.813,4.133,4.321,.53,.219,'976f57')
    for x in (226.528,231.435):
        m.pole(x,-519.421,LOUNGE,.221,3.491,'a14131',20)
    for d in range(5):
        m.beam((226.418,-517.222-d*.689),(231.544,-517.222-d*.689),4.642,.091,.361,'b69871')



def build(g,fine=False):
    m=Mesh('06 生活东区配套',NAME,cad=62)
    glass=Mesh('16 玻璃隔断',NAME+' · 弧窗')
    n=144 if fine else 54
    def plan(r):
        return Polygon([(X0,RETURN),(X0,CY+r),*arc(r,n)[::-1],(CX+3.312,RETURN)])
    slab=plan(EDGE)
    roof=slab.union(dil(g-cutoff(),1.02))
    assert roof.is_valid and slab.is_valid
    roof=roof-box(158.263,-533.95,174.493,-518.02)
    m.prism(roof,10.524,.528,OFFWHITE,'e2ded3',bottom=True)
    glass.face([(158.263,-533.95,10.837),(174.493,-533.95,10.837),
                (174.493,-518.02,10.837),(158.263,-518.02,10.837)],'b6c5c5','shop_glass')
    for a,b,d,normal in edges(roof):
        if d>5.12 and not (normal[1]>.92 and min(a[0],b[0])>177.):
            rail(m,a,b,CAP,1.12,'806b67')
    # The red perimeter facing folds under the edge, behind it the
    # suspended soffit returns to the edge of each glass wall.
    m.prism(slab,4.994,.528,'d66953','d4cebf')
    m.poly(slab,4.994,'d5cfc2',flip=True)
    edge_line=arc(EDGE-.486,n)
    for a,b in zip(edge_line,edge_line[1:]):
        m.beam(a,b,4.956,.161,.046,'b3ab99',.003)
    # The first storey sits on a higher plinth on the east return.
    plinth=plan(BELOW)
    east=plinth&box(226.058,-545,255,-512)
    west=plinth-east
    m.prism(west,.058,APRON-.058,'c2bbaa','d2c9bb')
    m.prism(east,.051,LOUNGE-.051,'c2bbaa','d2c9bb')
    m.box(226.066,-526.086,APRON,.156,20.363,4.389,'cebdac')
    apron_levels(m,fine)
    entry(m,glass,fine)
    curve_glass(m,glass,BELOW,2.077,4.994,29,3,fine)
    curve_glass(m,glass,ABOVE,UPPER,10.524,33,4,fine)
    # The projected glass returns are carried by a line of columns inside
    # the glazing. Only the end support on the service side is freestanding.
    for t in seq(START+.037,END-.249,5):
        pier(m,12.389,t,LOUNGE,4.995,BRICK,fine)
        pier(m,12.389,t,UPPER,10.524,'b95642',fine)
    pier(m,15.196,START+.069,.144,4.994,BRICK,fine)
    for z in (4.994,10.524):
        arc_section(m,[(12.138,z-.277),(12.861,z-.277),(12.875,z+.019),
                       (12.128,z+.019)],'cebda2',fine)
    for z,cap in ((UPPER,False),(CAP,True)):balcony(m,z,cap,fine)
    # At the tangent the upper façade turns in behind the outer pillars.
    for x1,x2,level,top,y in [(178.04,CX,UPPER,10.524,-516.05),
                               (178.04,204.31,APRON,4.994,-516.05),
                               (212.65,226.129,APRON,4.994,-516.05)]:
        m.wall((x2,y-2.817),(x1,y-2.817),level,top-level,'535756')
        strips=max(1,round((x2-x1)/1.411))
        step=(x2-x1)/strips
        for i in range(strips):
            x=x1+i*step
            glass.wall((x+step-.031,y),(x+.031,y),level+.082,top-level-.138,'9aafb4','shop_glass')
            m.box(x,y,level,.074,.147,top-level,FRAME)
        for i in range(4):m.box((x2+x1)*.5,y,level+.045+i*(top-level-.08)/3,x2-x1,.122,.047,FRAME)
    m.beam((CX,CY+ABOVE),(CX,-516.05),UPPER,.107,10.524-UPPER,FRAME)
    for h in (UPPER,LOUNGE):curved_seats(m,ABOVE-1.063 if h==UPPER else BELOW-2.425,h,fine)
    # Raised, hollow curved planter with real coping and a planting channel.
    arc_section(m,[(13.849,.132),(14.796,.132),(14.796,1.946),(14.616,1.946),
                   (14.616,1.804),(14.092,1.804),(14.092,2.172),(13.849,2.172)],'d6c7ae',fine)
    arc_section(m,[(14.581,1.935),(14.838,1.935),(14.847,1.984),(14.825,2.02),(14.58,2.02)],'e6e1d2',fine)
    arc_section(m,[(14.053,1.79),(14.622,1.79),(14.622,1.991),(14.053,1.991)],'4f432e',fine)
    arc_section(m,[(EDGE+.06,5.006),(EDGE+.153,5.006),(EDGE+.172,5.464),(EDGE+.079,5.484)],'eabb59',fine,.461,1.154)
    m.box(231.771,-515.633,.153,1.192,.934,1.914,'d6c7ae')
    # Complete the return at the service yard. The front and roof converge here.
    for z,h,r in ((.15,4.85,BELOW),(UPPER,10.524-UPPER,ABOVE)):
        m.beam(xy(r,START),(CX+3.312,RETURN),z,.151,h,'cfc7ac')
        m.beam((CX+3.312,RETURN),(X0,RETURN),z,.13,h,'c6c2be')
    return m,glass
