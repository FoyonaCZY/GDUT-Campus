"""Challenge Road, south approach to the GDUT passage.

Reference camera on the west edge of the Teaching 6 footbridge looking west.
Coordinates are approximate projections onto the road plane, in metres.
"""
from architecture import *

X=95.8
Y=-155.6
PANEL=rect(51.,-197.07,137.5,-139.04)
BLUE='55a5c1'
TILE='d1d0c5'
PAINT='f1f1de'
EDGE='d4d9cd'
GOLD='efcb61'

def axis(x):return Y+(.061 if x>=X else .112)*(x-X)
def point(t,s):return t,axis(t)+s

def profile(bike):
    """Intersection of flared approaches with a tangent radius at each corner."""
    if bike:
        west,east,north,south,r=11.83,14.4,17.02,17.48,4.81
    else:
        west,east,north,south,r=5.73,8.51,9.41,8.62,5.35
    a=path([point(32.,0),point(87.,0),point(X,0)],west)
    b=path([point(X,0),point(160.,0)],east)
    c=path([(X,-206.),(X,-190.),(X,Y)],north)
    d=path([(X,Y),(X,-117.)],south)
    p=union([a,b,c,d])
    if bike:
        # The two bicycle lanes separate again just before the underpass.
        p=(p-rect(75.,-205.,117.,-181.))|Polygon([(X-8.51,-180.),(X-6.05,-196.9),
            (X-6.05,-206.),(X+6.05,-206.),(X+6.05,-196.9),(X+8.51,-180.)])
    else:
        p=(p-rect(75.,-207.,117.,-181.))|Polygon([(X-4.705,-180.),(X-3.63,-196.82),
            (X-3.63,-206.),(X+3.63,-206.),(X+3.63,-196.82),(X+4.705,-180.)])
    return clean(p.buffer(r,quad_segs=14).buffer(-r,quad_segs=14),.005)

def awning(m,colour,striped):
    """A light canopy with an articulated scissor frame and rolled valance."""
    radius=1.264
    for i in range(4):
        a0=i*pi*.5
        def loc(u,v,z):
            return (u*cos(a0)-v*sin(a0),u*sin(a0)+v*cos(a0),z)
        # The fabric eases in towards the centre, with a little sag at the edge.
        def canopy(q,t):
            return loc(radius*q*t,-radius*t,2.049+.865*(1.-t)**1.69-.053*(1-q*q)*t)
        for j in range(4):
            u=-1.+j*.5;v=u+.5
            c=colour if not striped or j in (0,3) else 'efece3'
            for a,b in ((.032,.341),(.341,.72),(.72,1.)):
                m.face([canopy(u,b),canopy(v,b),canopy(v,a),canopy(u,a)],c,'fabric')
            m.face([canopy(u,1.),canopy(v,1.),loc(radius*v,-radius,1.859),
                    loc(radius*u,-radius,1.859)],tint(c,.931),'fabric')
        m.rod(loc(-radius,-radius,1.876),loc(radius,-radius,1.876),.014,'adaeaa',5)
        for u,v in ((-1.,-.5),(-.5,0.),(0.,.5),(.5,1.)):
            for z,h in ((1.737,1.999),(1.999,1.737)):
                m.rod(loc(radius*u,-1.158,z),loc(radius*v,-1.158,h),.009,'8d918c',5)
        m.rod(loc(-radius,-radius,2.018),(0,0,2.835),.016,'b7bdb9',6)
    m.pole(0,0,2.808,.041,.112,'acaeaa',7)
    for s in (-1,1):
        m.box(0,.237,.723,1.66,.624,.04,'bb855e' if striped else '944140')
        for y in (-.017,.484):
            m.rod((s*.647,y,.711),(s*.223,y,.024),.021,'8f9390',6)
            m.rod((s*.647,y,.021),(s*.223,y,.723),.019,'b1b6af',6)
        m.box(0,.548,.484,1.646,.014,.244,colour)
    for x in (-.673,.068,.612):m.box(x,.294,.762,.277,.203,.018,'dae0d7')

def blue_shelter(m):awning(m,'395f9b',False)
def red_shelter(m):awning(m,'bb4243',True)

def bridge_apron(m):
    # The tents are an arrangement seen in the recording, not permanent
    # buildings. Keep them off both cycle lanes and clear of the turning path.
    for i,(x,y) in enumerate(((77.044,-168.533),(77.045,-171.102),
                              (76.46,-176.763),(76.46,-179.323),(76.18,-182.199))):
        m.fitting(red_shelter if i in (2,3) else blue_shelter,x,y,.157,-pi/2)
        for u in (-1.158,1.158):
            for v in (-1.159,1.159):
                m.box(x+v,y+u,.159,.041,.041,2.077,'c7ced1')
                m.box(x+v,y+u,.16,.182,.184,.091,'979892')
                m.box(x+v,y+u,1.567,.058,.056,.117,'777f8b')
    # Recessed concrete surrounds parallel to the temporary stalls.
    for a,b in [(-177.771,-174.633),(-181.076,-177.964),(-184.388,-181.269)]:
        m.poly(rect(79.364,a,80.794,b),.162,'978a76','rock',2.7)
        for y in (a,b):
            m.box(80.073,y,.163,1.558,.134,.129,'bfbeb4','d0c9bc')
        for x in (79.326,80.811):
            m.box(x,(a+b)*.5,.163,.129,b-a,.129,'b3b6b2','cbc6bb')
    for x,y in ((112.37,-161.96),(116.46,-161.771),(109.82,-162.109)):
        sphere(m,x,y)
    # The island beyond the crossing forms a dense green backdrop.
    for i in range(9):
        tree(69.721+.657*cos(i),-164.42-i*3.351,'broad',.884+.165*sin(1.27*i),.088)
        for d in (-.59,.84):hedge(72.518,-164.42-i*3.351+d,.83+.113*sin(i),.098)

def curbs(m,outer):
    # A shallow forecourt on the side next to the bridge. The pitches of the
    # paving and the row of granite spheres follow the curve of the cycle path.
    aprons=union([outer.buffer(2.52),rect(72.431,-188.623,91.,-159.14),
                  rect(99.81,-181.12,130.49,-157.96),rect(54.,-154.55,92.,-138.92),
                  rect(115.,-152.89,127.87,-138.84)]).intersection(PANEL)
    reserve(aprons.buffer(.213))
    m.surface(aprons,.157,'walk','dedacf')
    m.poly((outer.buffer(.12)-outer)&PANEL,.181,'d8dad4')
    for j in range(11):
        t=j*pi/20
        x=106.97-2.41*cos(t);y=-165.77+2.41*sin(t)
        if j%3==1:sphere(m,x,y)
    for x,y in [(111.1,-162.85),(113.08,-162.73),(115.1,-162.68),
                (85.56,-167.8),(85.57,-170.39),(85.57,-172.98),(85.57,-175.57),
                (82.24,-150.76),(80.03,-150.96),(78.04,-151.17)]:
        sphere(m,x,y)
    reserve(rect(33.,-183.,115.,-134.5))
    # Palm islands on the lawn and the two shade trees at the narrow arm.
    for x,y in [(87.26,-148.59),(83.46,-142.41),(75.49,-144.42)]:
        m.poly(rect(x-.75,y-.72,x+.75,y+.72),.202,'88903c','grass')
        tree(x,y,'palm',.726 if x>85 else .849,.185)
    for x,y,size in [(85.91,-153.02,.567),(82.02,-160.43,.679),(71.6,-154.46,.531),
                    (68.67,-161.37,.697),(57.28,-156.04,.651),(50.22,-163.81,.95),
                    (35.01,-157.66,.87),(65.42,-173.64,1.27),(72.26,-173.864,1.084),
                    (58.96,-186.04,1.09),(74.2,-189.22,1.24),(108.52,-142.53,.759)]:
        tree(x,y,'broad',size,.151)
    for xp,yp in [(111.97,-161.515),(91.12,-149.04),(88.16,-142.13)]:
        solar(m,xp,yp)
    # Tree wells, short curb and a pair of boards beside the far crossing.
    for sx,sy in [(84.46,-159.89),(82.88,-160.49)]:
        m.box(sx,sy,.18,.138,1.06,1.23,'294f6d')
        for j in range(3):m.box(sx+.083,sy,.61+j*.157,.024,.68-.127*j,.061,'e4dca7')

def solar(m,x,y):
    m.pole(x,y,.16,.115,7.25,'c4c9c5',12,.061)
    m.pole(x,y,.147,.172,.388,'8c9290',9)
    m.rod((x,y,6.36),(x-.43,y+.882,6.91),.047,'adb1ac')
    m.box(x-.45,y+.91,6.896,.322,1.11,.147,'dadfda')
    m.box(x-.45,y+.91,6.862,.266,1.066,.081,'fafcf4')
    # Slightly inclined solar cells with individual silvered borders.
    def p(u,v):return x+u,y+v,7.463+.24*v
    m.face([p(-.67,-.455),p(.67,-.455),p(.67,.455),p(-.67,.455)],'394a5c','fabric')
    for u in seq(-.67,.67,6):
        m.rod(p(u,-.455),p(u,.455),.018 if abs(u)>.66 else .009,'b6bdbb',5)
    for v in seq(-.455,.455,4):
        m.rod(p(-.67,v),p(.67,v),.019 if abs(v)>.45 else .009,'c1c3bd',5)

def sphere(m,x,y):
    m.pole(x,y,.142,.161,.098,'9c9e9e',10)
    for a,b in zip(seq(-1.39,1.55,6),seq(-1.39,1.55,6)[1:]):
        m.pole(x,y,.412+.207*sin(a),.207*cos(a),.207*(sin(b)-sin(a)),'c8c9c5',10,.207*cos(b))

def stripes(m):
    # Crossing widths differ on the three approaches. The north arm has
    # an L-shaped stop line for the lane leaving the underpass.
    for x,n,width,span in [(111.28,15,8.69,3.27),(84.27,10,5.90,3.97)]:
        for j in range(n):
            y=axis(x)+(j-(n-1)/2)*width/n
            m.box(x,y,.206,span,.328,.012,PAINT,angle=.061 if x>X else .109)
        for u in (x-span*.5,x+span*.5):m.box(u,axis(u),.206,.164,width+.3,.014,PAINT)
    for j in range(15):
        m.box(X+(j-7)*.584,-147.12,.206,.32,3.45,.013,PAINT)
    for y in [-148.91,-145.35]:m.box(X,y,.206,8.74,.145,.012,PAINT)
    m.stroke([(91.14,-165.88),(95.6,-165.88),(95.6,-174.33)],.218,.226,PAINT)
    for i in range(13):
        color='edc055' if i%2==0 else '474747'
        m.box(X+(i-6)*.648,-143.83,.203,.638,1.617,.052,color)
    for i in range(10):
        m.box(78.74,axis(78.74)+(i-4.5)*.58,.201,1.331,.59,.054,'edc055' if i%2==0 else '545451',angle=.106)
    # Broken turning lines form the characteristic curved diamond.
    for p0,p1,p2 in [((88.34,-156.47),(95.64,-155.69),(95.59,-163.34)),
                     ((88.34,-156.47),(95.8,-155.6),(95.81,-149.39)),
                     ((106.11,-154.94),(95.67,-155.51),(95.53,-163.34)),
                     ((106.11,-154.94),(95.71,-155.5),(95.79,-149.39))]:
        for j in range(3):
            t0=.013+j*.323
            m.stroke([at(at(p0,p1,t),at(p1,p2,t),t)for t in seq(t0,t0+.123,5)],.211,.127,GOLD)
    for p,q in [(point(106.96,0),point(109.33,0)),(point(113.26,0),point(117.56,0)),
                (point(120.34,0),point(124.3,0)),(point(127.13,0),point(130.68,0))]:
        m.stroke([p,q],.21,.143,GOLD)
    for x,y in [(107.74,-148.74),(110.55,-160.88),(95.74,-155.51),
                (92.47,-157.81),(93.06,-161.95),(95.34,-163.88)]:
        m.poly(disk(x,y,.319,8),.209,'696b69')
        m.arc(x,y,.217,.361,.051,GOLD if abs(x-95.8)>.5 else 'a3ced1',n=24)
    for x,y in [(99.83,-149.35),(100.31,-162.8),(91.46,-149.36),(90.79,-163.88)]:
        m.box(x,y,.197,.45,.522,.024,'525859')
        for i in range(5):m.box(x-.2+.1*i,y,.221,.032,.45,.01,'929a98')
    from street_details import cycle_symbol
    for x,y,ang in [(105.91,-145.219,0.),(114.6,-160.23,pi),(89.28,-170.82,pi*.5),
                    (102.38,-173.84,-pi*.5),(68.4,axis(68.4)-4.11,pi)]:
        cycle_symbol(m,x,y,ang,.228)

def build(sc):
    m=Mesh('08 道路桥梁','广工通道 · 教六路口')
    motor=profile(False)
    outer=profile(True)
    curbs(m,outer)
    bridge_apron(m)
    m.surface(motor & PANEL,.188,'road','cfcfcb')
    m.poly((outer-motor)&PANEL,.181,BLUE,'asphalt',4.4)
    m.poly((outer-motor)&PANEL&rect(87.11,-145.55,104.48,-139.04),.184,'c46a5e','asphalt',4.35)
    stripes(m)
    sc.finish(m)
    sc.poi('广工通道南口',X,Y,1.,54.,1.59,.318,'道路','教六路口 挑战路 环教北路')

def lights():
    return [(x-.45,6.76,y+.91) for x,y in [(111.97,-161.515),(91.12,-149.04),(88.16,-142.13)]]
