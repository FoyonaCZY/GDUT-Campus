"""Innovation A/B, from the road on the north edge of the teaching campus.

The two tower polygons, B[3] and B[8] fix the level link, and the slightly
offset B[49] continues across the road. Bridge storeys, finish breaks and
pier radii are estimated from the open bays seen from the west.
"""
from frontage import *
import pavement

STONE='d7d3c4'
DARK='414a4a'
SOFFIT='e1dccd'
FH=4.18
HEIGHT=8*FH

def gable(f,w):
    # Narrow window bands in a deep stone reveal. Long blank corner at A.
    edge=min(w*.387,4.21)
    length=w-edge
    f.block(w*.5-edge*.5,-.059,FH-.282,edge,.371,HEIGHT-FH+.653,STONE,True)
    for k in range(1,8):
        z=k*FH
        f.block(-edge*.5,-.116,z-.113,length,.483,1.375,STONE,True)
        f.block(-edge*.5,-.117,z+3.073,length,.483,1.012,STONE,True)
        count=max(1,round(length/5.992))
        for j in range(count):
            a=-w*.5+j*length/count
            space=length/count
            center=a+space*.5
            f.m.wall(f.p(center+space/2-.116,-.069),f.p(center-space/2+.116,-.069),z+1.19,1.9,'e0e3db','glazing',-.25,1.,.25*(1+(j+2*k)%4))
            for side in (-1,1):
                f.block(center+side*(space*.5-.166),-.086,z+1.157,.34,.417,1.997,STONE)
            for dx in (-.364,-.181,0,.181,.364):
                f.block(center+dx*space,-.023,z+1.211,.047,.113,1.866,DARK,mat='extrusion')
            f.block(center,-.004,z+2.558,space-.65,.083,.061,'434944')
            f.block(center,.115,z+1.179,space-.46,.292,.108,'aba89a')
        for j in range(4):
            f.block(w*.5-edge*.5,.135,z+.997*j,edge,.021,.022,'b9b29d')

def ribbon(f,w,n):
    # Full-height glazing and recessed galleries above the square.
    for k in range(n):
        z=k*FH
        # The lowest row is broken at the door openings and slightly recessed.
        v=-.568 if k else -1.61
        f.m.wall(f.p(w*.5-.126,v),f.p(-w*.5+.126,v),z+.197,FH-.216,'e1e6e5','glazing',-w/14.146,.5,.268*(k%4))
        if k==0:
            for u in seq(-w*.5+.161,w*.5-.161,max(3,round(w/1.457))):
                f.block(u,v+.069,.216,.058,.135,3.624,'526062')
            for h in (.374,2.729,3.636):f.block(0,v+.072,h,w,.133,.059,'495657')
            f.block(0,v+.041,.151,w,.306,.254,'90978e')
        else:
            f.block(0,v-.136,z+.156,w,.132,FH-.149,'4a5352',True)
        f.block(0,.051,z-.381,w+.202,1.57,.627,'cac9c1',True)
        f.block(0,.842,z+.157,w+.178,.09,.127,'ebe8dc')
        f.block(0,.747,z-.396,w+.19,.174,.046,'aaa79b')
        if k:
            f.block(0,-.296,z+.868,w,.114,.081,'56625b')
            for h in (.354,.579,.822):f.block(0,.269,z+h,w,.051,.036,'717873')
    for t in seq(-w/2+.58,w/2-.58,round(w/7.975)):
        f.block(t,-.299,.152,.726,1.296,HEIGHT-.134,'e1ddd1',True)
        f.block(t,.361,5.104,.037,.041,HEIGHT-5.873,'a5a59e')
        if t<w/2-3.:
            for u in (t+1.616,t+3.218,t+4.821,t+6.433):
                if u<w/2:f.block(u,-.511,FH+.198,.062,.134,HEIGHT-FH-.205,'546264')
        f.block(t,-.296,.163,.793,1.353,.374,'a7aba2')
    for u in (-w*.488,-w*.409,w*.412,w*.489):
        f.block(u,.12,.164,.861,1.721,HEIGHT-.134,'e8e5d9',True)
        f.block(u,.974,FH,.353,.087,HEIGHT-FH,'c4c2b4')
        f.block(u,.983,HEIGHT-1.327,.53,.134,.581,'c5b176')
        f.glow(u,1.069,HEIGHT-1.054,.354,.023,.144)
    f.block(0,.103,HEIGHT-.516,w+.322,2.034,1.18,'e0dccf',True)

def tower(sc,m,g,wing):
    prepare()
    g=clean(g.simplify(.305))
    register(g)
    d=Mesh(TRIM_LAYER,'创新科技楼'+wing+' · 遮阳、窗收口与柱脚')
    # No interior open space is filled across the two independent tower footprints.
    m.poly(g,FH-.375,'c7c5ba',flip=True)
    m.poly(g,HEIGHT+.447,'b2b2a9','roof',8.61)
    m.poly(g,HEIGHT-.441,'c1bfb1',flip=True)
    open_side=rect(343.,-194.,376.,-161.88)
    edge_columns(m,dil(g,-1.296),.024,FH-.384,7.923,.344,SOFFIT,True,open_side)
    for a,b,length,v in edges(g):
        if length<.16:continue
        right=((a[0]-b[0])/length,(a[1]-b[1])/length)
        mid=at(a,b,.5)
        f=Front(m,d,*mid,right,0)
        if v[1]>.925 and length>25.:
            ribbon(f,length,8)
        elif abs(v[0])>.928 and 350.6<mid[0]<368.7 and length>13.:
            gable(f,length)
        else:
            # Short stair risers and corner returns are solid.
            if length<7.33:
                m.wall(a,b,FH-.341,HEIGHT-FH+.732,STONE,'clad',max(1,length/4.),7)
            else:
                m.wall(a,b,FH-.315,HEIGHT-FH+.577,'ece9df','office',
                       max(.25,round(length/3.51)*.25),7)
                for k in range(1,9):
                    f.block(0,-.043,FH*k-.377,length+.04,.608,.539,STONE,True)
                    f.block(0,.272,FH*k-.375,length,.067,.127,'c0bcaf')
                for i in seq(-length*.5+.467,length*.5-.467,round(length/5.711)):
                    f.block(i,.169,FH-.344,.422,.57,HEIGHT-FH+.643,'d3cebb',True)
        m.beam(a,b,HEIGHT-.352,.731,.896,'ddd9cb')
        if length>5:
            rail(m,a,b,HEIGHT+.542,.91,'9d9f9c')
    # The laboratory buildings have a service core but retain their sheltered approach.
    x,y,X,Y=g.bounds
    for cx in seq(x+12,X-12,max(1,round((X-x)/46.))):
        room=rect(cx-4.54,y+3.35,cx+4.54,Y-6.4)&dil(g,-2.179)
        if not room.is_empty:
            m.prism(room,.031,FH-.403,'d7d3c4','b8b3a3')
    for x,y in ([(368.79,-166.97),(369.19,-181.27),(369.19,-188.78),
                 (374.517,-164.771),(375.738,-180.131)] if wing=='A' else
                [(350.831,-172.151),(350.943,-182.731),(350.411,-190.44),(344.372,-182.031)]):
        m.pole(x,y,.146,.429,3.73,SOFFIT,16)
        d.pole(x,y,.141,.444,.118,'888b81',16)
    for s in (-1,1):
        x=373.872 if wing=='A' else 345.186
        f=Front(m,d,x,-173.26,WEST if wing=='A' else EAST,.155)
        u=s*4.182
        f.block(u,-.679,.002,7.677,.296,3.687,'617477',True)
        f.poster(u,-.497,.114,7.442,3.527,'glazing','e4e5df',.472)
        for t in seq(-3.738,3.738,6):
            f.block(u+t,-.413,.04,.082,.094,3.626,'374647')
        f.block(u,-.395,2.704,7.528,.12,.083,'424a48')
        f.glow(u,-.194,3.213,3.857,.125,.048,False)
        f.fixture(u,1.526,3.018,False)
    paved(dil(g,3.727))
    sc.finish(d)
    return HEIGHT

def links(sc):
    prepare()
    m=Mesh('04 科技楼','创新科技楼 · 双层挑空连桥',cad='3,8')
    d=Mesh(TRIM_LAYER,'创新科技楼 · 入口字、井字梁和庭灯')
    link=clean(B[3]|B[8])
    # The lower platform joins the north end of the raised teaching walks.
    # The side arm turns south, leaving a continuous open arcade at grade.
    m.prism(link,4.4,.85,STONE,'d3cfc4',bottom=True)
    m.surface(link,5.259,'walk','e3dcc9')
    for z in (5.25,2*FH,4*FH,6*FH):
        if z>5.26:
            slab=rect(351.873,-177.488,367.532,-170.297)
            m.prism(slab,z-.622,.622,STONE,'d5d0c1',bottom=True)
        for y in (-177.306,-170.318):
            m.box(359.726,y,z-.631,15.514,.47,1.72,STONE,'e3dece')
            d.box(359.726,y,z+1.077,15.593,.536,.079,'b8b5ab')
            d.box(359.726,y,z-.688,15.593,.494,.067,'aaa89c')
        for x in [355.343,362.413]:
            d.box(x,-173.893,z-.951,.363,6.891,.345,'dcd7c9')
            for sx in (x-1.858,x+1.722):
                d.box(sx,-173.388,z-.689,.723,.718,.129,'b5b5a8')
                d.box(sx,-173.388,z-.721,.458,.449,.044,'fcf9ce',mat='west_strip')
                if z<17.:m.meta.setdefault('soffit',[]).append([sx,round(z-.858,3),-173.388,'warm'])
    # Individual circular supports align through all storeys.
    for y in (-171.168,-176.581):
        for x in (353.269,359.97,365.947):
            m.pole(x,y,.124,.481,HEIGHT-.79,'e5dfcb',16)
            d.pole(x,y,.147,.504,.146,'a3a499',16)
            for z in (5.25,8.36,16.72,25.08,33.44):
                d.pole(x,y,z-1.039,.526,.37,'ded8ca',16)
    # Sky is visible in the coffers of the upper roof.
    for y in [-177.326,-173.951,-170.413]:
        m.box(359.91,y,HEIGHT-1.006,16.118,.686,1.518,'d9d2bf')
    for x in seq(352.155,367.19,9):
        m.box(x,-173.86,HEIGHT-.626,.451,7.476,.966,'dfd9c7')
    signboard=Front(m,d,359.711,-170.064,SOUTH,0)
    signboard.letters('创新科技楼',0,.101,8.035,6.489,.997,'a28253',True,kai=True)
    # Recessed downlights below each bridge face. The deeper portion stays
    # visibly open behind the column line.
    for z in (4.28,7.351,15.761,24.035):
        for u in (-4.19,.14,4.093):
            signboard.block(u,-2.519,z-.228,3.021,3.429,.132,'e9dfc5',mat='连桥浅顶')
            signboard.fixture(u,-2.113,z-.307,True)
    signboard.fixture(2.737,2.317,6.732,True)
    for k in range(9):
        signboard.block((k-4)*1.686,.006,7.786,.013,.017,1.612,'b7ae9b')
    # A narrow bevel makes the A sign face the approach from the west.
    turn=Polygon([(361.391,-170.231),(365.86,-170.231),(365.86,-165.553)])
    m.prism(turn,4.398,.853,STONE,'d4cdbd',bottom=True)
    angle=math.atan2(4.678,4.469)
    f=Front(m,d,363.626,-167.891,(cos(angle),sin(angle)),0)
    f.block(0,.063,4.313,6.533,.491,1.967,'e0ddcf',True)
    f.block(0,.094,6.269,6.621,.525,.076,'cac7b7')
    f.fixture(0.,1.55,6.715,True)
    f.letters('A',-.404,.392,4.881,.842,.856,'997543',True)
    f.letters('座',.555,.392,4.883,.604,.527,'947749',True,kai=True)
    for x in (366.239,374.161):
        for y in (-162.528,-168.472):
            m.pole(x,y,.131,.347,4.35,'dcd9ce',16)
        for z in (5.478,5.776,6.043,6.326):
            d.rod((x,-162.016,z),(x,-165.829,z),.045,'a8aaa6',7)
    # Symmetrical supports are OUTSIDE both kerbs. B[49] remains overhead.
    for cx in (370.22,435.281):
        for y in (-155.796,-140.878):
            for x in (cx-3.623,cx+3.622):
                m.box(x,y,.117,.679,.814,4.49,'e1dcc7')
                d.box(x,y,.123,.764,.862,.218,'aca99b')
                d.box(x,y,4.177,.812,1.034,.439,'c6c1b4')
            m.box(cx,y,4.121,8.373,.746,.492,'dfd9c9')
        for x in (-2.872,0,2.872):
            d.box(cx+x,-148.36,4.313,.398,14.241,.32,'d6d2c5')
        for y in (-153.219,-148.39,-143.586):
            for x in (cx-1.479,cx+1.48):
                d.box(x,y,4.503,.416,1.753,.077,'dce2df',mat='west_strip')
            m.meta.setdefault('soffit',[]).append([cx,4.301,y,'cool'])
    # Light-coloured flagstones continue right under the lowest gallery.
    forecourt=rect(343.82,-193.206,375.141,-154.659)
    paved(forecourt);reserve(forecourt)
    m.surface(forecourt,.157,'plaza','d9d3bd')
    for x in seq(344.892,375.05,8):
        d.box(x,-167.193,.161,.026,24.347,.004,'88847a')
    for x,y in ((353.755,-165.541),(365.777,-160.17),(356.619,-184.718)):
        d.fitting(pavement.cover,x,y,.159,.273,.813)
    # Short ramp with a rail on each side, seen at the left of the filmed view.
    for s in (-1,1):
        x=348.942+s*1.391
        a=(x,-156.1);b=(x,-167.102)
        for dz in (.31,.944):
            d.rod((*a,.164+dz),(*b,1.036+dz),.032,'525f5e')
        for q in seq(0,1,27):
            m.pole(*at(a,b,q),.173+q*.878,.019,.944,'67716b',5)
    m.tile([(347.55,-167.1,1.036),(350.334,-167.1,1.036),
            (350.334,-156.1,.167),(347.55,-156.1,.167)],'d3cbbe','west_tile',.61,2.584)
    for x in (347.554,350.329):
        m.face([(x,-167.104,.161),(x,-167.104,1.035),(x,-156.101,.16)],'c4bfb4','fabric')
    m.box(348.938,-167.996,.156,2.79,1.796,.884,STONE)
    stairs(m,(343.278,-167.995),(347.566,-167.995),1.84,.174,1.036,2)
    sc.finish(m);sc.finish(d)
    sc.poi('创新科技楼连桥',360.037,-170.118,8.634,48.,-.418,.232,'科研区','创新科技楼 A座 B座 连廊')
    sc.landmarks[-1]['arrival']=[351.599,-151.912,.061,27.,16.7]

def parked(sc,cycles):
    rng=random.Random(239456)
    for a,b,sy,n in [(259.24,296.51,-159.64,40),(322.644,341.287,-159.715,21),
                       (353.417,357.66,-156.991,5),(367.943,372.665,-160.537,4)]:
        for j,x in enumerate(seq(a,b,n)):
            if j%7==6:continue
            k=rng.choice((0,0,0,1,2,3,4))
            sc.place(cycles[k],'11 单车与停车','单车',x+rng.uniform(-.064,.061),sy+rng.uniform(-.16,.16),
                     .16,pi/2+rng.uniform(-.27,.25),rng.uniform(.94,1.06))
