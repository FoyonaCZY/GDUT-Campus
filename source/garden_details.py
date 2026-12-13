"""Human-scale landmarks in the open teaching courts and along the west walk.

The recesses, glass, benches, table silhouettes and double-sided wayfinding
follow the filmed approach. The location inside each garden is approximate.
"""
from frontage import *
import pavement

def lawn(m,x,y,w,h,seed):
    rng=random.Random(seed)
    center=rect(x-w*.5+.716,y-h*.5+.663,x+w*.5-.716,y+h*.5-.663)
    for i in range(11):
        cx=x+rng.uniform(-.43,.43)*w
        cy=y+rng.choice((-1,1))*h*.367
        shape=disk(cx,cy,rng.uniform(.483,1.314),5)
        center=center-shape if i%3==0 else center|shape
    a=clean(center.buffer(.485,quad_segs=3).buffer(-.224,quad_segs=3),.03)
    m.prism(a,.166,.052,'77785b',False)
    m.surface(a,.219,'lawn','99c971')
    return a

def cafe_set(m):
    # Central pedestal, bevelled circular top and curved chair backs.
    linen='ebe3d0'
    m.pole(0,0,.013,.253,.047,'a6aa98',14,.141)
    m.pole(0,0,.043,.043,.661,'b4b6ad',8)
    m.pole(0,0,.684,.093,.057,'e0d6c6',9,.186)
    m.pole(0,0,.736,.406,.041,linen,22,.418)
    for a in (.3,2.69,4.482):
        def pt(u,v,z):
            return (u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),z)
        for s in (-1,1):
            for t in (-1,1):
                m.rod(pt(.655+s*.181,t*.161,.431),pt(.655+s*.207,t*.192,.012),.016,'c5c4b6')
            m.rod(pt(.832,s*.183,.392),pt(.912,s*.181,.761),.021,linen)
        m.pole(*pt(.664,0,.427),.237,.047,linen,11,.229)
        for c,b in zip(seq(-.991,.991,5),seq(-.991,.991,5)[1:]):
            def q(t,z):return pt(.656+.281*cos(t),.232*sin(t),z+.039*cos(t))
            m.face([q(c,.605),q(b,.605),q(b,.766),q(c,.766)],linen,'fabric')
            m.rod(q(c,.76),q(b,.76),.015,linen,5)

def palm_court(m,x,X,y,Y):
    # Planting follows the lower level. The long cross paths stay free.
    cx=(x+X)*.5;cy=(y+Y)*.5
    for i,(u,v) in enumerate([(cx-6.85,cy-5.01),(cx+6.85,cy-5.01),
                               (cx-6.85,cy+5.01),(cx+6.85,cy+5.01)]):
        lawn(m,u,v,9.576,6.821,411+i)
        for s in (-1,1):
            px=u+s*2.648;py=v+.844*(1 if i%2 else -1)
            tree(px,py,'palm',.756+.045*((i+s)%4),.205)
            for t in (-1,1):
                hedge(px+t*.824,py+.294,.463,.229)
        for j in range(3):
            px=u+(j-1.46)*1.33
            py=v+(-1.497 if i%2 else 1.381)+.219*cos(j)
            g=disk(px,py,.643+(.1 if j==1 else .007),6)
            m.prism(g,.206,.042,'bfb9a6',False)
            m.surface(g,.251,'plaza','ded8ca')
        # A small concrete pad under the photographed white table.
        px=u-.41;py=v+.564*(1 if i%2 else -1)
        m.surface(disk(px,py,1.182,9),.236,'plaza','e4e0d0')
        m.fitting(cafe_set,px,py,.236,.753*i,.954)
        m.pole(px,py,.25,.183,.427,'bcbcab',8)
        for j in range(3):
            m.fitting(pavement.planter_tile,u-3.564+j*3.32,v+2.643,.222,.614*i)
        m.meta.setdefault('soffit',[]).append([px,.898,py+1.321,'warm'])
    # Low uplights and the slender dark sign with alternating orange tips.
    sx=217.096;sy=-94.246
    m.pole(sx,sy,.182,.037,2.683,'333d3e',9)
    for j,(s,c) in enumerate(((1,'教学四号楼'),(-1,'教学六号楼'),(1,'创新创业学院'),(-1,'工大创谷'))):
        f=Front(m,m,sx,sy,SOUTH,.189)
        h=2.541-j*.304
        f.block(s*.427,0,h,1.067,.079,.241,'424143')
        for side in (-1,1):
            c0=s*.965
            m.face([f.point(c0,.041*side,h),f.point(c0,.041*side,h+.242),
                    f.point(c0+s*.129,.041*side,h+.121)],'e18d43','fabric')
        f.letters(c,s*.434,.048,h+.081,.738,.099,'fcde94')
        Front(m,m,sx,sy,NORTH,.189).letters(c,-s*.434,.048,h+.081,.738,.099,'fcde94')
    m.meta.setdefault('soffit',[]).append([217.742,3.365,-94.658,'warm'])
    for x1,y1 in ((208.826,-102.348),(222.13,-94.224),(214.311,-92.227)):
        m.pole(x1,y1,.211,.104,.051,'414f44',8)
        m.box(x1,y1,.258,.109,.103,.026,'e9d498',mat='west_amber')
    room=Front(m,m,211.167,-110.943,SOUTH,.159)
    room.block(0,-.296,.072,11.611,.126,3.185,'444745',True)
    room.poster(0,-.222,.157,11.45,2.426,'glazing','6c7670',.94)
    room.block(0,.148,2.492,11.731,.504,.717,'ebebdf',True)
    room.letters('融合中心',1.688,.452,2.721,2.199,.398,'2d353d',True)
    room.block(0,.073,.139,11.431,.118,.074,'334044')
    # Black frames, the recessed curtain behind the mullions, and a narrow
    # blue safety stripe across the full-width glass, with a break at the doors.
    for i in range(10):
        u=(i-4.5)*1.127
        room.pane(u,.056,.189,1.099,2.262,False)
        room.block(u,.098,1.057,1.093,.011,.086,'72afbe')
        for j in range(5):
            room.block(u-.401+j*.201,.108,1.089,.072,.006,.018,'c3dfe2')
        if i in (0,1,7,8,9):
            for j in range(8):
                room.block(u-.496+j*.141,-.134,.198,.046,.047,2.195,
                           '7e837b' if j%3 else '8c9288')
        if i in (4,5):
            x=u+(.437 if i==4 else -.437)
            room.rod((x,.207,.682),(x,.207,1.463),.024,'646d6c',10)
            for z in (.739,1.416):room.rod((x,.065,z),(x,.207,z),.013,'515554',7)
    for x in seq(-5.634,5.634,10):room.block(x,.067,.186,.048,.137,2.378,'252f31')
    room.block(0,.093,1.987,11.423,.063,.038,'2a3030')
    room.block(0,1.087,3.422,12.786,2.743,.158,'e3dfd0',True)
    for x1 in (-4.292,-1.398,1.398,4.292):
        room.glow(x1,1.477,3.374,1.225,.056,.038,False)
        room.fixture(x1,1.249,3.141,False)

def garden_gallery(m,d):
    # Timber benches and the glass overlook with clamped metal uprights;
    # the garden stays open to the sky below and beyond its edge.
    f=Front(m,d,238.716,-97.68,EAST,4.21)
    f.block(0,.041,.037,.051,.083,1.036,'a1a5a3',True)
    f.block(0,-.026,-.07,22.016,.214,.096,'bdb9ab',True)
    for v in (-7.47,-.23,7.132):
        f.block(v,-1.176,3.577,1.467,.181,.104,'ede6db',mat='west_strip')
        f.fixture(v,-1.311,3.176,True)
    for u in (-8.377,-2.906,2.863,8.279):
        for x in (u-2.677,u-1.339,u,u+1.339,u+2.677):
            f.block(x,.068,.026,.038,.067,1.089,'a9aeab',mat='extrusion')
            f.block(x,.061,.041,.153,.156,.027,'9ca3a3',mat='extrusion')
            for h in (.243,.911):
                f.block(x,.113,h,.128,.037,.041,'9fa19d',mat='extrusion')
                for side in (-1,1):
                    f.rod((x+.052*side,.017,h+.02),(x+.052*side,.148,h+.02),.013,'afb4ac',7)
        for j in range(4):f.pane(u+(j-1.5)*1.338,.054,.136,1.313,.893,True)
        f.rod((u-2.746,.056,1.108),(u+2.746,.056,1.108),.029,'b3b4a9',11)
        if abs(u)>4:
            # The real wooden seat runs low along the granite overlook.
            for j in range(8):
                f.block(u,-1.32+.104*j,.126,4.893,.094,.046,
                        tint('a8784c',.931+.064*cos(j*2.851)))
                for x in (-2.084,.0,2.084):
                    f.rod((u+x,-1.32+.104*j,.172),(u+x,-1.32+.104*j,.175),.006,'484340')
            for a in (-2.084,0.,2.084):
                f.block(u+a,-.951,.047,.052,.746,.081,'555952')
            for b in (-.643,-1.246):
                f.block(u,b,.071,4.751,.038,.049,'5b5648')
    # A-level hall in the lower court, opposite the glass edge.
    f=Front(m,d,259.413,-111.076,SOUTH,.169)
    f.block(0,-.079,.082,11.488,.312,3.361,'525e5a',True)
    f.poster(0,.096,.173,11.396,2.579,'glazing','a8c0bd',1.18)
    f.block(0,.194,2.639,11.316,.386,.753,'8a4845')
    f.letters('A',-4.649,.471,2.743,.566,.502,'f5eee0',True)
    for u in seq(-5.623,5.623,9):f.block(u,.21,.137,.081,.137,2.476,'a0a6a3')
    for x in (-4.251,-1.432,1.432,4.251):
        f.glow(x,.367,2.531,2.752,.076,.074,False)
        f.fixture(x,.714,2.311)
    # Low triangular cloth over the informal seating cluster.
    points=[(249.423,-106.228,2.613),(255.914,-105.867,1.921),(253.659,-100.242,2.611)]
    for pt in points:d.pole(pt[0],pt[1],.241,.043,pt[2]-.182,'797d71',8)
    for j in range(3):
        a,b=points[j],points[j-1]
        mid=at(a,b,.5)
        peak=(253.548,-103.897,2.947)
        for first,last in ((a,mid),(mid,b)):
            d.face([first,last,peak],'d7c7a9','fabric')
    for x,y in ((246.321,-105.339),(247.19,-101.372),(255.24,-102.139),(264.466,-100.581),(268.429,-104.023)):
        d.box(x,y,.235,.153,.156,.089,'fcdfa8',mat='west_amber')
        m.meta.setdefault('soffit',[]).append([x,.671,y,'warm'])
    reserve(rect(247.419,-108.096,256.37,-100.14))

def west_stand(m,d):
    # A free-standing blue shelter and small glazed booth at the corner
    # between the residence passage and the crossing. No people or notices copied.
    floor=rect(-592.538,-451.674,-586.846,-446.293)
    m.poly(floor,.168,'ddded6','west_tile',4.26)
    paved(floor)
    f=Front(m,d,-589.631,-449.289,EAST,.168)
    f.block(0,-1.493,.048,2.972,1.919,1.094,'8d9691',True)
    f.block(0,-1.493,2.423,3.107,2.013,.179,'868d83',True)
    f.pane(.03,-.524,1.134,2.897,1.298)
    for u in (-1.421,-.591,.42,1.424):
        f.block(u,-.469,1.112,.068,.081,1.361,'b4bcbc',mat='extrusion')
    f.block(0,-1.263,.398,2.583,.083,.731,'a2b7ab')
    f.block(0,-2.289,1.156,2.843,.103,1.237,'495757')
    f.poster(.04,-2.227,1.178,2.623,1.181,'glazing','8caba6',.244)
    f.block(0,-.462,1.141,2.971,.253,.08,'939e96')
    for s in (-1,1):
        f.block(1.424*s,-1.41,1.109,.079,1.71,.048,'9ba6a1')
        f.d.wall(f.p(1.436*s,-2.395),f.p(1.436*s,-.519),f.h+1.132,1.289,'879694','shop_glass')
    f.block(.628,-.744,1.212,.493,.346,.041,'7a817c')
    f.block(.631,-.705,1.251,.048,.07,.243,'474d4c')
    f.block(.637,-.724,1.496,.467,.079,.32,'414946')
    f.info(-.739,-.428,.321,.638,.641,'456477')
    f.glow(0,-1.279,2.32,1.937,.096,.084,False)
    f.fixture(0.,-.863,2.155)
    points=[(-1.716,-.723),(1.716,-.723),(1.716,2.511),(-1.716,2.511)]
    for a,b in zip(points,points[1:]+points[:1]):
        f.rod((*a,.012),(*a,2.629),.031,'c1c0b1')
        for u in range(3):
            p=at(a,b,u/3);q=at(a,b,(u+1)/3)
            d.face([f.point(*p,2.439),f.point(*q,2.439),f.point(0,.894,3.314)],'255990','fabric')
        m.beam(f.p(*a),f.p(*b),f.h+2.146,.062,.313,'29558a')
    f.letters('GDUT',-.163,2.551,2.221,1.055,.179,'e9e6d8')
    f.block(.752,1.596,.036,.81,.635,.917,'6b7979',True,mat='extrusion')
    f.block(.752,1.596,.951,.884,.686,.059,'a6b5b2',mat='extrusion')
    f.block(-.863,1.936,.086,.497,.324,.776,'85503a',True)
    f.block(-.863,2.103,.201,.426,.043,.486,'d3b985')
    f.info(-2.425,-.179,.851,.691,.969,'386b80')
    reserve(rect(-592.61,-451.41,-586.48,-447.113))
