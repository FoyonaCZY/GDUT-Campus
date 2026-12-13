"""The raised shop terrace at West Dining 4, looking across from the kerb."""
from frontage import *
from west_six import label
import shop_fittings as fittings

def stone_ball(m,d,x,y,z,r=.279):
    m.pole(x,y,z,.396,.086,'888780',18,.311)
    m.pole(x,y,z+.076,.286,.078,'b8b3a3',18,.224)
    for i in range(10):
        a=-1.157+.271*i;b=a+.271
        d.pole(x,y,z+.391+r*sin(a),r*cos(a),r*(sin(b)-sin(a)),'bcb8a8',18,max(.007,r*cos(b)))
    # A simple upright collider preserves the gaps between the three bollards.
    m.pole(x,y,z+.151,.192,.382,'b1a98b',9)

def north_drinks(m,d,z):
    # The glass front faces the same street as the main dining room. The
    # canopy wraps around its east return; the shop does not face down the ramp.
    x=-938.862;y=-394.873
    f=Front(m,d,x,y,NORTH,z+.457)
    for j in range(3):
        v=1.149-j*.331
        f.block(1.631,v,-.457,8.603,.377,(j+1)*.152,'a59c8f',True)
        f.block(1.631,v+.145,-.319+j*.152,8.59,.059,.017,'dfd6ba')
    f.block(1.631,-.411,-.456,8.603,1.551,.457,'cbbfa8',True)
    f.block(0,-1.123,.007,5.417,.161,2.917,'bd956c',True,mat='吧台暖墙')
    for u in seq(-2.521,2.489,5):
        f.block(u,-1.039,.201,.031,.016,2.174,'b59070')
    f.block(0,-.443,2.267,5.626,1.942,.199,'c3b8a1',True)
    f.block(0,.306,2.292,5.561,.284,.828,'c51826',True,mat='暖红墙')
    label(f,'蜜雪冰城',.331,2.442,3.538,.533,'f9f8eb',.493)
    f.rod((-1.943,.445,2.716),(-1.943,.503,2.716),.268,'fff2db',22)
    for x1 in seq(-2.737,2.737,6):
        f.block(x1,.025,.049,.058,.108,2.223,'746963',mat='extrusion')
    f.pane(-1.787,.026,.082,1.712,2.16)
    f.pane(1.826,.026,.082,1.73,2.16)
    for x1 in (-.879,.878):f.fit(fittings.door_pull,x1,.093,.754)
    for x1 in (-1.883,1.808):
        f.fixture(x1,-.383,2.043,True)
        f.block(x1,-.572,.071,1.572,.613,.787,'ad3b34',True)
        f.block(x1,-.539,.857,1.649,.697,.079,'dbcaba',mat='ceramic')
        f.fit(fittings.payment,x1+.278,-.473,.938)
        for i in range(3):f.fit(fittings.tea,x1-.491+i*.132,-.424,.94)
        f.poster(x1,-1.009,1.356,1.417,.606,'display','faebcf',.483)
        f.glow(x1,.071,2.218,1.243,.074,.047,False)
    f.block(0,.066,1.981,5.541,.079,.051,'6a615e')
    f.block(2.373,.252,.079,.671,.451,.055,'515451')
    f.info(2.373,.381,.116,.612,1.139,'b74436','dfd294')
    # Paired glass return and illuminated entrance menu pole.
    f=Front(m,d,-935.944,-392.517,EAST,z)
    f.block(0,-.217,.137,4.693,.313,3.145,'41484b',True)
    f.poster(.03,-.048,.193,4.546,3.072,'glazing','abaea3',.376)
    for u in seq(-2.281,2.29,4):f.block(u,.018,.167,.049,.083,3.108,'757f7d')
    f.block(.746,.082,1.944,1.492,.147,.702,'c81d27',mat='暖红墙')
    f.letters('蜜雪冰城',.754,.176,2.082,1.238,.347,'fff2e5',True)
    f.fixture(1.51,.674,3.066,False)
    f.block(.199,.133,3.648,4.846,1.304,.236,'cbc7b9',True)
    f.block(-1.732,.244,.083,.46,.546,.081,'5a534d')
    f.info(-1.733,.264,.19,.536,1.112,'a4463c','cda54e')
    for u in (-.825,1.773):
        f.block(u,.485,3.606,.309,.126,.066,'f4e9da',mat='west_strip')

def north_terrace(m,d,z):
    import pavement
    # Steps interrupt the wall and the railing, leaving a continuous passage
    # between the upper flight and the doors. The landing stays outside the road.
    for j in range(7):
        sy=-399.925+j*.353
        h=.153+(z-.153)*(j+1)/7.
        m.box(-944.76,sy,.08,2.49,.374,h-.08,'9d9788','bfb8a7')
        d.box(-944.76,sy-.145,h+.001,2.492,.036,.008,'76746b')
    for x in (-946.037,-943.48):
        m.box(x,-398.774,.106,.153,2.672,1.125,'a19a87')
        for j in range(3):
            t=z+.366+j*.377
            m.rod((x,-399.921,t),(x,-397.693,t),.039,'466352',8)
        for sy in (-399.941,-397.704):m.pole(x,sy,z-.039,.048,1.151,'547966',9)
    edge=-399.916
    for a,b in [(-978.426,-946.017),(-943.492,-941.296)]:
        for dz in (.323,.651,1.021):
            m.rod((a,edge,z+dz),(b,edge,z+dz),.048,'426d5a',9)
        for x in seq(a,b,max(1,round((b-a)/2.698))):
            m.pole(x,edge,z,.051,1.06,'466853',10)
            d.box(x,edge,z+.036,.188,.19,.059,'697767')
    # A row of rough brick tree beds along the outside of the retaining wall.
    m.poly(rect(-981.44,-401.453,-925.084,-400.125),.156,'b6a195','west_brick',2.294)
    for x in [-977.271,-971.664,-965.48,-959.498,-953.59,-947.822,-941.175,-933.617]:
        m.box(x,-400.727,.15,.925,.897,.061,'71563c')
        tree(x,-400.721,'broad',.823,.18)
        for u in (-.511,.511):d.box(x+u,-400.719,.16,.128,.968,.068,'9d7d6a')
        d.fitting(pavement.leaf_fall,x+.888,-400.658,.165,x*.064,.591)
    for x in (-943.09,-952.547,-966.113):
        d.fitting(pavement.cover,x,-397.796,z+.003,.035)
    for x in (-977.514,-972.644,-962.932,-956.661,-948.752,-940.266,-936.39):
        m.pole(x,-401.314,.162,.159,.041,'a84f43',10)
        d.pole(x,-401.314,.186,.127,.547,'af4835',12,.043)
        for j in range(2):
            d.pole(x,-401.314,.279+.202*j,.12-.032*j,.072,'f7ecd9',11,.107-.032*j)
    for y in (-398.324,-396.947,-395.368):stone_ball(m,d,-924.251,y,.148)
    # The gap by the curb, the short slope beside the shop and the west end
    # steps are three independent ways onto the raised terrace.
    h=Front(m,d,-957.788,-394.402,NORTH,z)
    h.block(0,.446,3.151,33.382,1.811,.383,'dadbce',True)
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
    m.box(-955.697,-395.357,4.906,40.223,3.615,.16,'e2decb','bebaa7')
    for x in (-942.684,-951.728,-962.493,-970.789):
        d.box(x,-395.669,4.781,.213,2.821,.129,'b2b6aa')
        m.meta.setdefault('soffit',[]).append([x,4.101,-396.023,'cool'])
