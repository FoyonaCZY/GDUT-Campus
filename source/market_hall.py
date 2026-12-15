"""East commercial centre, using the surveyed plot and south-facing photo.

The street has two inset wings and an open return behind the central sign.
The flight depth, landing and partition layout behind the columns are estimates.
Use solid stair surfaces and one cut slab in the common map, including Web.
"""
from math import dist
from shapely.geometry import box
from architecture import register, reserve, paved, dil, edges, headhouse, at, seq
from geometry import Mesh, tint
from frontage import Front, SOUTH, TRIM_LAYER, prepare
from menu_boards import lettering

X,Y=123.38,-516.34
BASE,UPPER,TOP=.159,4.50,8.715
OUT,RETURN=1.158,-2.872
BACK=-4.69
SPAN=2.36
POST=1.225
COUNT=13
IVORY='ede8d9'
METAL='a8adab'

def tube_guard(m,a,b,z,h=None,paint=IVORY):
    """Load-bearing balustrade. The posts sit on the deck or individual treads."""
    if h is None:h=z
    for t in seq(0.,1.,max(1,round(dist(a,b)/1.78))):
        x,y=at(a,b,t)
        bottom=z+(h-z)*t
        m.pole(x,y,bottom-.027,.034,1.102,paint,9)
        m.pole(x,y,bottom-.003,.066,.038,tint(paint,.693),10)
    for dz in (.203,.459,.729,1.068):
        m.rod((*a,z+dz),(*b,h+dz),.04 if dz>1 else .026,paint,9)

def flight(m,u,y1,y2,z1,z2):
    rise=(z2-z1)/COUNT
    run=(y2-y1)/COUNT
    for j in range(COUNT):
        start=Y+y1+run*j
        h=z1+(j+1)*rise
        m.box(X+u,start+run*.5,h-.191,SPAN,abs(run)+.001,.191,'a6a198','cdc4b5')
        m.box(X+u,start+.15*run,h-.005,SPAN-.021,.024,.008,'6a6c69')
    for side in (-1,1):
        x=X+u+side*SPAN*.5
        # A sloping concrete cheek encloses the underside of the flight.
        ring=[(x,Y+y1,z1-.339),(x,Y+y2,z2-.339),(x,Y+y2,z2-.005),(x,Y+y1,z1-.005)]
        m.face(ring if side*run>0 else ring[::-1],'a29d92')
        a=(x-side*.046,Y+y1+.056*(1 if run>0 else -1))
        b=(x-side*.046,Y+y2)
        tube_guard(m,a,b,z1+.06,z2+.06,'6a7373')
    a=X+u-SPAN*.5;b=a+SPAN
    pts=[(a,Y+y1,z1-.339),(b,Y+y1,z1-.339),(b,Y+y2,z2-.339),(a,Y+y2,z2-.339)]
    m.face(pts if run<0 else pts[::-1],'c0b7a8')

def steps(m):
    z=(BASE+UPPER)*.5
    flight(m,POST,OUT,RETURN,BASE,z)
    landing=box(X-2.47,Y+BACK,X+2.47,Y+RETURN)
    m.prism(landing,z-.303,.303,'aea697','ccc2b1',bottom=True)
    for x in (X-2.388,X+2.388):
        tube_guard(m,(x,Y+BACK+.051),(x,Y+RETURN),z,paint='6a7373')
        m.pole(x,Y+BACK+.151,BASE,.085,z-BASE-.287,'b8b2a9',12)
    tube_guard(m,(X-2.388,Y+BACK+.051),(X+2.388,Y+BACK+.051),z,paint='6a7373')
    flight(m,-POST,RETURN,OUT,z,UPPER)
    for x in (X-2.568,X+2.568):
        tube_guard(m,(x,Y+BACK-.098),(x,Y+OUT+.032),UPPER,paint=METAL)
    tube_guard(m,(X-2.568,Y+BACK-.098),(X+2.568,Y+BACK-.098),UPPER,paint=METAL)
    tube_guard(m,(X-.032,Y+OUT+.042),(X+2.568,Y+OUT+.042),UPPER,paint=METAL)

def glazing(p,x,y,z,w,h,n,back):
    # Shadow box behind the clear outer glass. The coloured inner panels do
    # not occupy the open well between the two flights.
    p.block(x,y-.12,z,w,.171,h,'2f393d',True)
    for k in range(n):
        a=x-w*.5+(k+.5)*w/n
        p.block(a,y-.022,z+.047,w/n-.051,.047,h-.105,back)
    for k in range(n+1):
        p.block(x-w*.5+k*w/n,y+.023,z,.057,.089,h,'313b42',mat='extrusion')
    for dz in (.034,h-.038):
        p.block(x,y+.027,z+dz,w+.056,.095,.072,'303a40',mat='extrusion')
    p.pane(x,y+.043,z+.059,w-.047,h-.125,False)
    p.block(x,y+.059,z-.036,w+.185,.237,.073,'817e70')

def fit(m,d):
    p=Front(m,d,X,Y,SOUTH,0.)
    for side in (-1,1):
        x=11.465*side
        for z in (BASE,UPPER):
            p.block(x,-1.136,z,12.735,.202,3.82,'c8c6ba',True)
            p.poster(x,-1.026,z+.02,12.684,3.791,'entry_plaster','eeeef2',4.173)
            sun=side>0 and z==UPPER
            glazing(p,x,-.985,z+.917,7.179,1.746,6,'a79d59' if sun else '263943')
            if sun:lettering(p,'SUNSHINE',x,-.897,z+1.566,3.845,.412,'f7e4ae')
        p.block(4.706*side,1.989,BASE,.624,.678,4.075,'d79b24',True)
        for du in (-.303,.303):
            p.block(4.706*side+du,2.317,.221,.021,.022,3.569,'f6c959')
        # Finish the partition at the centreline of the jamb, behind
        # the wing pier. Extending it to the slab edge pinches the walk
        # down to 53 cm between the wall and the inside of the return rail.
        p.block(5.088*side,-3.15,.154,.174,6.34,8.35,'d5d1c4',True)
        p.block(5.08*side,.215,4.474,.493,.683,3.983,'dedbcd',True)
        for z in (UPPER,TOP):
            tube_guard(m,(X+side*5.141,Y+1.632),(X+side*17.797,Y+1.632),z)
            tube_guard(m,(X+side*5.141,Y+1.632),(X+side*5.141,Y+2.324),z)
        for u,col in [(side*6.07,'9e4235'),(side*15.8,'ece8db')]:
            p.rod((u,-.85,BASE),(u,-.85,TOP-.264),.064,col,12)
            for z in (.367,2.913,5.217,7.336):
                p.rod((u,-.852,z),(u,-.852,z+.083),.079,'878177',10)
                p.block(u,-.927,z+.038,.033,.161,.038,'83837b')
        p.glow(x,.376,4.037,1.437,.121,.022,False)
    for z in (UPPER,TOP):
        tube_guard(m,(X-5.141,Y+2.324),(X+5.141,Y+2.324),z)
    # The rear wall is 8.54 m behind the sign. The first bay on each side
    # is a landing and the rear light well stays visible through both levels.
    p.block(0,-6.129,.143,10.21,.224,8.352,'dcd6c9',True)
    for z in (BASE,UPPER):
        glazing(p,.018,-5.802,z+.143,6.635,2.982,6,'314044')
        p.glow(0,-5.26,z+3.413,2.959,.168,.051,False)
        p.block(0,-5.781,z+3.475,8.329,.723,.132,'b7afa1')
    # Actual projecting sign and the four smaller storefronts on the eave.
    p.block(0,2.411,3.407,10.184,.198,1.108,'d89715')
    for depth,ink in ((2.518,'896031'),(2.548,'fff7df')):
        lettering(p,'东区商业中心',0,depth,3.625,7.124,.682,ink)
    shops=[(-10.322,5.927,'飞达眼镜 101 快印','245e91'),
           (-5.33,3.924,'图文广告','973e35'),(-1.313,3.916,'布克造型','215e98'),
           (2.826,4.093,'电脑手机维修中心','a2272b'),
           (11.467,12.686,'SUNSHINE  西亚兴安生活超市','be7c41')]
    for x,w,title,c in shops:
        y=1.827 if abs(x)>6 else 2.438
        p.block(x,y,7.622,w,.214,1.074,'d6d0bc')
        p.block(x,y+.115,7.677,w-.084,.044,.951,c)
        lettering(p,title,x,y+.149,7.914,w*.898,min(.58,w*.891/len(title)),'fff5de')
    # Close the two equipment rooms underneath the side galleries.
    # The service door and the machine are both recessed into actual bays.
    for side in (-1,1):
        p.block(side*3.761,-2.942,BASE,2.395,3.902,3.903,'dfdccc',True)
        p.block(side*4.739,-.702,BASE,.419,1.165,3.89,'d4d1c4',True)
        p.block(side*2.699,-.704,BASE,.228,1.169,3.89,'e1dacb',True)
        p.block(side*3.735,-.673,2.916,2.167,1.136,1.155,'cecdc5',True)
        p.block(side*3.735,-.081,3.374,1.626,.065,.428,'424745')
        for j in range(9):
            p.block(side*3.735,-.037,3.393+.048*j,1.624,.084,.013,'8e908a')
        p.block(side*3.775,-.313,2.339,1.951,.209,.593,'dfdbce')
        p.block(side*3.735,-.196,.173,2.148,.287,.148,'92857a',True)
    p.block(-3.673,-.591,.275,2.126,.431,2.292,'dbd9cb',True)
    p.block(3.668,-.914,.179,2.112,.117,2.359,'dbd9cb',True)
    p.block(-3.551,-.327,BASE,1.057,.201,2.572,'363b3c',True)
    p.block(-3.544,-.196,BASE+.036,.959,.093,2.399,'585c5b')
    p.block(-3.89,-.109,1.071,.037,.063,.417,'b9b9b2',mat='extrusion')
    p.block(3.562,-.53,BASE,1.169,.733,2.081,'982a35',True)
    p.block(3.562,-.147,.561,1.017,.062,1.414,'2e3532')
    p.poster(3.562,-.109,.596,.958,1.301,'counter','f8f6ec',.321)
    p.pane(3.562,-.094,.576,1.002,1.399,False)
    p.block(3.562,-.13,.312,.72,.112,.141,'4a3831')
    p.glow(3.562,-.134,2.064,.979,.044,.092,False)

def build(sc,m,g):
    prepare()
    register(g)
    d=Mesh(TRIM_LAYER,'东区商业中心 · 檐廊与店招')
    # Keep the curved service yard of plot 56 and its actual two setbacks.
    outline=g.simplify(.12)
    for a,b,length,n in edges(outline):
        if min(a[1],b[1])>=-517.315:continue
        for z,h in ((BASE,3.968),(UPPER,3.854)):
            m.wall(a,b,z,h,'d7d7d1','clad',length/5.07,1.)
            if length>6.4:
                m.beam(a,b,z+3.47,.084,.077,'c8c5b8')
    front=box(X-18.2,Y-2.08,X+17.917,Y+1.74).union(box(X-5.173,Y-2.,X+5.173,Y+2.396))
    floor=outline.union(front)
    opening=box(X-2.494,Y+BACK-.027,X+2.494,Y+OUT)
    assert floor.contains(opening) and floor.is_valid
    m.prism(floor,.072,BASE-.072,'beb9ae','cfcdc3')
    m.prism(floor-opening,UPPER-.437,.437,'dedbcd','cecabf',bottom=True)
    m.prism(floor,TOP-.411,.411,'e8e7df','d5d1c6',bottom=True)
    for a,b,distance,normal in edges(floor):
        if min(a[1],b[1])<-517.315 and distance>4:
            tube_guard(m,a,b,TOP)
    steps(m)
    fit(m,d)
    # A flush apron and a course of red brick separate the grey forecourt
    # from the road. Keep the crosswalk level with both ends of the kerb.
    m.poly(box(105.11,-513.918,141.23,-511.019),.165,'f4f2e8','salt_granite',3.61)
    m.poly(box(105.11,-511.018,141.23,-508.886),.159,'e4c7b9','west_brick',2.603)
    for i in range(39):
        u=105.525+i*.927
        m.box(u,-508.871,.061,.919,.186,.105,'beb9a9','d6d0bf')
    for u,w in [(109.863,6.34),(116.56,3.625),(131.628,3.71),(138.614,4.815)]:
        for y in (-510.959,-509.168):
            d.box(u,y,.161,w,.045,.006,'d9b250')
        for x in (u-w/2,u+w/2):
            d.box(x,-510.069,.161,.042,1.829,.006,'cea64f')
    for u in (108.338,116.85,128.36,136.028):
        for z,r,h in ((.159,.211,.046),(.205,.144,.163),(.368,.86*.144,.062)):
            d.pole(u,-510.926,z,r,h,'999893',16)
        d.pole(u,-510.926,.393,.064,3.708,'cdcfc7',12,.043)
        d.box(u,-510.846,3.905,.483,.037,.511,'315579')
        sign=Front(m,d,u,-510.828,SOUTH,0)
        lettering(sign,'P',0,.017,3.997,.221,.315,'f9f7f0')
        d.rod((u-.276,-510.925,4.472),(u+.276,-510.925,4.472),.033,'a5b0b0',8)
        d.pole(u,-510.925,4.078,.043,.383,'c9cdc6',10)
    headhouse(m,dil(outline,-1.31),TOP,'d7d3c6')
    sc.finish(m);sc.finish(d)
    paved(box(X-18.76,Y-1.19,X+18.04,Y+5.55))
    reserve(box(X-5.401,Y-2.,X+5.42,Y+5.51))
    sc.poi('东区服务中心',X,-520.3,4.37,46.,.245,.34,'生活东区','东区商业中心 东区超市 西亚兴安')
    sc.landmarks[-1]['arrival']=[round(X+POST,3),round(Y+8.787,3),.061,0.,9.]



def bikes(sc,models):
    # The two parked groups in the balcony view. Never place a bicycle
    # on the kerb, in the stair approach or through a signpost.
    import random
    rng=random.Random(56041)
    for a,n in ((107.14,7),(115.43,5),(130.208,5),(136.673,6)):
        for j in range(n):
            x=a+j*.686+rng.uniform(-.054,.054)
            if min(abs(x-p) for p in (108.338,116.85,128.36,136.028))<.363:continue
            sc.place(models[rng.choice([0,0,0,2,2,2,1,4])],'11 单车与停车','单车',
                     x,-510.084+rng.uniform(-.089,.081),.16,
                     1.42+rng.uniform(-.125,.121),rng.uniform(.947,1.018))
