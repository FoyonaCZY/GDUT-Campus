"""Sport and cultural district. Pitch, lanes, courts, stands and pool dimensions in metres."""
from architecture import *
from shapely.affinity import rotate
sand='e4cfaa'
def lights(m,x,y,h=19):
    m.pole(x,y,.12,.24,h,'b5bfc1',10,.13)
    m.box(x,y,h,3.54,.42,1.93,'606e76')
    for u in range(4):
        for v in range(2):
            m.box(x-1.32+u*.88,y,h+.05+v*.94,.72,.64,.78,'e0ebe3')

def field(sc,x,y,main):
    title='中心田径场' if main else '湖西田径场'
    m=Mesh('07 体育场地',title)
    # Semicircle radius and centre separation of a 400 m oval.
    r=36.5;half=(400-2*pi*(r+.3))/4
    spine=LineString([(x,y-half),(x,y+half)])
    apron=rect(x-53,y-99,x+53,y+99)
    m.poly(apron,.13,'529e8c','concrete')
    m.poly(spine.buffer(r+10.65,quad_segs=40),.17,'bd5e4d','asphalt',19)
    m.poly(spine.buffer(r,quad_segs=40),.18,'b7765c','asphalt',19)
    for j in range(9):
        lane=spine.buffer(r+1.22*j,quad_segs=38)
        m.poly(frame(lane,.105),.2,'f3dfd2')
    from stadium_details import race_numbers
    race_numbers(m,x,y,r,half)
    w=34 if main else 32
    h=52.5 if main else 50
    pitch=rect(x-w,y-h,x+w,y+h)
    for i in range(14):
        yy=y-h+2*h*i/14
        m.poly(rect(x-w,yy,x+w,yy+2*h/14),.218,'729b4e' if i%2==0 else '7ea951','grass',13)
    m.poly(frame(pitch,.15),.236,white)
    m.stroke([(x-w,y),(x+w,y)],.238,.15,white)
    m.arc(x,y,.24,9.15,.16,white)
    m.poly(disk(x,y,.26),.241,white)
    for s in (-1,1):
        yy=y+h*s
        for d,u in [(16.5,20.16),(5.5,9.16)]:
            m.stroke([(x-u,yy),(x-u,yy-d*s),(x+u,yy-d*s),(x+u,yy)],.244,.145,white)
        m.arc(x,yy-11*s,.244,9.15,.13,white,-pi/2*s-.92,-pi/2*s+.92,24)
        m.poly(disk(x,yy-11*s,.19),.24,white)
        for t in [-1,1]:
            u=x+t*3.66
            m.pole(u,yy,.23,.078,2.44,white)
            m.rod((u,yy,2.65),(u,yy+s*1.7,.24),.052,white)
        m.beam((x-3.66,yy),(x+3.66,yy),2.62,.13,.14,white)
        m.wall((x-3.66,yy+s*1.65),(x+3.66,yy+s*1.65),.24,2.4,'e7eae8','net',5,2)
        for t in [-1,1]:lights(m,x+51*t,y+s*76,29 if main else 17)
    reserve(apron);paved(apron)
    sc.finish(m)
    sc.poi(title,x,y,1,243,1.32,.61,'运动场','操场 足球场 跑道')

def stands(sc):
    m=Mesh('07 体育场地','中心田径场 · GDUT看台与张拉膜')
    # The blue and green bleachers face east. The five centre bay colours
    # and letter order follow the 2026 GDUT field photographs.
    from stadium_details import seats,trim_stand
    seats()
    y0=-158;run=150;x=-257
    # 083–088. Pilotis are visible under the lower bank and the press
    # boxes on the back edge are set well below the tensile canopy.
    deck=rect(-277.55,-158,-256.,-8)
    m.prism(deck,2.54,.38,'dddcd3','cecdc5',bottom=True)
    m.box(-276.2,-83,12.89,3.82,150,.67,'bebeb7')
    for sy in seq(-157.45,-8.55,18):
        for sx in (-276.2,-268.5,-257.36):
            h=13.05 if sx<-274 else (8.7 if sx<-263 else 3.1)
            m.box(sx,sy,.07,.56,.49,h,'e8e5d9')
        m.rod((-257,sy,2.81),(-275,sy,13.1),.245,'ccc9bd',6)
    for sy in (-135,-100,-66,-32):
        m.box(-270,sy,.12,7.7,7.36,3.24,'b4b4af')
        m.box(-266.1,sy,.19,.14,4.39,2.12,'374749')
    for sy in (-108.9,-83,-57.1):
        m.box(-274.85,sy,13.24,4.53,9.4,2.95,'d9d8d0')
        m.box(-272.55,sy,14.25,.122,8.84,1.47,'374957')
        m.box(-274.85,sy,16.19,4.95,9.64,.22,'f0eee5')
    rail(m,(-275.5,-157),(-275.5,-8),13.54,1.12,white,True)
    for j,c in enumerate(['297fb3','30866a','b04345','30866a','297fb3']):
        y=y0+run*j/5
        for k in range(21):
            z=2.9+k*.52
            u=x-k*.87
            m.box(u,y+15,z-.55,.89,29.9,.56,c)
            m.box(u+.4,y+15,z-.08,.15,29.35,.25,c)
            m.wall((u+.48,y+1.69),(u+.48,y+27.21),z-.21,.385,c,'chairs',3.08,1)
            if k%3==0:m.box(u+.41,y+15,z+.176,.09,26.95,.036,tint(c,.78))
            # The aisle at the top of each section has a recessed doorway.
            if j!=2 and 8<=k<=14:
                dy=6.6 if j<=1 else 23.4
                m.box(u+.36,y+dy,z+.2,.83,2.8,.37,'2e3637')
                for s in [-1,1]:m.box(u+.18,y+dy+1.52*s,z+.23,.94,.31,1.3,white)
                if k==14:m.box(u,y+dy,z+.3,1.21,3.29,.94,white)
            for dy in (1,27.8):m.box(u,y+dy,z+.12,.88,1.9,.21,'cdcdc6')
        if j!=2:
            key='TU DG'[j]
            # A letter is projected on the slope of each bank of benches.
            pattern={'T':['11111','00100','00100','00100','00100','00100','00100'],
                     'U':['10001','10001','10001','10001','10001','10001','01110'],
                     'G':['01111','10000','10000','10111','10001','10001','01111'],
                     'D':['11110','10001','10001','10001','10001','10001','11110']}[key]
            for row,v in enumerate(pattern):
                for col,s in enumerate(v):
                    if s=='1':
                        for a in (0,1):
                            k=17-row*2-a
                            m.box(x-k*.87+.16,y+21-col*3,2.58+k*.52,1.01,3.08,.57,'f4f5e9')
        else:
            for i in range(48):
                t=2*pi*i/48;k=10+6.6*cos(t)
                m.box(x-k*.87,y+15+7*sin(t),3.22+k*.52,.97,.9,.29,'dfd8cd')
        for sx in [-275,-257]:column_grid(m,(sx,y),(sx,y+30),3,0,3,.36,ivory)
        m.box(-256.8,y+15,2.34,2.3,30,.52,'e3ddd4')
        rail(m,(-255.71,y+.36),(-255.71,y+29.64),2.87,.89,'dfe2dd',True)
        if j==2:
            for s in (-1,1):
                stairs(m,(-250.6,y+15+s*10.8),(-250.6,y+15+s*1.8),3.3,.16,2.93,2)
                m.box(-253,y+15+.92*s,2.59,8,.124+1.95,.35,'e7e5de')
    trim_stand(m,x,-83.)
    # Six joined tensile cones with curved eaves and steel supports.
    for i in range(6):
        sy=-135+i*17.4
        cx=-267.5;cy=sy+8.7
        m.pole(cx,cy,10.46,.175,15.14,'acaea6')
        for sx in (-272.05,-261.6):
            z0=12.18 if sx<-264 else 6.16
            m.pole(sx,cy,z0,.205,16.72-z0,'dbd9cd')
            for d in [-1,1]:
                m.rod((sx,cy,13.17),(sx,cy+d*7.97,17.93),.131,'e8e4d7')
                m.rod((sx,cy,16.35),(sx+d*8.73,cy,17.97),.123,'e0e1d8')
                m.rod((cx,cy,24.88),(cx+15.8*d,cy-8.7,18.9+.9*d),.036,'fffdf8')
            m.rod((sx,sy,17.93),(sx,sy+17.4,17.93),.14,'d8d5c9')
        for dy in (-8.7,0,8.7):
            m.rod((cx-15.8,cy+dy,17.64),(cx+15.8,cy+dy,18.85),.159,'e8e7df')
        for sx in [-277,-263]:
            m.rod((sx,cy,11.5),(cx,cy,23.4),.19,'c8cbc4')
        def roof(a,b):
            u=max(abs(a),abs(b))
            return (cx+15.8*a,cy+8.7*b,16.7+7*(1-u)**2+1.1*(a**2+b**2)+.9*a)
        for ia in range(-7,7):
            for ib in range(-5,5):
                m.face([roof((ia+p)/7,(ib+q)/5)for p,q in [(0,0),(1,0),(1,1),(0,1)]],'fffefa','fabric')
    reserve(rect(-285,-168,-242,4))
    m.poly(rect(-257,-158,-242,-8),.154,'638577','asphalt')
    sc.finish(m)
    sc.poi('田径场看台',-264,-83,9,161,1.55,.315,'运动场','GDUT')
def gym(sc):
    m=Mesh('07 体育场地','体育馆 · 主馆与风雨操场',cad='52,130,132')
    podium=union([rect(-445,-178,-279,-65),rect(-370,-79,-278,-55)])
    register(podium)
    m.prism(podium,0,4.75,'d1cdbf','dedbd1')
    for a,b,d,v in edges(podium):
        m.wall(offset(a,v,.012),offset(b,v,.012),1,2.78,'cad5db','glazing',d/22,.52)
        column_grid(m,a,b,max(1,round(d/8.2)),.05,5.25,.41,white)
    m.prism(dil(podium,1.4),4.86,.61,'e3ded4','d6d2c9')
    for a,b,d,v in edges(dil(podium,1.4)):
        cuts=union([rect(-317.15,-181.,-310.55,-177.),rect(-429.35,-69.,-396.7,-62.)])
        line=LineString([a,b])-cuts
        for piece in getattr(line,'geoms',[line]):
            if piece.length>.53:rail(m,piece.coords[0],piece.coords[-1],5.47)
    g=rect(-431.23,-168.28,-357.93,-86.73)
    m.prism(g,5.47,13,ivory,'c7c6be')
    for a,b,d,v in edges(g):
        m.wall(offset(a,v,.09),offset(b,v,.09),13.36,4.86,'c1d9da','glazing',4,.7)
        column_grid(m,a,b,12,5.5,13.6,.31,white)
        m.beam(offset(a,v,1.4),offset(b,v,1.4),17.76,3.1,.46,white)
    import arena
    arena.metal_hip(m)
    arena.platform(m)
    arena.bridge(m)
    sc.poi('体育馆北侧天桥',-313.83,-221.,6.4,91.,-.94,.49,'道路','体育馆 连廊')
    m.pole(-406,-180,.26,7.9,6.3,ivory,24)
    stairs(m,(-413,-48),(-413,-66),32,.14,5.48,4)
    sc.finish(m)
    sc.poi('体育馆',-385,-121,10,185,-.46,.49,'运动场','多功能体育馆')
    m=Mesh('07 体育场地','游泳中心 · 双池与连廊')
    p=rect(-379,-62,-285,2)
    reserve(p)
    m.prism(p,.02,4.47,'c7c6bb','dfded7')
    for x,c in [(-354,'56abc5'),(-314,'4085a9')]:
        g=rect(x-13.1,-59,x+13.1,-9)
        m.poly(g,4.53,c,'pool',6)
        m.poly(g.buffer(1)-g,4.62,white)
        for sx in seq(x-12.5,x+12.5,10):
            m.beam((sx,-59),(sx,-9),4.55,.16,.06,'f3df88')
        for sx in seq(x-11.25,x+11.25,9):
            m.box(sx,-7.8,4.49,.72,.8,.5,'eeeeea','6095b0')
            m.beam((sx,-57),(sx,-11),4.54,.12,.01,'2a658a')
    for a,b,d,v in edges(p):
        column_grid(m,a,b,round(d/9),.1,4.78,.29,white)
        m.beam(a,b,4.58,1,.24,white);rail(m,a,b,4.77)
    for o in [rect(-284,-8,-271,24),rect(-283,15,-131,24)]:walkway(m,o,4.9)
    sc.finish(m);sc.poi('游泳中心',-332,-31,4,110,.29,.69,'运动场','泳池')

def fence(m,x,y,X,Y,h=3.2,gate=None):
    for a,b,d,v in edges(rect(x,y,X,Y)):
        segments=[(a,b)]
        if gate is not None and abs(v[1])>.99:
            p=at(a,b,(gate-a[0])/(b[0]-a[0]))
            segments=[(a,offset(p,(v[1],0),1.72)),(offset(p,(v[1],0),-1.72),b)]
        for start,end in segments:
            length=math.dist(start,end)
            m.wall(start,end,.14,h,'48695d','net',length/3.2,h/3.2)
            column_grid(m,start,end,max(1,round(length/5.5)),.11,h,.059,'426457',False)
            m.beam(start,end,.1+h,.076,.085,'4a6d61')
def court(m,x,y,kind):
    tennis=kind=='tennis';volley=kind=='volley'
    w,h=(5.49,11.885) if tennis else ((4.5,9) if volley else (7.5,14))
    col='5a9683' if tennis else ('ce8466' if volley else '457cab')
    pad=rect(x-w-1.45,y-h-1.6,x+w+1.45,y+h+1.6)
    reserve(pad)
    m.poly(pad,.161,'439982' if not tennis else '477d9e','asphalt',8)
    g=rect(x-w,y-h,x+w,y+h)
    m.poly(g,.179,col,'asphalt',8)
    m.poly(frame(g,.103),.201,white)
    m.stroke([(x-w,y),(x+w,y)],.206,.101,white)
    if tennis:
        for s in [-1,1]:
            m.stroke([(x+4.12*s,y-h),(x+4.12*s,y+h)],.21,.09,white)
            m.stroke([(x-4.12,y+6.4*s),(x+4.12,y+6.4*s)],.21,.09,white)
        m.stroke([(x,y-6.4),(x,y+6.4)],.212,.09,white)
    if volley or tennis:
        H=2.48 if volley else 1.16
        for s in [-1,1]:
            m.pole(x+s*(w+.8),y,.14,.08,H,'c0cfcd')
            if volley:m.stroke([(x-w,y+3*s),(x+w,y+3*s)],.21,.1,white)
        m.wall((x-w-.8,y),(x+w+.8,y),H-.86,1,'646e70','net',12,1)
        m.box(x,y,H+.15,2*w+1.6,.064,.074,white)
    else:
        m.arc(x,y,.21,1.8,.1,white,n=24)
        for s in [-1,1]:
            y0=y+s*h
            m.poly(rect(x-2.4,min(y0,y0-5.8*s),x+2.4,max(y0,y0-5.8*s)),.19,'6a9a89')
            m.stroke([(x-2.4,y0),(x-2.4,y0-5.8*s),(x+2.4,y0-5.8*s),(x+2.4,y0)],.215,.11,white)
            m.arc(x,y0-1.55*s,.208,6.69,.11,white,-s*pi/2-1.47,-s*pi/2+1.47,24)
            m.arc(x,y0-5.8*s,.216,1.8,.1,white,n=20)
            m.box(x,y0+.79*s,.15,.29,.27,3.37,'42696c')
            m.box(x,y0-.29*s,3.34,.23,2.28,.21,'42696c')
            m.box(x,y0-1.35*s,3.03,1.75,.098,1.06,white)
            m.arc(x,y0-1.66*s,3.22,.26,.063,'db573e',n=12)
def courts(sc):
    m=Mesh('07 体育场地','室外球场')
    for x in [-372,-347,-322,-297]:
        for y in [25,57,89]:court(m,x,y,'basket')
    for x in [-271,-252,-233,-210,-191,-172,-153]:
        for y in [46,78,110]:court(m,x,y,'basket')
    for x in [-486,-471,-456,-441,-426,-411]:
        for y in ([65] if x<-460 else [53,78]):court(m,x,y,'volley')
    for x in [-580,-560,-540,-520]:
        for y in [-98,-137]:court(m,x,y,'tennis')
    for x in [-587,-569,-551,-533]:
        for y in [-30,8,46]:court(m,x,y,'tennis')
    for y in [-148,-103]:court(m,-465,y,'tennis')
    for x,y,X,Y in [(-590,-155,-512,-80),(-596,-48,-523,64),(-383,7,-287,106),(-281,29,-142,127),(-478,-168,-451,-83)]:
        fence(m,x,y,X,Y)
        for u in seq(x,X,max(1,round((X-x)/32))):lights(m,u,y,9)
        reserve(rect(x,y,X,Y));paved(rect(x-2,y-2,X+2,Y+2))
    from arena import practice
    practice(sc,m,court,fence,lights)
    for x in [-749,-729]:
        for y in [-480,-438]:court(m,x,y,'tennis')
    for x in [17,36,55,74]:
        for y in [-478,-444]:court(m,x,y,'basket')
    sc.finish(m)
    sc.poi('篮球场',-246,72,1,189,-.29,.82,'运动场','篮场')
    sc.poi('网球场',-560,-120,2,158,.02,.69,'运动场','网球中心')
    sc.poi('排球场',-450,65,2,123,.14,.63,'运动场','沙排')
    m=Mesh('07 体育场地','太极广场')
    p=disk(-443,-4,32,50)
    m.poly(p,.177,'dfdacb','stone')
    m.poly(frame(p,1.4),.204,'535a57')
    half=(p&rect(-443,-50,-409,37)).union(disk(-443,-19.5,15.5))-disk(-443,11.5,15.5)
    m.poly(half,.21,'62665f','stone',9)
    for t,c in [(-1,'eeeadd'),(1,'484e53')]:m.poly(disk(-443,-4+t*15.5,4),.24,c)
    reserve(p);paved(disk(-443,-4,34));sc.finish(m)
def cricket(sc):
    m=Mesh('07 体育场地','板球场 · 弧形看台')
    x=-700;y=-11
    m.poly(disk(x,y,87,72),.14,'c2bda8','stone')
    m.poly(disk(x,y,79,72),.17,'89ab53','grass',22)
    for j in range(-7,8,2):
        m.poly(rect(x+j*10,y-80,x+j*10+10,y+80)&disk(x,y,79,64),.18,'81a451','grass',22)
    for r in [30,71.6]:m.arc(x,y,.194,r,.15,white,n=128)
    m.poly(rect(x-1.52,y-10,x+1.52,y+10),.2,sand)
    for sign1 in [-1,1]:
        m.stroke([(x-2.4,y+sign1*8.7),(x+2.4,y+sign1*8.7)],.226,.08,white)
        for dx in [-.28,0,.28]:m.pole(x+dx,y+sign1*9.65,.22,.047,.72,white)
    for a,b in [(pi*1.01,pi*1.44),(.11*pi,.41*pi)]:
        def p(t,r):return (x+r*cos(t),y+r*sin(t))
        for i in range(11):
            r=79+i*.94
            for k in range(34):
                aa,bb=at((a,),(b,),k/34)[0],at((a,),(b,),(k+1)/34)[0]
                g=Polygon([p(aa,r),p(aa,r+.97),p(bb,r+.97),p(bb,r)])
                m.prism(g,.13,1.1+i*.49,'c9c3b7','d8ae77' if k%10!=0 else 'f3eee7')
        for t in seq(a,b,15):
            m.pole(*p(t,86),0,.21,12,white)
            m.rod((*p(t,86),12),(*p(t,74),11.35),.16,ivory)
        for aa,bb in zip(seq(a,b,36),seq(a,b,36)[1:]):
            def roof(t,r):
                z=10+9*max(0,sin((t-a)/(b-a)*pi))**1.1
                return (*p(t,r),z+(r-80)*.08)
            m.face([roof(aa,72),roof(aa,89),roof(bb,89),roof(bb,72)],'ebece7','fabric')
            m.rod(roof(aa,89),roof(bb,89),.28,white)
            m.rod(roof(aa,72),roof(bb,72),.27,white)
            m.rod(roof(aa,72),roof(aa,89),.09,ivory)
            m.rod((*p(aa,87),5.5),roof(aa,87),.092,ivory)
    reserve(disk(x,y,93))
    sc.finish(m);sc.poi('板球场',x,y,3,239,-.67,.74,'运动场','板球馆')
def sports(sc):
    field(sc,-192.6,-83.1,True)
    field(sc,-3,309,False)
    stands(sc);gym(sc);cricket(sc);courts(sc)


def culture(sc):
    # Upper glass gallery under a white floating roof, with two rounded entries.
    m=Mesh('01 校园地标','文化活动中心',cad=53,floors=2)
    g=B[53];register(g)
    x,y,X,Y=g.bounds
    pod=union([dil(g,4.2),rect(-2,-125,12,-62)]).buffer(1.5,quad_segs=6)
    m.prism(pod,.05,1.84,'b1b6b3','ceccc1')
    hall=union([rect(-73,-138,-18,-52),disk(-19,-77,17),disk(-19,-117,16),disk(-71,-86,18)])
    for v in [2.06,8.6]:
        for a,b,d,n in edges(hall.simplify(.28)):
            m.wall(a,b,v,6.35,'d9e6e8','glazing',d/15,.74)
        m.prism(dil(hall,1.5),v-.21,.48,'e7eae7','c2c1b7',bottom=True)
    wrap=rect(-81,-144,0,-45)
    for a,b,d,v in edges(wrap):
        column_grid(m,a,b,round(d/11.2),1.89,13.43,.44,'f2f0ea',True)
        rail(m,a,b,15.82,1,white)
    m.prism(wrap,15.07,.89,'eeeae6','cccbc0',bottom=True)
    m.prism(frame(wrap,1.68),15.96,.22,'fcfaf3')
    crown=union([rect(-74,-119,-37,-59),disk(-47,-93,23)])
    m.prism(crown,15.96,5.8,'eaedee','b3b6b3',mat='clad')
    m.prism(frame(crown,.37),21.76,.8,'f1f1e6')
    # Triangular glazed roof lantern above the east entrance.
    for sign1 in (-1,1):
        y=-113.1+14.41*sign1
        m.face([(-64.,-113.1,21.54),(-18.,-113.1,21.54),(-18.,y,16.13),(-64.,y,16.13)],'556769','fabric')
        m.face([(-17.98,-113.1,21.54),(-17.98,y,16.13),(-17.98,-113.1,16.13)],'495d67','fabric')
        for i in range(15):
            u=-113.1+i*sign1
            m.box(-17.912,u,16.08,.076,.075,5.5-i*.369,'627370')
        m.rod((-17.98,y,16.13),(-17.98,-113.1,21.54),.093,'dedad6')
    for u in seq(-63.,-19.,16):
        for sy in [-127.51,-98.69]:m.rod((u,sy,16.12),(u,-113.1,21.55),.068,'c9ced1')
    from calibration import culture_entry
    culture_entry(m)
    stairs(m,(-52,-28),(-52,-46),18,.12,2.15,3)
    # Landscaped approach
    p=rect(4,-143,86,-42)
    paved(p);reserve(p)
    for sy in (-128.4,-64.1):
        bed(rect(14,sy-3.8,46,sy+3.8))
        for sx in (19,29,37,44):
            tree(sx,sy,'flower',.7,.13)
        for sx in seq(15,45,16):hedge(sx,sy+2.5,.85,.15)
    for sy in [-136,-53]:
        for sx in seq(24,78,5):tree(sx,sy,'palm',.95,.1)
    # Small stepped amphitheatre on the west side.
    for j in range(6):
        u=disk(-78,-86,23+j*2)
        p=(frame(u,2.02)&rect(-115,-115,-90,-54))
        m.prism(p,.1,1.77-j*.25,'c6bdb0','e6ded2')
    paved(pod.buffer(11));reserve(pod.buffer(9))
    sc.finish(m)
    sc.poi('文化活动中心',-40,-95,10,147,1.15,.47,'地标','文化中心 文活 学生活动中心')
