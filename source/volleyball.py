"""Grove between the gym, pools and six outdoor volleyball courts.

Three-by-two arrangement and blue shared run-off from the west-facing
and east-facing passes. The small tree bed and paths are approximate
ground-plane projections. The canopy obscures the far end of the path.
"""
from architecture import *

ROWS=(-453.66,-433.62,-413.58)
LANES=(51.22,75.77)
PAD=rect(-463.75,39.01,-403.56,88.04)
TREE=(-456.42,2.62)
WHITE='edeae2'
WALK=[(-498.53,1.28),(-484.1,1.69),(-476.12,2.1),(-466.97,1.33),(-463.91,3.88),
      (-459.73,6.97),(-454.16,8.04),(-452.26,13.29),(-449.96,19.5),
      (-444.19,21.97),(-436.65,18.96),(-426.82,12.84),(-418.62,7.5),
      (-415.92,1.39),(-413.56,-13.87),(-413.97,-40.46),(-413.11,-57.98)]

def planting_square(m,x,y):
    m.box(x,y,.165,1.309,1.309,.083,'aaa998')
    m.box(x,y,.25,1.141,1.141,.009,'796540')
    for t in (-.415,.415):
        m.box(x+t,y,.268,.03,.92,.015,'6e674c')

def planted_edges(scatter):
    rng=random.Random(7741)
    for u in (-441.31,-421.26):
        for v in LANES:
            for d in (-7.16,-3.43,3.43,7.16):
                scatter(u,v+d,rng.randrange(8),rng.uniform(.198,.254),.251,2.88)

def paving(m):
    from venues import court,fence
    reserve(PAD.buffer(2.64))
    paved(PAD.buffer(.827,join_style=2))
    m.poly(PAD,.168,'4caae0','asphalt',5.13)
    m.poly(frame(PAD,.176),.19,'387898')
    for i,x in enumerate(ROWS):
        for y in LANES:
            court(m,x,y,'volley')
            # Narrow, flush court border and the service ticks.
            for side in [-1,1]:
                for xx in (x-4.52,x+4.52):
                    m.stroke([(xx,y+side*9.18),(xx,y+side*9.49)],.213,.095,WHITE)
            for sx in (x-5.30,x+5.30):
                m.pole(sx,y,.152,.092,1.84,'4788ab',9)
                m.pole(sx,y,1.979,.089,.187,'e8d2a7')
                m.pole(sx,y,2.303,.038,.59,'e6e3d3')
    fence(m,-463.81,38.94,-403.51,88.11,3.67,gate=-443.51)
    for v in (39.48,87.48):
        for x in [-461.91,-443.47,-423.61,-405.11]:
            if abs(x+443.47)<1:x+=2.36
            m.pole(x,v,.166,.143,9.91,'c7ccc5',9,.091)
            m.box(x,v,9.88,1.612,.141,.148,'a5aaa4')
            for d in [-1,1]:
                m.box(x+.495*d,v,9.993,.677,.237,.512,'6e7b81')
                m.box(x+.495*d,v+(.135 if v<60 else -.135),10.019,.572,.053,.432,'e4e6df')
    # A divider runs the length of the block on the second aerial pass.
    # There are openings in both circulation aisles, with benches off axis.
    middle=63.51
    for a,b in [(-463.78,-445.29),(-441.79,-425.31),(-421.81,-403.54)]:
        m.wall((a,middle),(b,middle),.186,3.07,'46716b','net',(b-a)/3.04,1.07)
        m.beam((a,middle),(b,middle),3.23,.082,.072,'457570')
        column_grid(m,(a,middle),(b,middle),max(1,round((b-a)/4.51)),.167,3.13,.064,'47756a',False)
    for u in (-453.66,-413.58):
        m.box(u,middle,1.032,2.62,.116,.881,'d6d9cb')
        for s in (-1,1):
            m.box(u,middle+.064*s,1.626,2.55,.038,.195,'397582')
            for i in range(3):m.box(u,middle+.064*s,1.139+i*.161,2.13,.038,.029,'8f9e97')
    for u in (-441.31,-421.26):
        for v in (51.22,75.77):
            m.box(u,v,.176,.737,2.658,.222,'a09c89')
            m.box(u,v,.383,.92,2.917,.096,'c2b9a3')
            for j in (-.266,-.089,.089,.266):
                m.box(u+j,v,.479,.162,2.923,.042,'886b47')
            for d in (-7.16,-3.43,3.43,7.16):
                planting_square(m,u,v+d)
    m.surface(rect(-445.03,32.19,-442.05,39.01),.173,'walk')
    m.surface(rect(-445.01,88.036,-442.03,92.51),.174,'walk')

def copse(m):
    x,y=TREE
    # Circular bed at a bend in the footpath. One half is behind the trunks.
    land=rect(-500.81,-49.6,-387.41,35.38)-rect(-431.,-54.,-393.82,-46.56)
    reserve(land.buffer(.91))
    reserve(rect(-497.95,35.22,-464.49,86.2))
    m.surface(land,.032,'lawn','9cbd8d')
    path0=path(smooth(WALK,3),3.85)
    bend=disk(x-2.216,y+2.486,6.72,24)
    stem=disk(x,y,2.713,16)
    fork=path(smooth([(-446.3,20.87),(-442.93,24.36),(-443.54,33.59),(-443.47,39.224)],3),3.05)
    arc=path(smooth([(-413.95,-24.62),(-405.42,-12.27),(-392.64,-10.67),(-384.3,-11.34)],2),2.61)
    paving=clean(union([path0,bend,fork,arc]).difference(stem))
    red=paving&union([rect(-475.01,-4.58,-463.98,14.),rect(-456.7,10.25,-442.55,26.06)])
    m.prism(paving,.024,.113,'9b988f',False)
    m.surface(paving-red,.145,'walk','c9c8c4')
    m.surface(red,.145,'walk','b5776e')
    m.poly(frame(paving,.153),.151,'dcd8c7')
    m.prism(frame(stem,.242),.09,.308,'c1b9ad','e5e2d1')
    m.poly(dil(stem,-.246),.134,'887749','concrete')
    for a in seq(0,pi*2,22)[:-1]:
        m.beam((x+2.438*cos(a),y+2.438*sin(a)),(x+2.717*cos(a),y+2.717*sin(a)),.399,.019,.006,'867b6b')
    tree(x,y,'broad',.634,.135)
    # Protect the central grass opening. Denser shade follows the boundary.
    rows=[(-493.75,-43.,-396.08,-46.5,12),(-495.97,-41.7,-495.6,28.,9),
          (-491.38,31.6,-396.49,30.24,12),(-392.62,-42.94,-393.58,29.22,9),
          (-495.41,37.12,-493.4,76.31,5),(-490.,83.49,-405.62,96.6,10),
          (-396.33,39.04,-396.45,89.46,7)]
    rng=random.Random(8329)
    pts=[(x,y)]
    def sapling(a,b,size,kind='broad'):
        if any((a-u)**2+(b-v)**2<4.761**2 for u,v in pts):return
        if paving.distance(Point(a,b))<1.732 or PAD.distance(Point(a,b))<2.12:return
        pts.append((a,b))
        tree(a,b,kind,size,.054)
        if kind=='broad' and rng.random()<.46:
            hedge(a+.76,b+.32,.83,.05)
    for a,b,c,d,n in rows:
        for t in seq(0,1,n):
            u,v=at((a,b),(c,d),t)
            sapling(u+rng.uniform(-.99,.99),v+rng.uniform(-1.4,1.4),rng.uniform(.96,1.289))
    for x1 in (-435.7,-426.3,-417.6):
        for y1 in [-24.74,-15.53,-6.36,2.65]:
            sapling(x1+rng.uniform(-.84,.96),y1+rng.uniform(-1.15,1.12),rng.uniform(.86,1.144),'palm')
    for a,b in [(-472.,20.),(-480.89,16.),(-475.8,-30.),(-464.2,-34.),(-462.9,19.1),
                (-449.,-29.),(-472.35,-9.43),(-486.,-18.),(-422.06,24.4),(-403.,7.),
                (-406.13,19.58),(-403.45,-23.17),(-488.91,66.03),(-469.05,40.41)]:
        sapling(a,b,rng.uniform(.778,1.098))
    for i in range(61):
        a=rng.uniform(-489.45,-467.43);b=rng.uniform(39.93,73.33)
        hedge(a,b,rng.uniform(.45,1.1),.048)
    for a,b,z in [(-479.4,-1.016,.01),(-445.32,18.24,-.19),(-418.28,11.02,-.45)]:
        m.box(a,b,.399,2.166,.658,.109,'826449',angle=z)
        for u in (-.784,.784):m.box(a+u*cos(z),b+u*sin(z),.08,.11,.526,.341,'676a65',angle=z)

def create(sc):
    m=Mesh('07 体育场地','排球场与北侧林荫道',courts=6)
    paving(m)
    copse(m)
    sc.finish(m)
    sc.poi('排球场',-433.65,63.52,1.65,104,.142,.991,'运动场','排球场北侧 林荫小径 体育馆南侧')
