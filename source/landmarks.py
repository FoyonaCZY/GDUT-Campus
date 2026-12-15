"""Library, waterside administrative buildings, main gate and cultural centre."""
from academic import *

def library(sc):
    import library_roof
    library_roof.panes()
    m=Mesh('01 校园地标','图书馆 · 校史馆',cad=134,floors=7)
    p=B[134];cx,cy=p.centroid.coords[0]
    x,y,X,Y=p.bounds
    register(p)
    # The stack is set back from a grid of pillars. Upper elevations are
    # punched on all four sides, with a continuous ring around an open atrium.
    area=rect(x,y,X,Y)
    atrium=rect(cx-12,cy-11,cx+12,cy+11)
    for i,(z,H,d) in enumerate([(0,5.5,7.2),(5.5,6.35,6.45),(11.85,24,4.55)]):
        inner=dil(area,-d)
        if i==2:
            for a,b,l,n in edges(inner):
                m.wall(a,b,z,H,'858d91','reading',4.0,4.)
                column_grid(m,a,b,18,z,H,.105,'878d87',False)
        m.prism(inner-atrium,z+H-.47,.47,ivory,'aeaeaa',bottom=True)
    from library_hall import public_hall
    public_hall(m,cx,cy,atrium)
    # Exterior and inner stacks have independent topology. Leave the
    # stair undercrofts and the double-storey corner loggias clear.
    from library_sections import structure
    from frontage import prepare
    prepare()
    outside,window_leaves=structure(p.bounds)
    # Roof terrace, four boxy mechanical pavilions and open pergolas
    m.poly(rect(x+4.55,y+4.55,X-4.55,Y-4.55)-atrium,35.86,'787672','roof',5)
    for a,b,d,n in edges(atrium):
        rail(m,a,b,35.88,1.18,white,True)
    library_roof.roof(m,cx,cy)
    # Entrance and lettering on the elevation facing Innovation Avenue.
    for dy in (-3.6,0,3.6):
        m.box(X+1.748,cy+dy,13.943,.126,.075,2.271,'9a8d71')
    sign(m,'library','图书馆',X+1.833,cy+.055,13.859,10.05,3.275,(0,1),'513c21',kai=True)
    sign(m,'library','图书馆',X+1.968,cy,13.925,10.05,3.275,(0,1),'d4a045',kai=True)
    # Entrance glazing and automatic leaves share the actual opening cut
    # in library_sections. Keep only the high suspended soffit here.
    for j in range(18):
        m.beam((X-6.29,cy-6.4+j*.752),(X-.15,cy-6.4+j*.752),13.691,.062,.085,'9f8262')
    for sy0 in [cy-7.14,cy+7.14]:
        m.box(X-3.9,sy0,5.55,.45,.45,2.6,'354c52')
        m.box(X-3.9,sy0,8.13,.46,.46,.085,'928b76')
    sc.finish(m)
    sc.finish(outside)
    sc.finish(window_leaves)
    sc.poi('图书馆',cx,cy,16,181,1.04,.31,'地标','工大魔方 校史馆 图书馆中庭 总服务台 GDUT Library')
    # Fan-shaped western forecourt and striped eastern forecourt.
    m=Mesh('01 校园地标','图书馆前坪与湖畔步道')
    front=rect(254.7,102,353,183)
    fan=Polygon([(221,100),(184,73),(142,73),(119,116),(119,161),(134,190),(184,216),(212,225),(248,208),(290,187),(255,172),(210,175)])
    g=clean(union([front,fan.buffer(0),area.buffer(19,quad_segs=4),rect(182,74,251,119)]).difference(water.buffer(2)))
    reserve(g);paved(g)
    m.surface(g,.163,'plaza')
    for u in range(104,183,3):
        m.surface(rect(259,u,352.6,u+.846),.168,'plaza','d5d6d4')
    for u in (115,136,167):
        m.surface(rect(259,u,352.6,u+11),.173,'plaza','e0dfda')
    for u in range(10):
        r=41+u*4
        m.surface(frame(rect(cx-r,cy-r,cx+r,cy+r),.87).intersection(g).difference(front),.187,'plaza','b6bac2')
    for angle in (2.33,2.83,3.2,3.68,4.3,1.93,1.34):
        c=path([(cx,cy),(cx+cos(angle)*135,cy+sin(angle)*135)],6.5)
        m.surface((c&g)-area,.203,'plaza','d4d3d9')
    sc.finish(m)
    sc.poi('团结湖',261,266,3.5,133,.74,.36,'地标','人工湖 湖心')
    sc.poi('勤奋广场',403,137,2,145,-.78,.58,'地标','创新大道')
    m=Mesh('01 校园地标','勤奋广场 · 环带与树阵')
    # 001, top-down. Only the two inner circles are complete. The lower
    # tiled bands spread towards the lake and terminate against the tree line.
    cx,cy=399.45,127.75
    g=union([disk(cx,cy,20.1,36),Polygon([(381,121),(421,124),(418,195),(366,195),(366,143)])])
    g=clean(g.intersection(disk(cx,cy,69.05,48)))
    m.surface(g,.167,'walk','f8f4e8')
    for r in [2,8.7,17.5,26.5,35.6,44.7,53.8,62.9,68.99]:
        arc=frame(disk(cx,cy,r,48),1.32 if r>3 else .56).intersection(g)
        m.surface(arc,.19,'plaza','c58e6a')
    m.poly(disk(cx,cy,.56),.2,'b28c71')
    reserve(g);paved(g)
    for yy in seq(136,187,7):tree(369.6,yy,'broad',.51,.17)
    for yy in seq(128,192,8):tree(419.7,yy,'broad',.91,.04)
    for yy in [101,107]:
        for sx in [377,384,392,405,413,421]:tree(sx,yy,'broad',.84,.13)
    for t in [-1.,1.]:
        for q in range(5):tree(cx+t*(16+q*.59),132-q*3.6,'broad',.52,.23)
    for yy in [105,162]:
        for sx in seq(463,583,14):tree(sx,yy,'broad',1.03,.03)
    for sx in (465,580):
        for yy in seq(88,158,9):tree(sx,yy,'broad',.92,.04)
    for y0 in (208,259,317):
        for sx in (373,381,408,417):
            for yy in range(y0,y0+27,9):tree(sx,yy,'broad',.98,.04)
    for sx,sy in [(464,121),(472,140),(563,119),(574,138),(397,222),(387,245)]:
        tree(sx,sy,'flower',.92,.02)
    for t in (0,1):
        xy=(473+78*t,136)
        m.surface(path([xy,(515,136)],2.5),.103,'walk','eee8d9')
    m.surface(path([(515,86),(515,159)],2.7),.117,'walk','e2d6c8')
    sc.finish(m)


from granite import monument as inscription
def south(sc):
    # Two waterside court buildings, connected at the back of the entrance.
    for bid,name in ((21,'综合楼'),(22,'行政楼')):
        g=B[bid]
        if bid==21:g=g-rect(297,421,339,434)
        else:g=g.intersection(rect(274,486,353,538))
        x,y,X,Y=g.bounds
        m=Mesh('01 校园地标',name,cad=bid,floors=6)
        h=block(m,g,6,'lab','e9ddcc','c7b8ab',4.55,openfloor=True,top=False)
        # Open lower levels and perimeter columns extend into the lake.
        for sx in seq(282,349,8):
            for sy in (y+1.25,Y-1.4):
                m.pole(sx,sy,-1.85,.62,32.28,'dfd9cd',12)
        for a,b,d,v in edges(g):
            if d<12:continue
            for j in range(1,6):
                reach=[.68,1.09,1.63,1.3,1.9][j-1]
                m.beam(offset(a,v,reach/2),offset(b,v,reach/2),4.55*j-.29,reach+.09,.51,'d6cab8')
                rail(m,offset(a,v,reach),offset(b,v,reach),4.55*j+.1,1.03,'dbd9d1')
                if d>27 and j in [2,4,5]:
                    for t in [.2,.54,.83]:
                        u=offset(at(a,b,t-.054),v,reach+.09)
                        p=offset(at(a,b,t+.054),v,reach+.09)
                        m.beam(u,p,j*4.55+.48,.69,.51,'586631')
                        m.beam(u,p,j*4.55+.89,.61,.39,'aa4569')
        from entrances import civil_facade
        civil_facade(m,g,bid)
        top=clean(dil(g,1.45))
        m.prism(top,29.7,.77,'b4ac9d','c1bcb0',bottom=True)
        m.poly(top,30.49,'999995','roof')
        from aerial import grilles
        grilles(m,top,30.49,'lab')
        m.box(324,y+9,30.5,10.4,7.3,2.65,'d5d5c8','e9e7e2')
        for a,b,d,v in edges(top):rail(m,a,b,30.5,.82)
        sc.poi(name,(x+X)/2,(y+Y)/2,14,130,-1.07,.34,'地标')
        sc.finish(m)
    m=Mesh('01 校园地标','行政楼临水连廊')
    from entrances import civil_link
    civil_link(m)
    for j in range(1,6):
        m.box(341,468,4.55*j-.2,6.13,40,.45,'cabeac')
        rail(m,(338,449),(338,488),4.55*j+.2)
        rail(m,(344,449),(344,488),4.55*j+.2)
    for sx in [312,338.5,343.5]:
        column_grid(m,(sx,450),(sx,487),4,-2,31.75,.46,ivory)
    lattice(m,311,449,344,488,29.83,'cbc7bb',7,10)
    sc.finish(m)
    m=Mesh('01 校园地标','会议中心',cad=23,floors=2)
    shell=B[23].simplify(.55)
    block(m,shell,2,'glazing','d9d4cc','c7c0b7',5.5,top=False)
    m.prism(shell.buffer(2.25),11.6,.58,'c4c2b8','bab8b0',bottom=True)
    m.prism(dil(shell,-6),12.18,1.08,'dcd7cc','a6aaab')
    for j in range(2):m.box(480,497+j*16,13.26,13,12,.77,'909e9e','c6d5d3')
    sc.poi('会议中心',472,510,8,110,.73,.49,'地标')
    sc.finish(m)
    m=Mesh('01 校园地标','南门 · 共享平台与架空层')
    from aerial import platform
    deck=platform(m,shell)
    for sx in seq(368,448,8):
        for sy in seq(379,567,16):
            if deck.buffer(-.88).contains(Point(sx,sy)) and abs(sy-556)>5.5:
                m.pole(sx,sy,0,.44,4.8,'ddd9d0',10)
    for a,b,d,v in edges(deck):
        if d>20 and abs(v[0])>.75 and (a[0]<372 or a[0]>443):rail(m,a,b,5.55,1.11,'dadbd7')
    for a,b,start,end in [(369,426,346,373),(369,534,346,373),(439,533,435,451)]:
        stairs(m,(a,b+15),(a,b-1),6.5,5.55,9.1)
        m.box((start+end)/2,b-4.5,8.58,end-start,7,.52,'d3cebc')
        rail(m,(start,b-8),(end,b-8),9.10,1.12,white,True)
        m.box(a,b-1.3,5.55,.77,.77,3.04,ivory)
    stairs(m,(370.98,357.52),(370.98,376.84),9.21,.142,5.55,3)
    sc.poi('南门共享平台',402.13,383.4,5.55,95,2.98,.57,'地标','棕榈庭院 共享平台')
    # Main flight, side flights and three bands of sloping planted beds.
    for x,w in [(376,20),(408,20),(440,20),(464.5,13)]:
        stairs(m,(x,597.7),(x,571),w,.17,5.55,4 if w==20 else 2)
    for x,w in [(392,12),(424,12),(454,8)]:
        for i,col in enumerate(['b7c646','784556','536e32']):
            t0=i/3;t1=(i+1)/3
            y=571+t0*26.7;Y=571+t1*26.7
            z=6-5.36*t0;Z=6-5.36*t1
            m.tile([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,Y,Z),(x-w/2,Y,Z)],col,'hedge',3,2)
            for j in [-1,1]:
                u=x+j*w/2
                p=[(u,y,0),(u,Y,0),(u,Y,Z),(u,y,z)]
                m.face(p if j==1 else p[::-1],col,'hedge')
            if i==2:m.wall((x+w/2,Y),(x-w/2,Y),.13,Z-.13,col,'hedge',2,.3)
    for sx in [384,432]:
        for i,col in enumerate(['df5c4d','f4c953','389ebe','84bb60','de405a','fbad3f','2d7ab8']):
            sy=537.5+3.05*i
            m.pole(sx,sy,5.55,.74,1.05,'71797b',8,.45)
            m.pole(sx,sy,6.27,.078,12.7,'eeeae2',8,.05)
            for j in range(8):
                def fp(t,z):return (sx+2.68*t,sy+.35*sin(i+7*t),z-.28*t+.12*sin(t*6))
                m.face([fp(j/8,18.85),fp((j+1)/8,18.85),fp((j+1)/8,17.22),fp(j/8,17.22)],col,'fabric')
    m.box(408,557,5.55,3.7,3.7,.47,'9b968d')
    m.pole(408,557,5.95,.12,17.4,'ededdf',12,.08)
    m.face([(408,557,23.3),(411.8,557.5,23.09),(411.8,557.5,20.49),(408,557,20.8)],'ce3332','fabric')
    for dx,dz,r in [(.635,.65,.36),(1.26,.25,.117),(1.52,.5,.117),(1.52,.88,.117),(1.26,1.16,.117)]:
        for i in range(5):
            def sp(k):
                t=k*pi*2/5
                u=dx+r*sin(t);v=dz-r*cos(t)
                return (408+u,557.014+u*.5/3.8,23.3-v-u*.21/3.8)
            m.face([sp(i),sp(i+2),sp(i+3)],'fbe14d','fabric')
    for sx,sy in [(413,530)]:tree(sx,sy,'palm',1.03,.19)
    for sx,sy in [(405,528),(420,526),(415,533),(410,532),(410,524.6),(420,532.2),(407.4,530.8)]:
        if not deck.buffer(.45).contains(Point(sx,sy)):tree(sx,sy,'palm',1.142,.174)
    reserve(deck);reserve(rect(350,360,480,630))
    sc.finish(m)
    m=Mesh('01 校园地标','南门 · 跨楼网架')
    for y,Y in [(408,449.2),(488,537.7)]:
        for x in [348.1,356.5,365,373.4,381.7,432.1,440.5,449.1]:
            for sy in seq(y+1.9,Y-1.9,5 if y<420 else 6):
                z=0 if x<365 else 5.55
                if x>=432 and y>420:z=12.4
                if x<352:z=26.87
                if y>420 and x>=432 and sy>528:z=0
                if y<420 and x>=432:z=28.64
                m.column(x,sy,z,.81,30.06-z,'stucco',1,24)
                for z1 in seq(3,28,9):
                    if z1>z:m.pole(x,sy,z1,.824,.067,'968e82',12)
        # Two broad grilles separated by a slot, with slim infill beams.
        for v,w in [(y,(y+Y)*.5-3.1),((y+Y)*.5+3.1,Y)]:
            lattice(m,346,v,451,w,30.2,'e0e7e9',31,3)
            for b in (v,w):
                m.box(398.5,b,29.42,106,.88,1.54,'e7e7e2')
                rail(m,(346,b),(451,b),30.96,.95,'d5ddd5',True)
            for sx in (347,365,382,432,450):
                m.box(sx,(w+v)/2,29.25,1.11,w-v+.28,1.35,'cfd4cf')
        for x in [346,365,382,432,450]:
            m.box(x,(Y+y)/2,29.89,1,Y-y,1.07,'d4d9d6')
    # 011–014. Pale diagonal braces and thin transverse roof members.
    for y,Y in [(408,449.2),(488,537.7)]:
        for sy in (y+.06,Y-.06):
            for sx in (348.1,365,381.7,432.1,449.1):
                m.rod((sx,sy,27.94),(sx,sy,30.91),.23,'e6e5df')
            for sx in seq(383,431,12):
                m.rod((sx,sy,29.54),(sx+.78,sy,30.76),.079,'aeb2af')
        for d in (2.3,6.4,-6.4,-2.3):
            m.beam((382,(y+Y)/2+d),(432,(y+Y)/2+d),29.69,.17,.22,'ebece8')
    sc.finish(m)
    m=Mesh('01 校园地标','工大广场 · 校名石')
    plaza=Polygon([(364,550),(481,550),(482,612),(457,628),(397,648),(364,652)])
    m.surface(plaza,.182,'plaza','d7d8df')
    for x in [369,391,413,435,457]:
        m.surface(rect(x,598,x+10.3,649).intersection(plaza),.191,'plaza')
    inscription(m,454,601)
    for x,y in [(376,627),(411,626),(471,612),(388,639)]:
        tree(x,y,'broad',.72,.25)
        m.box(x,y,.16,4.1,4.1,.19,'999b91','7b934f')
    for x in seq(368,477,15):
        for y in (600.35,612.35):
            if not plaza.contains(Point(x,y)) or abs(x-454)<5:continue
            m.box(x,y,.188,.61,.61,.07,'8d8b80')
            m.box(x,y,.259,.48,.48,.026,'c3bc9c')
    for sx in (376,408,440,464.5):
        for sy in seq(571.5,597,6):
            z=5.55-(sy-571)*.201
            for dx in (-9.82,9.82) if sx!=464.5 else (-6.31,6.31):
                m.rod((sx+dx,sy,z+.07),(sx+dx,sy,z+.98),.054,'f0efe8')
    reserve(plaza);paved(plaza)
    sc.finish(m)
    sc.poi('南门',403,527,14,211,-.19,.19,'地标','广工正门 广东工业大学')
    sc.poi('工大广场',445,583,8,72,-.25,.17,'地标','校名石')
