"""Continuous exterior walk from the Innovation Valley to the north road.

Coordinates are metres, positive x east and positive y south. One flight
pair rises to the shared platform. The blue-column lawn is on that platform.
The planted court outside the west glass guard is one floor below it.
"""
from geometry import rect,seq,Mesh
from layout import paved,reserve
from frontage import Front,WEST,NORTH,SOUTH
from shop_fittings import door_pull
from entrances import slim_stair

LEVEL=3.32
CAFE=(199.73,-77.16)
FUSION=(238.73,-72.82)
GLASS_X=199.751
GATE_Y=-135.53
INK='4d6d60'
TRIM='819070'
STONE='d6ceba'

def side_deck(m,x,lo,hi):
    # The outer edge is open to the transverse link at the turn.
    # Span the expansion joint beside the white membrane roof.
    edge=rect(x-1.981,lo,x+1.981,hi)
    if x>219:
        edge|=rect(234.68,-54.46,x,hi)
    else:
        edge|=rect(x,-54.46,203.82,hi)
    m.prism(edge,LEVEL-.368,.363,'b4b49b',False,bottom=True)
    m.poly(edge,LEVEL-.002,'b5af9f','stone',4.5)
    for off in (-1.807,1.807):
        m.box(x+off,(lo+hi)*.5,LEVEL+.001,.082,hi-lo,.006,'777263')

def east_end(m,d):
    # East side of the passage. Looking north, the glass is on the right.
    # The lettering and the centre windows share the same front plane.
    f=Front(m,d,*FUSION,WEST,LEVEL)
    width=14.856
    f.block(0,-.261,.061,width,.211,3.445,'3b4444',True)
    f.poster(0,-.132,.167,width-.12,2.422,'glazing','61716e',1.25)
    f.block(0,.046,2.646,width,.379,.814,'e2e3df',True)
    f.letters('创新创业学院',-3.127,.276,2.844,3.826,.442,'2b333b',True)
    f.letters('融合中心',3.346,.276,2.844,2.047,.435,'28313b',True)
    f.rod((-5.543,.246,3.042),(-5.543,.317,3.042),.278,'9e3337',22)
    f.rod((-5.543,.319,3.042),(-5.543,.328,3.042),.185,'f3e8df',22)
    for x in (-7.337,-.043,7.337):
        f.block(x,.084,.0,.615,.543,2.727,'d3cbb7',True)
        f.block(x,.115,.021,.645,.564,.109,'afa893')
    for bay in (-3.69,3.69):
        for i in range(6):
            x=bay+(i-2.5)*1.104
            f.pane(x,.063,.125,1.076,2.497,True)
            if bay>0 and i in (0,4,5):
                for j in range(8):
                    f.block(x-.478+.136*j,-.064,.207,.085,.039,2.309,
                            'a19284' if j%3 else 'c3b6a1')
            f.block(x,.121,1.066,1.078,.014,.103,'70a6b6')
            for t in (-.272,.082,.359):
                f.block(x+t,.133,1.095,.119,.006,.025,'d7e5e5')
            if bay<0 and i in (2,3):
                f.fit(door_pull,x+(.462 if i==2 else -.462),.149,.759)
        for u in seq(-3.314,3.314,6):
            f.block(bay+u,.083,.084,.056,.109,2.604,'252c2f')
        for z in (.083,2.022,2.606):
            f.block(bay,.099,z,6.688,.088,.059,'232a2f')
    for v in (.53,1.846):
        f.block(-3.717,v,.005,3.426,1.317,.012,'706e64')
    f.block(0,1.907,3.422,18.991,4.843,.369,'edeae1',True)
    for u in seq(-8.71,8.84,8):
        f.glow(u,2.379,3.371,1.396,.05,.053,False)
    for x in (-6.177,-1.181,3.983,7.374):
        f.fixture(x,2.261,3.161,False)
    # Blue blades either side of the path. Actual characters seen on the
    # adjacent columns are kept separate from the estimated bay dimensions.
    for x,side,n in [(238.577,1,'教学三号楼'),(234.73,-1,'教学六号楼')]:
        face=Front(m,d,x,-65.24,SOUTH,LEVEL)
        face.block(0,.048,1.552,.834,.067,.222,'26557b')
        face.letters(n,-side*.067,.092,1.596,.566,.113,'e6edf0')
        face.d.face([face.point(.344*side,.097,1.67),face.point(.272*side,.097,1.618),
                     face.point(.272*side,.097,1.722)],'e9f2f4','fabric')

def column_lights(m,d):
    # Suspended linear lighting follows the colonnade. The green stair spans
    # the arm of the T, the walking surface beneath it stays at the same height.
    for x,lo,hi in ((236.74,-64.911,30.416),(201.861,-124.242,-80.347)):
        w=3.882
        m.box(x,(lo+hi)*.5,LEVEL+3.393,w,hi-lo,.191,'dcd9d0')
        count=round((hi-lo)/4.66)
        for i,t in enumerate(seq(lo+1.28,hi-1.36,count)):
            d.box(x,t,LEVEL+3.277,w,.183,.138,'d5d0bf')
            d.box(x,t+.389,LEVEL+3.327,1.507,.105,.044,'afb1ae')
            d.box(x,t+.389,LEVEL+3.291,1.402,.066,.042,'e5edeb',mat='west_strip')
            m.meta.setdefault('soffit',[]).append([x,LEVEL+2.98,round(t+.384,3),'cool'])
            if x>230. and (t>0. or -35.<t<-15.):
                # Glazed corridor end and sill on the wall facing the awnings.
                d.box(x+2.096,t,LEVEL+1.681,.041,3.927,1.35,'404b4c')
                for k in range(5):
                    d.box(x+2.049,t-1.927+.963*k,LEVEL+1.67,.068,.038,1.398,'343b3d')
                d.box(x+2.062,t,LEVEL+1.593,.182,3.974,.086,'ded8ca')
    # Wrap the actual piers on the lawn side. Another row beside the
    # glass would occlude the garden when turning left.
    for t in seq(-111.42,-84.37,3):
        d.box(203.35,t,LEVEL+1.02,.498,.528,1.141,'244883')
        for j in range(6):
            d.box(203.35,t+.27,LEVEL+1.164+j*.154,.31,.014,.021,'83afdc')
            d.box(203.097,t,LEVEL+1.181+j*.154,.011,.329,.018,'749cc6')
    for x in (214.844,224.01):
        for y in (-85.784,-93.718,-102.541,-110.681):
            d.box(x,y,LEVEL+3.328,1.373,.097,.062,'e0dfda',mat='west_strip')
            m.meta.setdefault('soffit',[]).append([x,LEVEL+2.82,y,'cool'])
    # Keep the level connection open at the north end. Light through the
    # clerestory defines the difference between beam and wall.
    for y in (-118.542,-122.57,-126.941):
        d.box(218.94,y,LEVEL+3.521,23.711,.145,.265,'e0ddd2')
        for x in (206.774,211.57,219.271,226.68,231.35):
            d.box(x,y+.252,LEVEL+3.574,1.558,.087,.068,'e6ede8',mat='west_strip')
            m.meta.setdefault('soffit',[]).append([x,LEVEL+3.258,y+.276,'cool'])
    for y in (-84.535,-90.851,-97.89,-105.596,-111.546):
        for x in (207.659,226.894):
            m.meta.setdefault('soffit',[]).append([x,LEVEL+2.87,y,'warm'])
    # Marker boards face the walking line, clear of the path.
    for sy in (-112.799,-66.85):
        for x in (202.946,235.064):
            d.box(x,sy,LEVEL+1.106,.444,.638,1.49,'2e5684')
            for j in range(11):
                d.box(x,sy+.325,LEVEL+1.448+j*.081,.315,.012,.009,'9dbbca')
    for y in (-30.27,-7.92,2.76):
        d.box(235.053,y,LEVEL+.078,.554,1.718,.346,'995735')
        d.box(235.053,y,LEVEL+.39,.615,1.749,.059,'bc7146')
    # Offset the last row of orange barriers from the northbound corridor.
    for x in (200.786,202.427,205.658):
        for u in (-.617,.617):
            m.box(x+u,-124.21,LEVEL,.061,.074,.741,'c15832')
        for z in (.294,.733):m.box(x,-124.21,LEVEL+z,1.319,.063,.058,'c65b36')

def upper_walk(m,d):
    from innovation_court import balustrade
    from garden_details import garden_gallery
    from court_kiosk import kiosk
    # Central slab edges meet the existing white shelters at y=-54.43.
    # The walkway does NOT descend at the foot of the paired stairs.
    body=rect(203.72,-130.43,234.79,-54.428)
    reserve(body.buffer(.38));paved(body)
    m.prism(body,LEVEL-.371,.365,'a9a492',False,bottom=True)
    m.poly(body,LEVEL,'ebe8dd','west_tile',4.318)
    side_deck(m,236.756,-130.438,11.738)
    side_deck(m,201.747,-130.438,11.738)
    # End-of-wing slab on the inner side of each gallery.
    for c in (201.75,236.75):
        for y in (10.697,-16.769,-33.31,-63.21,-83.4,-112.67):
            d.box(c,y,LEVEL+.014,3.876,.183,.015,'807b6d')
    for x in (207.33,225.77):
        # Paired stairs face the vaults, rising AWAY from the arrival.
        centre=x+2.208
        slim_stair(m,(centre,-57.921),(centre,-73.66),4.272,LEVEL,8.42,'bdb9aa',INK)
        for side in (-1,1):
            sx=centre+side*2.153
            m.face([(sx,-58.053,LEVEL-.015),(sx,-73.64,7.785),
                    (sx,-73.64,8.482),(sx,-58.053,LEVEL+.179)],TRIM,'fabric')
            for z in (.182,.372,.54):
                d.rod((sx,-58.058,LEVEL+z),(sx,-73.62,8.412+z),.032,INK,7)
        for i in range(8):
            d.box(centre,-64.32-i*1.19,LEVEL+.004,1.949,.625,.146,'686048')
    east_end(m,d);kiosk(m,d);column_lights(m,d)
    garden_gallery(m,d)
    # The northern cross passage opens onto a landscaped lawn on the right
    # of the northbound coffee walk, not into a second sunken courtyard.
    for x in (206.89,230.96):
        for y in (-80.644,-73.628):
            m.pole(x,y,LEVEL+.014,.335,4.711,'e0d7c4',16)
    for y in (-111.696,-123.071):
        for x in (204.22,210.8,227.66,234.252):
            m.box(x,y,LEVEL+.028,.505,.493,4.617,'e4e0d0')
    # Edge of the elevated circulation strip looking into the palm well.
    for u in (199.829,238.683):
        for a,b in ((-14.81,11.23),(-63.62,-35.43)):
            balustrade(m,(u,a),(u,b),LEVEL,INK)
    balustrade(m,(238.673,-110.84),(238.673,-84.798),LEVEL,INK)
    # A small timber platform behind the stair, low seating and a planted
    # wall. Keep the full walking width of the gallery to its east.
    for j in range(16):
        d.box(231.851,-68.386+j*.193,LEVEL+.027,4.335,.184,.074,
              ('9d7854','a78462','8f714c')[j%3])
    for y in (-66.69,-68.06):
        m.box(232.117,y,LEVEL+.099,.795,.793,.342,'4c453d')
        d.box(231.769,y,LEVEL+.38,.103,.819,.407,'544a40')
    m.box(232.912,-67.36,LEVEL+.089,.708,.743,.365,'54493d')
    # A covered pause before the north gate.
    for x in (205.565,212.067,226.454,232.951):
        for y in (-116.73,-124.27):
            d.box(x,y,LEVEL+3.662,1.981,.121,.061,'edeae1',mat='west_strip')
            m.meta.setdefault('soffit',[]).append([x,LEVEL+3.422,y,'cool'])

def stops(sc):
    for title,x,y,z,eye,alias in [
        ('融合中心',*FUSION,LEVEL+1.832,[236.152,-64.245,LEVEL,17.12,4.31],
         '创新创业学院 融合中心 门厅 连廊'),
        ('Aurora Coffee',*CAFE,LEVEL+1.449,[207.527,-77.181,LEVEL,-90.,1.98],
         '教学庭院咖啡店 咖啡店 Aurora COFFEE 极光咖啡 教六 创谷'),
        ('教六玻璃栏杆',GLASS_X,-97.4,LEVEL+1.085,[201.974,-96.74,LEVEL,-54.145,-14.13],
         '玻璃栏杆 下沉庭院 连廊长凳'),
        ('创谷北入口',219.29,-128.36,LEVEL+2.861,[219.31,-141.803,LEVEL,180.,10.],
         '创新创业学院 工大创谷北侧 环教北路')]:
        sc.poi(title,x,y,z,19.3,.591,.317,'教学区',alias)
        sc.landmarks[-1]['arrival']=eye

def north_approach(m,d):
    # Keep the deck flush through the orange barriers. Fit it to the
    # original road centreline with a local change of grade on the approach.
    # Horizontal coordinates of Ring North Road and both bridges stay fixed.
    z=LEVEL
    x0,x1=199.73,238.74
    g=rect(x0,-135.591,x1,-130.429)
    m.prism(g,z-.356,.349,TRIM,False,bottom=True)
    m.poly(g,z,'e2dccc','west_tile',4.41)
    # Shoulders follow the two road alignments on either side of x=185.
    def cy(x):
        return -148.4+min(0.,x-185.125)*.2062
    xs=[158.,167.,178.,185.125,192.,199.73,211.,219.,231.,238.74,245.,252.,260.,268.]
    def ramp(x):
        return min(1.,max(0.,min((x-158.)/41.73,(268.-x)/29.26)))
    def point(x,k):
        dy=(18.09,12.81,6.46,6.,.079,-.079,-6.,-6.46,-10.36,-13.216,-25.43,-38.86)
        y=cy(x)+dy[k]
        rise=3.154*ramp(x)
        if k==0:y=-130.431
        if k==1:y=-135.59
        if k>8:rise*=max(.0,(dy[k]+38.86)/28.50)
        return x,y,rise+(.061 if 3<=k<=6 else .166)
    strips=[('west_tile','e9e6d8',4.118),('west_tile','e2dfd3',4.118),
            ('walk','d2c6af',2.38),('road','fff8e9',3.),('road','efc257',3.),
            ('road','fff8e9',3.),('walk','d2c6af',2.38),('walk','e6d9ce',2.38)]
    for a,b in zip(xs,xs[1:]):
        for k,(tex,c,scale) in enumerate(strips):
            if k==0 and x0<=a<x1:continue
            p=[point(a,k+1),point(b,k+1),point(b,k),point(a,k)]
            m.tile(p,c,tex,(b-a)/scale,(p[3][1]-p[0][1])/scale,a/scale,p[0][1]/scale)
        for k in (8,9,10):
            p=[point(a,k+1),point(b,k+1),point(b,k),point(a,k)]
            m.tile(p,'99aa77','lawn',(b-a)/4.35,(p[3][1]-p[0][1])/4.35)
        for k in (3,6):
            x,y,h=point(a,k);u,v,w=point(b,k)
            m.rod((x,y,h+.028),(u,v,w+.028),.048,'cbc5b2',6)
        # Visible retaining edge beneath the long north gallery.
        x,y,h=point(a,0);u,v,w=point(b,0)
        if a<x0 or b>x1:
            m.face([(x,y,.129),(u,v,.129),(u,v,w),(x,y,h)],'c1b598')
        for i in range(2):
            t=(i+.45)/2;xx=a*(1.-t)+b*t
            if 196.<xx<244.:continue
            yy=cy(xx)+8.151
            d.box(xx,yy,.166+3.154*ramp(xx),.442,.332,.036,'686b63')
    # Clear the roadway. The central gap, behind the board, leads towards
    # the ring road. Freestanding orange pairs mark the edge of the portico.
    for i,x in enumerate((205.339,207.43,209.521,211.612,217.134,219.225,221.316,226.885,228.976,231.067,233.158)):
        f=Front(m,d,x,GATE_Y,NORTH,LEVEL)
        for s in (-1,1):
            f.block(.942*s,0.,.006,.068,.081,.685,'dc562a',True)
            f.block(.942*s,0.,.005,.244,.477,.053,'8b4530')
        for h in (.246,.665):
            f.block(0,0.,h,1.927,.066,.058,'e05826',True)
        if i==5:
            f.letters('GDUT',-.106,.054,.321,1.226,.321,'c3352a',True)
        else:
            for u in (-.294,.294):
                f.block(u,0,.228,.047,.068,.376,'e16b39')
            f.block(0,0,.584,.63,.063,.056,'e16b39')
    paved(rect(157.98,-158.6,268.,-129.93));reserve(rect(191.,-158.6,247.,-128.81))

def south_return(m):
    # The approach doubles back at the outer landing.
    for y in (32.225,35.081):
        for x in (240.32,245.72):m.box(x,y,.146,.145,.157,.124,'a49984')
    slim_stair(m,(240.398,32.275),(245.52,32.275),2.267,.177,1.754,'b0af9e',INK)
    g=rect(245.477,30.969,247.614,36.428)
    m.prism(g,1.483,.271,TRIM,'c4bea6',bottom=True)
    from innovation_court import balustrade
    balustrade(m,(247.545,31.091),(247.545,36.391),1.754,INK)
    slim_stair(m,(245.52,35.081),(240.398,35.081),2.265,1.754,LEVEL,'b0af9e',INK)
    for x in (240.48,246.889):
        m.pole(x,36.414,.126,.225,4.851,'d8d2c4')

def raised_lawn(sc):
    from garden_details import palm_court
    from layout import talltrees,shrubs
    from array import array
    m=Mesh('02 教学楼','教四教六 · 与咖啡店同层的棕榈草坪')
    t=len(talltrees);s=len(shrubs)
    palm_court(m,204.32,234.28,-110.64,-84.84)
    dz=LEVEL-.163
    # Reuse the planted courtyard at the walking datum, including the lamp
    # and planting origins as well as the rendered tile edges.
    for batch in m.batches.values():
        batch.verts[1::3]=array('f',(h+dz for h in batch.verts[1::3]))
    m.fittings=[(part,x,y,z+dz,*opts)for part,x,y,z,*opts in m.fittings]
    for lamp in m.meta.get('soffit',[]):lamp[1]+=dz
    talltrees[t:]=[(x,y,key,size,z+dz)for x,y,key,size,z in talltrees[t:]]
    shrubs[s:]=[(x,y,size,z+dz)for x,y,size,z in shrubs[s:]]
    sc.finish(m)
