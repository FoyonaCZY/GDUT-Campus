"""The raised shop terrace at West Dining 4, looking across from the kerb."""
from frontage import *
from west_six import label
import shop_fittings as fittings

def stone_ball(m,d,x,y,z,r=.279):
    m.pole(x,y,z,.249,.069,'888780',18,.205)
    m.pole(x,y,z+.067,.224,.051,'b8b3a3',18,.224)
    for i in range(10):
        a=-1.157+.271*i;b=a+.271
        d.pole(x,y,z+.308+r*sin(a),r*cos(a),r*(sin(b)-sin(a)),'bcb8a8',18,max(.007,r*cos(b)))
    # A simple upright collider preserves the gaps between the three bollards.
    m.pole(x,y,z+.115,.163,.267,'b1a98b',9)

def north_drinks(m,d,z):
    # The glass front faces the same street as the main dining room. The
    # canopy wraps around its east return; the shop does not face down the ramp.
    x=-938.862;y=-394.873
    f=Front(m,d,x,y,NORTH,z+.457)
    for j in range(3):
        v=1.828-j*.331
        f.block(1.631,v,-.457,8.603,.377,(j+1)*.152,'a59c8f',True)
        f.block(1.631,v+.145,-.319+j*.152,8.59,.059,.017,'dfd6ba')
    f.block(1.631,-1.421,-.456,8.603,4.823,.457,'cbbfa8',True)
    # A recessed rear counter rather than a wall across the open doors.
    f.block(0,-3.617,.007,5.417,.161,2.917,'bd956c',True,mat='吧台暖墙')
    f.block(0,-3.114,.061,4.48,.717,.862,'a33931',True)
    f.block(0,-3.11,.923,4.52,.781,.078,'e0dbca',mat='ceramic')
    for j in range(4):
        f.menu(-1.707+j*1.134,-3.519,1.334,1.081,.588,(2,1,5,4)[j],border=False)
    for s in (-1,1):
        f.block(s*2.697,-1.788,.018,.092,3.641,2.872,'a8927b',True)
        m.wall(f.p(.904*s,.075),f.p(.745*s,.923),z+.534,2.104,'a4c1c6','shop_glass')
        f.block(.904*s,.075,.01,.061,.063,2.213,'363536')
        f.block(.745*s,.923,.01,.061,.063,2.213,'363536')
        f.rod((s*.86,.788,.402),(s*.86,.788,1.84),.014,'b8a784',10)
    f.letters('luckin coffee',0,.197,6.22,4.482,.435,'f4f4f0')
    for u in seq(-2.521,2.489,5):
        f.block(u,-3.529,.201,.031,.016,2.174,'b59070')
    f.block(0,-1.568,2.267,5.626,3.484,.199,'c3b8a1',True)
    f.block(0,.306,2.292,5.561,.284,.828,'c51826',True,mat='暖红墙')
    label(f,'蜜雪冰城',.331,2.442,3.538,.533,'f9f8eb',.493)
    # Printed winter emblem on the face, and on the two-sided blade.
    from menu_boards import snow,lettering
    snow(f,-1.943,.497,2.699,.583)
    f.block(2.615,.389,1.576,.129,.449,.444,'f2ebe0')
    f.block(2.615,.39,1.589,.141,.43,.419,'bd1927')
    for x,side in [(2.537,EAST),(2.693,WEST)]:
        blade=Front(m,d,*f.p(x,.392),side,f.h)
        snow(blade,0.,.006,1.85,.258)
        lettering(blade,'蜜雪冰城',0.,.015,1.628,.319,.066,'fff8eb')
    for x1 in (-2.737,-1.825,-.904,.904,1.825,2.737):
        f.block(x1,.025,.049,.058,.108,2.223,'746963',mat='extrusion')
    f.pane(-1.787,.026,.082,1.712,2.16)
    f.pane(1.826,.026,.082,1.73,2.16)
    for x1 in (-1.883,1.808):
        f.fixture(x1,-.383,2.043,True)
        f.block(x1,-.572,.071,1.572,.613,.787,'ad3b34',True)
        f.block(x1,-.539,.857,1.649,.697,.079,'dbcaba',mat='ceramic')
        f.fit(fittings.payment,x1+.278,-.473,.938)
        for i in range(3):f.fit(fittings.tea,x1-.491+i*.132,-.424,.94)
        for j in range(3):
            f.menu(x1+(j-1)*.494,-.926,1.346,.465,.638,((3,1,2) if x1<0 else (4,0,5))[j])
        # The base of the glazed counter carries a wide backlit strip.
        f.menu(x1,-.201,.23,1.439,.534,3 if x1<0 else 1)
        for j in range(4):
            f.block(x1+(j-1.5)*.494,-.938,1.324,.013,.018,.682,'534338')
        f.glow(x1,.071,2.218,1.243,.074,.047,False)
    f.block(0,.066,2.184,5.541,.079,.051,'6a615e')
    f.block(2.373,.252,.079,.671,.451,.055,'515451')
    f.block(2.373,.367,.116,.651,.057,1.18,'312e2b')
    f.menu(2.373,.401,.139,.612,1.139,4)
    f.block(-2.17,.195,.057,.678,.105,1.395,'212528')
    f.menu(-2.17,.265,.082,.633,1.337,1)
    for s in (-1,1):
        f.rod((-2.17+s*.252,-.027,.012),(-2.17+s*.252,.195,1.26),.017,'333939',10)
    # Paired glass return and illuminated entrance menu pole.
    f=Front(m,d,-935.944,-392.517,EAST,z)
    f.block(0,-.217,.137,4.693,.313,3.145,'41484b',True)
    f.poster(.03,-.048,.193,4.546,3.072,'glazing','abaea3',.376)
    for u in seq(-2.281,2.29,4):f.block(u,.018,.167,.049,.083,3.108,'757f7d')
    # The side elevation has dark transoms. The red sign runs across
    # the north face only, as seen while approaching the three stone balls.
    for z1 in (.28,1.963,2.81):
        f.block(.024,.03,z1,4.601,.053,.074,'3c484b',mat='extrusion')
    f.fixture(1.51,.674,3.066,False)
    f.block(-1.732,.244,.083,.46,.546,.081,'5a534d')
    f.block(-1.733,.248,.179,.581,.053,1.147,'2d3332')
    f.menu(-1.733,.283,.19,.536,1.112,0)

# Longitudinal grade from the three bollards up to the glass shop.
EAST_FOOT=-924.243
EAST_HEAD=-935.796
STREET_EDGE=-399.926
FRONT_LIP=-394.412

def level(x,z=1.239):
    t=max(0.,min(1.,(EAST_FOOT-x)/(EAST_FOOT-EAST_HEAD)))
    return .156+(z-.156)*t

def corner_approach(m,d,z):
    import pavement
    from street_surfaces import STONE
    # The cross-street entrance is flush. The separate stair faces the road.
    a,b=EAST_HEAD,EAST_FOOT
    forecourt=rect(b-.022,-401.3,-913.687,-388.856)
    m.poly(forecourt,.147,'dededf','road',3.5)
    for sy in (-399.42,-395.46):
        d.box(b+.337,sy,.148,.512,.047,.009,'d0ad5a')
    edge=STREET_EDGE
    m.tile([(a,edge,z),(b,edge,.156),(b,FRONT_LIP,.156),(a,FRONT_LIP,z)],
           'ebe7e5',STONE,(b-a)/3.31,(FRONT_LIP-edge)/3.31)
    m.face([(a,edge,.125),(b,edge,.125),(b,edge,.156),(a,edge,z)],'bbaea1')
    m.wall((a,edge+.02),(a,FRONT_LIP),.158,z-.158,'ad9f8d')
    # An edge planter at the dining room return separates the two paths.
    for k,(x1,x2) in enumerate(zip(seq(a,b,8),seq(a,b,8)[1:])):
        h1=level(x1,z);h2=level(x2,z)
        for y in [FRONT_LIP-.013,FRONT_LIP+1.124]:
            m.face([(x1,y,.128),(x2,y,.128),(x2,y,h2+.368),(x1,y,h1+.368)],'b4aa94')
            d.tile([(x1,y-.032,h1+.373),(x2,y-.032,h2+.373),
                    (x2,y+.056,h2+.373),(x1,y+.056,h1+.373)],'d9d4c4','rock',.356,.037)
        m.tile([(x1,FRONT_LIP,h1+.328),(x2,FRONT_LIP,h2+.328),
                (x2,FRONT_LIP+1.131,h2+.328),(x1,FRONT_LIP+1.131,h1+.328)],
               '829668','lawn',.38,.38)
        d.fitting(pavement.leaf_fall,(x1+x2)*.5,FRONT_LIP+.545,(h1+h2)*.5+.338,.03*k,.387)
        d.box(x2,FRONT_LIP-.023,.155,.009,.005,h2+.192,'746e64')
    for x in (a,b):
        m.box(x,FRONT_LIP+.555,.094,.035,1.134,level(x,z)+.272,'bfb9a8')
    # The white lane line follows the grade and the short transverse tile band.
    for y in (-398.041,-399.573):
        w=.061 if y>-399 else .017
        d.face([(a,y,z+.006),(b,y,.162),(b,y+w,.162),(a,y+w,z+.006)],'e8e3cf')
        d.box(-938.807,y+w*.5,z+.005,6.001,w,.004,'e8e3cf')
    for x,y in [(-930.66,-397.718),(-929.392,-398.763)]:
        d.tile([(x+dx,y+dy,level(x+dx,z)+.008)
                for dx,dy in ((-.297,-.288),(.297,-.288),(.297,.288),(-.297,.288))],
               '786d61','rock',.149,.149)
        for i in range(10):
            xx=x-.238+i*.052
            d.box(xx,y,level(xx,z)+.011,.023,.452,.006,'443f38')
    # Rounded corner of the brick tree strip and painted yellow kerb.
    for i in range(12):
        a0,b0=(-pi/2+j*pi/24 for j in (i,i+1))
        points=[(-925.968+r*cos(t),-399.789+r*sin(t),.176)
                for r,t in ((1.632,a0),(1.632,b0),(1.701,b0),(1.701,a0))]
        d.face(points,'dcb358')
    for y in (-398.324,-396.947,-395.368):
        stone_ball(m,d,EAST_FOOT+.011,y,.153,.213)
    # Blue parking sign next to the short wall.
    d.pole(-925.853,-393.948,.699,.029,2.06,'8d9084',9)
    d.box(-925.842,-393.974,2.053,.038,.526,.629,'345069')
    f=Front(m,d,-925.819,-393.97,EAST,.153)
    for i in range(4):f.block(0,.02,1.97+i*.039,.376,.004,.012,'c1d1d8')
    f.rod((0,.019,2.311),(0,.033,2.311),.129,'e4e2d1',18)
    f.rod((0,.035,2.311),(0,.046,2.311),.106,'37536c',18)

def cone(m):
    m.box(0,0,.003,.292,.298,.045,'444541')
    profile=[(0,.131,'c35246'),(.106,.115,'dfddd2'),(.23,.091,'b8463b'),
             (.321,.073,'e3ded3'),(.448,.055,'b94e40'),(.529,.041,'b94d44')]
    for (z,r,c),(b,s,_) in zip(profile,profile[1:]):
        m.pole(0,0,z+.046,r,b-z,c,12,s)
    m.pole(0,0,.575,.042,.016,'793e35',12)

def terrace_guard(m,d,z):
    # Straight flight towards the narrow brick sidewalk. No knee-high side
    # walls extend through the walking area at the tea shop.
    for j in range(6):
        sy=STREET_EDGE+.186+j*.348
        h=.157+(z-.157)*(j+1)/6.
        m.box(-944.76,sy,.105,2.443,.353,h-.105,'918b80','aea99e')
        d.box(-944.76,sy-.159,h+.001,2.439,.036,.006,'645f53')
        for dz in (.013,.023,.033):
            d.box(-944.76,sy-.117+dz,h+.002,2.429,.003,.003,'777261')
    edge=STREET_EDGE-.015
    for a,b in [(-978.417,-946.043),(-943.468,-941.035)]:
        for dz in (.301,.642,.994):
            m.rod((a,edge,z+dz),(b,edge,z+dz),.041,'39534a',10)
        for x in seq(a,b,max(1,round((b-a)/2.163))):
            m.pole(x,edge,z,.046,1.02,'40594e',10)
            d.box(x,edge,z+.026,.171,.178,.029,'686d6a')
            for t in (-.057,.057):d.pole(x+t,edge+.048,z+.053,.015,.011,'80847d',7)
    # Retaining-wall coping with stains and expansion joints below the handrail.
    for a,b in [(-978.417,-946.043),(-943.48,EAST_HEAD)]:
        d.wall((a,edge+.006),(b,edge+.006),.157,z-.164,'ddd5c3','west_stucco',(b-a)/7.3,.91)
        d.box((a+b)*.5,edge,z-.061,b-a,.093,.07,'adaba5','a3a199')
        for x in seq(a+.1,b-.12,max(1,round((b-a)/2.97))):
            d.box(x,edge-.006,.166,.014,.015,z-.249,'746d60')
    # Red cloth banner has shallow folds and separate metal ties.
    f=Front(m,d,-951.863,edge,NORTH,z)
    for k in range(32):
        a=-3.712+k*.232;b=a+.232
        f.d.face([f.point(u,.061+.023*sin(u*8.324),h+.012*cos(u*4.721))
                  for u,h in ((b,.267),(a,.267),(a,.995),(b,.995))],
                 tint('a84334',.965+.093*sin(a*8.324)))
    f.letters('文明停车',0,.092,.439,3.043,.376,'e2be68')
    for x in (-3.66,-1.38,1.38,3.66):
        for h in (.29,.972):f.rod((x,.097,h),(x,-.044,h+.065),.009,'cec7ae')
    # Cyan lean-to visible through the western end of the dark green guard.
    for x in (-966.083,-962.807,-959.506):
        m.pole(x,-399.286,z,.047,2.447,'566762',9)
        d.rod((x,-399.487,z+2.398),(x,-397.145,z+2.641),.043,'697776')
    for i in range(6):
        u=-966.155+1.123*i
        d.face([(u,-399.461,z+2.437),(u+1.114,-399.461,z+2.437),
                (u+1.114,-397.111,z+2.679),(u,-397.111,z+2.679)],'438a81')
        d.rod((u,-399.497,z+2.442),(u,-397.093,z+2.68),.018,'6e8582')
    for y,h in [(-399.469,2.41),(-397.115,2.657)]:
        d.box(-962.776,y,z+h,6.857,.054,.074,'49665e')

def north_terrace(m,d,z):
    import pavement
    terrace_guard(m,d,z)
    corner_approach(m,d,z)
    # A row of rough brick tree beds along the outside of the retaining wall.
    m.poly(rect(-981.44,-401.453,-925.084,-399.948),.156,'b6a195','west_brick',2.294)
    for x in [-977.271,-971.664,-965.48,-959.498,-953.59,-947.822,-941.175,-934.751,-929.904]:
        m.box(x,-400.727,.15,.925,.897,.061,'71563c')
        tree(x,-400.721,'broad',.823,.18)
        for u in (-.511,.511):d.box(x+u,-400.719,.16,.128,.968,.068,'9d7d6a')
        d.fitting(pavement.leaf_fall,x+.888,-400.658,.165,x*.064,.591)
    for x in (-943.09,-952.547,-966.113):
        d.fitting(pavement.cover,x,-397.796,z+.003,.035)
    for x in (-977.514,-972.644,-962.932,-956.661,-948.752,-940.266,-936.39):
        d.fitting(cone,x,-401.214,.168,x*.072,.973)
    for y in (-400.911,-399.541,-398.033):
        d.fitting(cone,-919.426,y,.165,y*.027,.96)
    for x in (-972.461,-965.937,-952.336,-940.386,-934.453):
        d.box(x,-401.385,.159,.612,.241,.034,'414444')
        for j in range(13):
            d.box(x-.276+.046*j,-401.385,.193,.016,.231,.007,'81847c')
    d.box(-950.398,-401.462,.171,48.89,.047,.009,'e1bd63')
    # The gap by the curb, the short slope beside the shop and the west end
    # steps are three independent ways onto the raised terrace.
    h=Front(m,d,-957.788,-394.402,NORTH,z)
    h.block(0,.446,3.151,32.34,1.811,.383,'dadbce',True)
    for q in seq(-16.611,16.611,23):h.block(q,.061,.17,.066,.08,2.991,'637477')
    for q in seq(-16.278,16.218,11):
        h.glow(q,.719,3.081,.26,.32,.087,False)
        h.fixture(q,.718,2.747,False)
    for q in (-12.104,-8.27,-4.406,-.532,3.338,7.197,11.053,14.618):
        h.block(q,-.284,.063,3.864,.163,3.088,'757d79',True)
        h.poster(q,-.173,.141,3.821,2.937,'west_canteen','c8c3ba',.337,.177*(int(q)%5))
        h.pane(q,-.029,.079,3.804,3.05,False)
        for z0 in (.294,1.419,2.385):
            h.block(q,.073,z0,3.884,.085,.053,'85908d',mat='extrusion')
        h.block(q,-.094,.071,.053,.163,3.079,'737c76')
    h.lintel(.56,.839,3.241,7.027,.61,'c9c6bf','廣工西四食堂','443f34',.437)
    h.door(-14.982,.123,.027,2.801,2.659,False,'666760')
    h.info(-13.488,.578,.142,.701,1.142,'9d6f44')
    for x in (-942.684,-951.728,-962.493,-970.789):
        d.box(x,-395.212,4.714,.213,1.802,.129,'b2b6aa')
        m.meta.setdefault('soffit',[]).append([x,4.101,-396.023,'cool'])
