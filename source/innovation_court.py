"""South court between Teaching 5 and 3, viewed north from the library.

The two projecting volumes and 31.07 m recess are from the plan. Stair
flights, canopy offsets and the placement of the inscribed rock are estimates
from the ground-level view. Open space remains real passage geometry.
"""
from architecture import *
from entrances import slim_stair

CX=219.255
TRIM='799072'
RAIL='44695f'
PILLAR='e2d7b9'
SLAB='ccc8b3'

def balustrade(m,a,b,z,col=RAIL):
    d=math.dist(a,b)
    for i,t in enumerate((.21,.49,.785,1.074)):
        m.beam(a,b,z+t,.064,.069 if i==3 else .055,col)
    for q in seq(0,1,max(1,round(d/2.26))):
        m.box(*at(a,b,q),z,.065,.067,1.14,col)

def deck(m,shape,z,c=TRIM):
    m.prism(shape,z-.535,.537,c,SLAB,bottom=True)
    for a,b,d,n in edges(shape):
        if d>2.57:
            m.beam(offset(a,n,.017),offset(b,n,.017),z-.52,.065,.081,tint(c,.74))

def stair_corner(m,right):
    x=231. if right else 198.11
    X=x+9.40
    y,Y=11.72,37.19
    # The projecting gallery overlaps the stair podium. The outer flight
    # is exposed on each side, its inclined edge visible from the plaza.
    for xx in (x+.31,(x+X)*.5,X-.31):
        for yy in (y+.45,y+7.83,Y-6.7,Y-.38):
            m.box(xx,yy,.106,.714,.746,16.79,PILLAR)
            m.box(xx,yy,.118,.756,.773,.227,'bdb89d')
            if yy>Y-7.:
                m.box(xx,yy,4.391,.735,.762,1.476,'235d87')
                for k in (4.61,4.68,5.53):m.box(xx,yy,k,.739,.771,.041,'a4cfe0')
    outer=rect(x,y,X,Y)
    xx=X if right else x
    s=1. if right else -1.
    long=xx+s*9.44
    landing=long+s*.971
    for j in range(1,5):
        z=3.32 if j==1 else 4.21*j
        deck(m,outer,z)
        balustrade(m,(x+.076,Y+.03),(X-.076,Y+.03),z)
        for v in (x-.021,X+.021):
            if not (right and j==1 and v>X):balustrade(m,(v,30.64),(v,Y),z)
            if j!=1:balustrade(m,(v,12.56),(v,19.84),z)
        for sx in (x+.35,X-.35,(x+X)*.5):
            m.box(sx,(y+Y)/2,z-.78,.501,Y-y-.42,.275,'d5cfb6')
        for sy in (16.83,30.95,35.14):
            m.box(x+4.7,sy,z-.748,8.57,.397,.227,'ded6c4')
        if right and j==1:continue
        m.box(landing,31.93,z-.531,2.15,7.01,.54,TRIM,SLAB)
        balustrade(m,(landing+s*1.068,28.75),(landing+s*1.068,35.36),z)
    for sy in (29.23,34.96):
        m.box(landing,sy,.102,.538,.621,16.82,PILLAR)
    if right:
        from teaching_route import south_return
        south_return(m)
    for j in range(4):
        if right and j==0:continue
        z=.168 if j==0 else 3.32 if j==1 else j*4.21
        top=3.32 if j==0 else 4.21*(j+1)
        slim_stair(m,(long,33.81),(xx,33.81),2.84,z,top,'b4bb94',RAIL)
        # The thick, green sloping stringer shadows the riser ends.
        line=[(long,35.26,z-.48),(xx,35.26,top-.48),(xx,35.26,top+.12),(long,35.26,z+.12)]
        m.face(line,'809364','fabric')
    for x0 in (x+.26,X-.26):
        for y0 in (29.65,36.786):m.box(x0,y0,16.82,.49,.539,1.83,PILLAR)
    deck(m,rect(x-.34,29.14,X+.34,37.51),18.62)
    balustrade(m,(x-.34,37.51),(X+.34,37.51),18.62)
    for sx in (x-.34,X+.34):balustrade(m,(sx,29.14),(sx,37.51),18.62)

# A surveyed opening beneath the twin walks. Its outline is the small
# inner ring of building 48; the shrubs in this well stand on the lower floor.
WELL=rect(215.37,-9.55,223.14,5.02)
def column_x(x,y):
    if -9.54<y<5.01 and 215.37<x<223.14:
        return 215.28 if x<CX else 223.23
    return x

def atrium(m):
    m.surface(WELL,.16,'walk')
    m.poly(dil(WELL,-.49),.182,'799858','grass',2.33)
    for a,b,length,n in edges(WELL):
        m.wall(a,b,.179,2.47,'667774','glazing',length/11,.583)
        m.beam(a,b,3.344,.197,.204,'b9b79f')
        for z in (3.675,3.959,4.263,4.549):
            m.rod((*a,z),(*b,z),.048,'4b8974',8)
        for t in seq(0,1,round(length/2.34)):
            x,y=at(a,b,t)
            m.pole(x,y,3.54,.057,1.027,'4d816a',9)
            m.box(x,y,1.5,.112,.104,1.456,'596c65')
    for x,y in [(218.13,2.581),(220.3,-5.81)]:
        tree(x,y,'palm',.545,.17)
        for s in (-1,1):hedge(x+s*.955,y,.877,.176)

def shade_sails(m):
    from frontage import prepare,materials
    prepare()
    materials['白膜棚底']['double']=True
    # A short, transverse entrance canopy feeds two long white vaulted walks.
    # Both covered walks remain continuous on the sides of the light well.
    rear=rect(203.79,-54.43,234.71,14.57)
    deck(m,rear-WELL,3.32,'b8b39e')
    atrium(m)
    reserve(rear)
    for u in (204.26,211.73,226.77,234.31):
        for y in [-50.96,-40.39,-30.03,-19.76,-9.52]:
            m.pole(u,y,.092,.316,2.76,'d6ceb9',12)
    # The level gallery is open to the adjacent wings and the north
    # crosswalk. The two independent stairs continue up beyond the canopies.
    for x in (203.94,234.58):
        for y in (-40.11,-23.09,-8.5):m.box(x,y,3.331,.47,3.619,.54,'a3a192')
    def vault(sx,start,end,width,n):
        half=width*.5
        def roof(t,y):
            f=(y-start)*n/(end-start)
            return (sx+half*t,y,5.769+1.073*(1.-t*t)+.22*cos(f*2.*pi))
        for y,Y in zip(seq(start,end,n),seq(start,end,n)[1:]):
            for j in range(10):
                a=-1+j*.2;b=a+.2
                for v,w in zip(seq(y,Y,4),seq(y,Y,4)[1:]):
                    m.face([roof(a,v),roof(b,v),roof(b,w),roof(a,w)],'f5f2e3','白膜棚底')
                m.rod(roof(a,y),roof(b,y),.041,'c3c6bf',5)
                if Y==end:m.rod(roof(a,Y),roof(b,Y),.051,'989d92',6)
            for x in (-1,1):
                m.rod(roof(x,y),roof(x,Y),.049,'bec2bb',6)
                p=column_x(sx+(half-.102)*x,y)
                if abs(p-CX)<.4:continue
                m.pole(p,y,3.32,.067,2.662,'9a9f96',7)
                m.rod((p,y,5.026),roof(x*.58,y),.044,'a4a69e',5)
                if Y==end:m.pole(p,Y,3.32,.077,2.662,'afb2a4',8)
    for sx in (210.42,216.31,222.2,228.09):
        vault(sx,5.42,13.41,5.893,2)
        for y in (7.469,11.429):
            for dy in (-.656,.656):
                m.rod((sx,y+dy,5.879),(sx,y+dy,6.708),.014,'899390')
            m.box(sx,y,5.823,.183,1.552,.067,'899193')
            m.box(sx,y,5.79,.129,1.411,.042,'efeeda',mat='west_strip')
            m.meta.setdefault('soffit',[]).append([sx,5.617,y,'cool'])
    for sx in (214.297,224.21):
        vault(sx,-53.63,5.38,4.448,10)
        for y in seq(-50.68,2.43,9):
            for dy in (-.578,.578):
                m.rod((sx,y+dy,5.946),(sx,y+dy,6.716),.014,'949d9b')
            m.box(sx,y,5.957,.179,1.368,.081,'b8c0b4')
            m.box(sx,y,5.932,.087,1.302,.04,'eeece5',mat='west_strip')
            m.meta.setdefault('soffit',[]).append([sx,5.702,round(y,3),'cool'])
    # Long open joint and paving marks remain visible from the air.
    for x in (211.93,216.64,221.87,226.581):
        m.poly(rect(x-.031,-53.625,x+.031,5.785)-WELL,3.339,'968f80')
    for y in seq(-49.,3.,10):m.poly(rect(CX-14.95,y-.032,CX+14.95,y+.032)-WELL,3.338,'a29c89')
    for x in (208.5,230.031):
        for y in (-35.8,-34.96,-34.12):
            m.box(x,y,3.325,6.25,.79,.136,'b9b29f')
        m.box(x,-34.58,3.451,6.785,1.346,.269,'b8b4aa')
    for x in (203.77,210.77,227.73,234.84):
        m.box(x,14.18,.113,.57,.57,3.214,'b7b39c')
    for sx in (210.68,227.83):
        slim_stair(m,(sx,24.86),(sx,14.46),3.16,.183,3.32,'c7c4b1','405d52')
        for dx in (-1.74,1.74):
            u=sx+dx
            m.face([(u,24.8,.156),(u,14.49,.156),(u,14.49,3.3)],'cec6ad','fabric')
    for a,b in [(203.79,208.96),(212.32,215.9),(222.61,226.19),(229.57,234.8)]:
        balustrade(m,(a,14.596),(b,14.596),3.32)
    # Exhibition front is set between the two entrance flights in StudyCourt.
    for x in (210.68,227.83):
        for sy in (-5.75,2.1,9.6):m.pole(x,sy,.12,.37,2.822,'e4ddcb',12)

def gate(m):
    # Two levels only, with a large sky aperture above the lower deck.
    left,right=207.24,231.22
    for sx in (207.68,214.94,219.22,223.57,230.454):
        for y in [21.63,28.37]:
            if sx==219.22:continue
            m.pole(sx,y,.116,.467,16.26,PILLAR,18)
            m.pole(sx,y,.138,.487,.286,'bcb295',18)
            if y>25.:
                m.box(sx,28.853,1.24,.412,.074,2.81,'8e7955')
                for z in seq(1.49,3.76,8):m.box(sx,28.896,z,.197,.015,.147,'524932')
        m.box(sx,25.14,7.39,.482,8.16,.437,'ddd1b5')
    deck(m,rect(left,20.83,right,29.44),8.42,'799782')
    for y in (20.81,29.445):balustrade(m,(left,y),(right,y),8.42)
    m.box(CX,29.48,7.353,right-left,.424,1.167,'72917c')
    m.box(CX,29.47,7.308,24.35,.516,.102,'cec1ac')
    for xx in (214.94,223.57):
        for z in (7.12,15.7):m.box(xx,25.268,z,1.164,7.74,.315,'d3c9b5')
    top=rect(left,19.61,right,29.72)-union([rect(u,21.52,u+5.52,27.8) for u in (208.31,216.44,224.59)])
    deck(m,top,16.84,'9caa78')
    for y in (19.57,29.76):balustrade(m,(left,y),(right,y),16.84)
    for sx in (207.98,214.63,215.37,223.04,223.81,230.36):
        m.box(sx,24.64,16.021,.413,9.43,.32,'d3cfbc')
    for sx in seq(208.,231.,7):m.box(sx,28.57,7.58,1.37,.232,.095,'e5ebd6')
    # The curved emblem sits proud of the fascia. The script is a type approximation.
    for u in (0,.081):
        c='8f391e' if u==0 else 'ef6c29'
        sign(m,'dream','梦想',CX-2.681,29.827+u,7.406,2.526,1.436,(-1,0),c,kai=True)
        sign(m,'takeoff','启航的地方',CX+1.412,29.827+u,7.501,5.356,1.067,(-1,0),c)
    for side in (-1,1):
        for row in range(3):
            def wing(t,d):
                return (CX+side*(4.262+2.0*t),29.93,7.484+.317*row+.412*t**3-.111*sin(pi*t)+d*.239*(1.-t**4))
            for j in range(8):
                t=j/8;f=(j+1.)/8
                m.face([wing(t,0),wing(f,0),wing(f,1),wing(t,1)],'ed6b2c','fabric')


def inscription(m):
    """Uneven crown with a flatter south face to take the carved inscription."""
    x,y=CX+.28,45.448
    m.surface(disk(x,y,4.88,25),.209,'lawn','c1e793')
    for k in range(126):
        a=k*2*pi/126.
        m.box(x+4.88*cos(a),y+4.88*sin(a),.185,.117,.251,.119,'afa38c',angle=a)
    # Superellipse sections with weathered, asymmetrical shoulders.
    rng=random.Random(540)
    rings=[]
    for j,(z,rx,ry,drift) in enumerate([(.142,2.04,1.08,0),(.536,2.26,1.17,.014),
                                        (1.451,2.19,1.17,-.036),(1.981,1.92,.941,-.192),(2.278,1.35,.59,-.161),(2.329,.571,.24,.153)]):
        def shape(d):return math.copysign(abs(d)**.468,d)
        row=[]
        for a in seq(0.,2*pi,32):
            cx=rx*shape(cos(a))
            cy=ry*shape(sin(a))
            dz=rng.uniform(-.075,.075)+j*(.0135*cx+.0095*cy)
            flat=cy>0 and abs(cx)<1.85 and j in (1,2)
            row.append((x+drift+cx+rng.uniform(-.042,.062),y+(ry if flat else cy+rng.uniform(-.04,.04)),z+dz))
        rings.append(row[:32])
    for j,row in enumerate(rings[:-1]):
        top=rings[j+1]
        for i in range(32):
            q=(i+1)%32
            p=[row[i],row[q],top[q],top[i]]
            m.tile(p,tint('ffc556',rng.uniform(.971,1.026)),'rock',math.dist(row[i],row[q])*.43,math.dist(row[i],top[i])*.43,(i*.083)%1,j*.234)
    for i,q in enumerate(rings[-1]):m.face([q,rings[-1][(i+1)%32],(x+.26,y,2.421)],'f5bf72')
    for dz,dy,c in [(0,.012,'67281d'),(.017,.023,'b02925')]:
        sign(m,'gorge','工大创谷',x+.29,y+1.174+dy,.961+dz,2.813,.82,(-1,0),c,kai=True)
    for px,py in [(-3.,.7),(3.41,1.52),(.38,4.21)]:
        m.box(x+px,y+py,.202,.285,.29,.085,'746e60')
        m.box(x+px,y+py,.282,.423,.111,.282,'544f44')
        m.box(x+px,y+py-.06,.316,.377,.035,.188,'ded9b1')

def create(sc):
    m=Mesh('02 教学楼','工大创谷 · 教三教五连廊')
    for side in (False,True):stair_corner(m,side)
    gate(m)
    shade_sails(m)
    apron=rect(185.,10.34,253.63,56.)|rect(211.88,54.,226.63,59.1)
    paved(apron)
    reserve(apron.buffer(.57))
    reserve(rect(202.,-10.62,236.21,29.62))
    m.surface(apron,.176,'walk','fcf2e0')
    for xx in (188.74,201.86,236.53,249.87):
        m.surface(rect(xx-.148,34.62,xx+.148,55.97),.184,'walk','bcbbab')
    for x in (187.9,238.38):
        for y in (37.41,38.08):m.box(x+3.5,y,.184,7.47,.081,.014,'e8bb4e')
    for x,y in [(196.41,43.42),(193.14,54.14),(242.11,41.96),(234.58,54.49)]:
        tree(x,y,'broad',1.225,.132)
    m.surface(rect(228.44,42.3,228.578,53.81),.202,'walk','ffd03f')
    inscription(m)
    sc.finish(m)
    sc.poi('工大创谷',CX,32.,5.8,44,.32,.194,'教学区','教三 教五 创新创业中心 梦想启航的地方')
