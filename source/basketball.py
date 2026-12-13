"""Outdoor hard courts on the two sides of the swimming-centre walk.

Keep a common surface under adjoining courts. The long tree belt and the
shorter rows in B are visible on both flyover passes. Hoop details share
the existing net and paint materials and do not contribute body collisions.
"""
from architecture import *
from frontage import TRIM_LAYER

A=(-281.,29.,-142.,127.)
B=(-383.,7.,-287.,106.)
A_ROWS=(-271.,-252.,-233.,-210.,-191.,-172.,-153.)
B_ROWS=(-372.,-347.,-322.,-297.)
# Keep the gaps in both perimeter fences in line with the through paths.
A_OPEN=-221.5
B_OPEN=-334.5
SAPLINGS=(15.,23.,31.,47.,63.,79.,87.,95.)

def paint_base(m,bounds):
    p=rect(*bounds)
    m.poly(p,.161,'41ae92','asphalt',7.4)
    m.poly(frame(p,.233),.172,'287e76')
    reserve(p)
    paved(dil(p,1.41))

def backstop(main,trim,x,y,s):
    """Sloping support behind the baseline, backboard, hoop and tapered net."""
    pole=y+.82*s
    rim=y-1.58*s
    board=y-1.2*s
    green='255e54'
    # Only surfaces that can impede a player belong to the collision mesh.
    main.box(x,pole,.166,.562,1.039,.314,'376f62')
    main.box(x,pole,.465,.277,.321,2.544,green)
    main.box(x,pole,.412,.432,.469,1.669,'3d8b76')
    main.box(x,y-.114*s,3.335,.163,2.112,.173,green)
    # Structural extras can disappear independently at long range.
    trim.rod((x,pole,2.45),(x,y+.82*s,3.39),.091,green,4)
    trim.rod((x,pole,2.495),(x,y-.71*s,3.37),.092,green,4)
    trim.box(x,board,3.066,1.799,.071,1.046,'e5e9e3')
    for z in (3.078,4.04):
        trim.box(x,board,z,1.795,.092,.053,green)
    for a in (-1,1):
        trim.box(x+a*.875,board,3.115,.052,.088,.944,green)
        trim.box(x+a*.28,board-.044*s,3.212,.044,.023,.43,'ac4232')
    for z in (3.192,3.625):
        trim.box(x,board-.044*s,z,.606,.023,.043,'ac4232')
    trim.box(x,board-.101*s,3.149,.174,.186,.061,'bf553d')
    trim.arc(x,rim,3.218,.232,.034,'d7542b',n=16)
    def point(angle,z,r):
        return (x+r*cos(angle),rim+r*sin(angle),z)
    angles=list(seq(0,2*pi,10))
    for a,b in zip(angles,angles[1:]):
        trim.tile([point(a,2.828,.135),point(b,2.828,.135),
                   point(b,3.209,.226),point(a,3.209,.226)],
                  'ebe9d9','net',.088,.205)

def create(sc,m,court,fence,lights):
    trim=Mesh(TRIM_LAYER,'篮球架与场边座椅')
    for bounds,cols,rows,opening in ((A,A_ROWS,(46.,78.,110.),A_OPEN),
                                     (B,B_ROWS,(25.,57.,89.),B_OPEN)):
        paint_base(m,bounds)
        x,y,X,Y=bounds
        for u in cols:
            for v in rows:
                court(m,u,v,'basket',shared=True,trim=trim)
        fence(m,*bounds,3.87,gate=opening)
        for v in [y-.26,Y+.26]:
            for u in seq(x,X,max(1,round((X-x)/35))):
                if abs(u-opening)<3.51:continue
                lights(m,u,v,9.1)
        # Sideline benches, protected by the space beyond the court lines.
        for i,(x1,x2) in enumerate(zip(cols,cols[1:])):
            u=(x1+x2)/2
            if abs(u-opening)<2.:continue
            for v in rows:
                if (i+int(v))%3==2:continue
                m.box(u,v,.168,.531,2.073,.382,'8e978e')
                for a in (-.147,0.,.147):
                    trim.box(u+a,v,.551,.133,2.161,.061,'d7d1af')
        for v in (y-.856,Y+.856):
            m.surface(rect(opening-1.708,v-.87,opening+1.708,v+.87),.147,'walk')
    from volleyball import planting_square
    for u in (-359.45,-309.65):
        for v in SAPLINGS:planting_square(m,u,v)
    sc.finish(trim)
    sc.poi('篮球场',-213.71,78.2,1.,159.,-.24,.99,'运动场','篮球场A区 A区篮球场 篮场')
    sc.poi('篮球场B区',-334.46,56.92,1.,131.,-.21,1.04,'运动场','B区篮球场 游泳池南侧')
    sc.poi('湖西篮球场',-34.01,164.63,.87,122.,-.39,.87,'运动场','湖西球场 湖西篮场')

def planted_edges(scatter):
    # Insert these last, so changes to a succession of street trees cannot
    # move the remaining random campus vegetation. Keep the entries clear.
    rng=random.Random(34961)
    for x,y,X,Y,n,scale in [(-284.18,30.,-284.18,123.07,14,1.13),
                             (-389.12,13.82,-389.12,100.,13,1.25),
                             (-139.41,34.,-139.41,126.,14,1.15),
                             (-380.82,108.5,-291.4,108.5,14,1.01),
                             (-278.14,130.27,-146.,130.27,19,1.11)]:
        for p in seq(0,1,n):
            a,b=at((x,y),(X,Y),p)
            if abs(a-B_OPEN)<3.23 or abs(a-A_OPEN)<3.23:continue
            scatter(a+rng.uniform(-.39,.39),b+rng.uniform(-.43,.43),rng.randrange(8),
                    scale*rng.uniform(.946,1.26),.068,3.84)
    for u in (-359.45,-309.65):
        for v in SAPLINGS:
            scatter(u,v,'broad',rng.uniform(.195,.274),.168,4.3)
