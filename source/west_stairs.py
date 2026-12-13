"""Open stairs, covered cycle parking and galleries at West Residence 3.

Dimensions use the west light well and 3.26 m storeys of the existing plan.
The exterior camera walk constrains the direction of the flights, not exact
tread dimensions. There are no furnished rooms or room numbers.
"""
from math import pi,sin,cos
from geometry import Mesh,rect,seq,clean
from layout import reserve,paved,hedge
from frontage import TRIM_LAYER

# The width of the light well is 5.82 m. The top landing meets the existing
# walkable floor at each level, with a half landing towards the court.
APRON=.192
WEST=-565.54
LAND=-564.204
TURN=-561.174
END=-559.384
UP=-526.686
BACK=-529.296
MIDDLE=-527.991
HALF=1.238
FIRST=-530.9
LAST=-525.08
X=-568.54

def opening(p):
    return clean(p-rect(WEST,FIRST,END+.24,LAST))

def court_side(a,b):
    x=(a[0]+b[0])*.5;y=(a[1]+b[1])*.5
    return -567.17<x< -516.4 and -532.49<y< -523.54

def storey(k):
    return k*3.26+.069 if k else APRON

def pipe_guard(m,a,b,z,end=None,color='506875'):
    # Four tubes and slightly darker welded collars at the support.
    end=z if end is None else end
    for j,dz in enumerate((.254,.469,.692,.934)):
        m.rod((*a,z+dz),(*b,end+dz),.036 if j==3 else .027,color,8)
    for (x,y),h in [(a,z),(b,end)]:
        m.pole(x,y,h-.013,.039,.977,color,9)
        m.pole(x,y,h-.009,.055,.072,'9fae9f',9)

def run(m,d,x0,x1,y,h,H):
    count=10;dx=(x1-x0)/count
    rise=(H-h)/count
    for i in range(count):
        cx=x0+dx*(i+.5);top=h+rise*(i+1)
        m.box(cx,y,top-rise-.18,abs(dx)+.001,2*HALF,.18+rise,'827f72','cec7b0')
        # Inlaid dark strip, light polished nosing and a second narrow score.
        for off,w,c in ((.028,.036,'4e524e'),(.066,.009,'918d83')):
            d.box(x0+dx*i+(off if dx>0 else -off),y,top+.001,w,2*HALF-.081,.004,c)
    # Real raking stringers leave more than two metres of headroom.
    for side in (-1,1):
        sy=y+side*HALF
        m.face([(x0,sy,h-.284),(x1,sy,H-.284),(x1,sy,H+.092),(x0,sy,h+.092)],
               'adad83')
        inset=side*(HALF-.049)
        pipe_guard(m,(x0,y+inset),(x1,y+inset),h+.069,H+.069)
        m.pole((x0+x1)*.5,y+inset,(h+H)*.5-.022,.031,1.023,'637580',8)
    d.face([(x0,y-HALF,h-.28),(x0,y+HALF,h-.28),
            (x1,y+HALF,H-.28),(x1,y-HALF,H-.28)],'a8a989')

def landing(m,x1,x2,h):
    g=rect(x1,FIRST,x2,LAST)
    m.prism(g,h-.233,.231,'a6a273','b9b298',bottom=True)
    m.poly(g,h,'e9e6db','west_tile',2.678)

def leaf(m):
    # Standard painted door, high vent and deeply shadowed metal frame.
    m.box(0,.017,.014,.991,.035,2.483,'434e4d')
    m.box(0,.043,.04,.893,.021,2.108,'869999')
    for u in (-.476,.476):m.box(u,.06,.004,.043,.09,2.452,'657472')
    for h in (.035,2.141,2.452):m.box(0,.059,h,.973,.068,.033,'677a78')
    for j in range(4):m.box(0,.061,2.206+j*.058,.9,.032,.015,'9aa8a4')
    m.box(-.367,.062,.939,.048,.032,.201,'b4b9ae')
    m.box(-.33,.101,1.038,.127,.042,.028,'3d4d4a')
    m.box(.977,.043,2.036,.685,.074,.335,'415053')
    for j in range(5):m.box(.977,.086,2.059+j*.066,.657,.051,.014,'a8b0ab')

def frontage(m,d):
    # Galvanised uprights divide the steel window and the covered passage.
    for y in (-525.08,-530.90):
        m.box(-538.777,y,.12,41.3,.186,.128,'888275')
    for k in range(1,7):
        z=storey(k)
        for side,y,wall in ((1,-525.08,-523.70),(-1,-530.90,-532.26)):
            m.poly(rect(-565.515,min(y,wall)+.016,-518.134,max(y,wall)-.016),
                   z+.006,'e7e6dd','west_tile',2.677)
            m.box(-541.83,y,z-.296,47.372,.109,.302,'b0aa78')
            for h in (.214,.476,.743,1.019):
                m.box(-541.83,y,z+h,47.396,.05,.053,'507b69')
            for x in seq(-565.402,-518.244,17):
                m.box(x,y,z+.017,.062,.076,1.035,'6d8b7e')
            for j in range(11):
                x=-562.668+j*4.04
                d.fitting(leaf,x,wall-side*.014,z+.017,pi if side==1 else 0.)
                if j%2==0:
                    d.box(x,y+side*.63,z+2.821,.884,.124,.049,'e3ece9',
                          mat='west_strip' if (j+k)%5 else 'ceramic')
            d.box(-541.86,wall-side*.026,z+.021,47.08,.031,.123,'8f8d81')
            d.box(-541.86,y+side*.162,z+2.772,47.165,.077,.072,'96997f')
        # The door plane is set back from the last stair. The west side must
        # remain open at each floor where the landing meets the cross gallery.
        for xx in (-565.47,-559.425):
            for yy in (FIRST+.184,LAST-.186):
                m.box(xx,yy,z-.07,.236,.236,3.394,'d9d1b9')
    for xx in seq(-558.447,-518.417,7):
        for yy in (FIRST,LAST):
            m.box(xx,yy,.103,.313,.321,22.731,'d7d1bf')
    for sy in (FIRST+.344,LAST-.338):
        d.pole(END+.065,sy,APRON,.064,21.359,'eae7d7',11)
        for j in range(1,7):
            d.pole(END+.065,sy,storey(j)+.261,.079,.094,'bdbdae',11)

def staircase(m,d):
    for k in range(6):
        z=storey(k);next_z=storey(k+1)
        mid=(z+next_z)*.5
        landing(m,WEST-.01,LAND,z)
        landing(m,TURN,END,mid)
        m.meta.setdefault('soffit',[]).append([round((TURN+END)*.5,3),round(mid+2.671,3),MIDDLE,'cool'])
        m.meta['soffit'].append([round((WEST+LAND)*.5,3),round(next_z-.525,3),MIDDLE,'cool'])
        if k:
            for j,x in enumerate((-559.37,-545.92,-530.57)):
                y=-524.464 if (k+j)%2 else -531.581
                m.meta['soffit'].append([x,round(z+2.645,3),y,'cool'])
        pipe_guard(m,(END-.058,FIRST+.128),(END-.058,LAST-.128),mid)
        for y in (FIRST+.094,LAST-.094):
            pipe_guard(m,(TURN,y),(END-.077,y),mid)
        run(m,d,LAND,TURN,UP,z,mid)
        run(m,d,TURN,LAND,BACK,mid,next_z)
        d.box((TURN+END)*.5,MIDDLE,mid-.287,.179,1.239,.059,'e1ebec',mat='west_strip')
        d.box((WEST+LAND)*.5,MIDDLE,next_z-.295,.157,1.331,.061,'ebf1ef',mat='west_strip')
    landing(m,WEST-.01,LAND,storey(6))
    pipe_guard(m,(LAND,MIDDLE+.031),(LAND,LAST-.078),storey(6))
    m.box((WEST+END)*.5,MIDDLE,22.501,END-WEST,5.827,.295,'9f9d85','c6c5b7')
    m.box((TURN+END)*.5,MIDDLE,22.319,1.722,.179,.222,'d6d4bd')

def walk_and_parking(m,d):
    # Yellow parking limits run parallel to the camera's path into the court.
    house=rect(-569.997,-529.279,-567.077,-505.49)
    cross=rect(-567.252,-529.094,-565.475,-525.19)
    m.poly((house|cross)-rect(WEST-.01,FIRST,LAND,LAST),APRON,'f2f2e9','west_tile',2.459)
    m.poly(rect(-571.,-524.864,-567.077,-517.47)-house,.179,'e7e6db','west_tile',2.459)
    m.poly(rect(-566.927,-524.574,-560.823,-520.747),.186,'e0e0d9','west_tile',2.459)
    for xx in (X-1.092,X+1.092):
        d.box(xx,-516.978,.192,.106,22.884,.007,'d7a835')
    d.box(-566.648,-525.14,.191,3.756,.098,.008,'d7ac3b')
    # Horizontal utility pipe, square-faced gate piers and shaded base tiles.
    for sy in (-523.14,-518.78,-514.96,-510.21,-505.797):
        m.box(X-1.767,sy,.146,.329,.329,3.097 if sy<-517.54 else 4.191,'d5d4c5')
        d.box(X-1.767,sy,.142,.343,.337,.291,'afa690')
    m.pole(X+.973,-517.535,.19,.086,2.79,'9f362e',10)
    for h in (.54,1.75,2.724):
        d.pole(X+.973,-517.535,h,.096,.044,'b19483',10)
    for j in range(4):
        y0=-523.115+j*4.296
        m.box(X-1.781,y0+2.123,.177,.172,4.289,.616,'a16e5a')
        d.wall((X-1.683,y0+.018),(X-1.683,y0+4.23),.186,.578,
               'aa7562','entry_plaster',1.63,.321)
        d.box(X-1.735,y0+2.146,.756,.234,4.294,.058,'c7a88c')
        for z in (.829,1.534,2.654):
            d.rod((X-1.744,y0,z),(X-1.744,y0+4.306,z),.022,'8d9491',7)
        for y in seq(y0+.056,y0+4.24,26):
            d.pole(X-1.75,y,.784,.014,1.918,'a8aca7',6)
    for sy in (-514.375,-510.684,-507.482):
        hedge(X+2.357,sy,.803,.158)
    # West-facing passage lighting and the flush fluorescent cover strips.
    for sy in (-526.947,-522.418,-519.781):
        d.box(X,sy,2.872,.216,1.328,.061,'a1a19b')
        d.box(X,sy,2.85,.187,1.196,.031,'ddebea',mat='west_strip')
        m.meta.setdefault('soffit',[]).append([X,2.676,sy,'cool'])
    # Short return to the parking bays, with the narrow planting island
    # visible past the bottom tread. No tiles overlap the through path.
    m.poly(rect(-566.94,-530.089,-559.366,-524.631)-cross-
           rect(WEST-.018,FIRST,LAND+.009,LAST),.178,'e7e6df','west_tile',2.459)
    m.poly(rect(-559.31,-530.73,-518.251,-525.22),.174,'939d7e','lawn',3.86)
    for sy in (-530.817,-525.18):
        m.box(-538.813,sy,.126,41.153,.093,.145,'949387')
    for x in seq(-558.61,-519.1,24):
        hedge(x,-528.32,1.137+.16*sin(x*.163),.143)
        hedge(x+.156,-527.186,.739+.081*cos(x),.14)
    reserve(house.buffer(.948));paved(house)

def create(sc):
    from west_quarter import finishes
    from frontage import prepare
    finishes();prepare()
    m=Mesh('05 生活西区','西三栋 · 天井双跑楼梯')
    d=Mesh(TRIM_LAYER,'西三栋 · 走廊五金')
    frontage(m,d);staircase(m,d);walk_and_parking(m,d)
    sc.finish(m);sc.finish(d)
    sc.poi('西三内院楼梯',-562.388,-527.974,4.847,18.,1.553,.264,
           '生活西区','西三天井 西三楼梯 宿舍楼梯')
    sc.landmarks[-1]['arrival']=[-566.94,UP,APRON,90.,8.4]
