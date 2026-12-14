"""Two-level frontage of West Residence 6.

Frames are local to the building. Positive v faces north into the street,
positive u runs west (right when facing the windows). Distances, slab levels
and the split between tenants use independent near and street-side multi-view
reconstructions. Absolute scale is inferred from the stair, not surveyed.
"""
from frontage import *
import shop_fittings as parts6
import arcade_detail
import street_surfaces
from pathlib import Path
import json

CONFIG=json.loads((Path(__file__).parent/'west_street.json').read_bytes())
XW,EDGE,XE,BACK=CONFIG['cut']
CUT=rect(XW,EDGE,XE,BACK)
TOP=CONFIG['terrace']
LOW=CONFIG['lower']
N=CONFIG['steps'];RUN=CONFIG['tread']
RISE=(TOP-LOW)/N
STRIP_WEST=-659.46; STRIP_EAST=-598.136
LINE=CONFIG['shopLine']
WALK=CONFIG['walkLine']
FRONT=-399.466
MIDDLE=(XE+XW)/2
WIDTH=XE-XW
COLD='d8ebed'
GREEN='719982'
STEEL='828b88'

def storefront(m,d,x,w,h):
    return Front(m,d,x,LINE,NORTH,h)

def threshold(m,d):
    street_surfaces.prepare()
    top=rect(STRIP_WEST,FRONT,STRIP_EAST,LINE+.14)
    base=top-CUT
    m.prism(base,.052,TOP-.07,'b9b7ab','b8b3a6',bottom=True)
    m.poly(base,TOP,'e2e2e0','west_tile',4.378)
    # Three broad risers from the brick cycle parking apron.
    for j in range(3):
        y=FRONT-.887+j*.337
        h=.162+(TOP-.162)*(j+1)/3
        # End the highest tread exactly at the slab. A gap admits the
        # ground ray but is too narrow for the capsule to escape.
        back=FRONT if j==2 else y+.198
        front=y-.198
        m.box((STRIP_WEST+STRIP_EAST)/2,(front+back)/2,.09,STRIP_EAST-STRIP_WEST,back-front,h-.09,'aaa394','ccc7bb')
        d.box((STRIP_WEST+STRIP_EAST)/2,y-.173,h+.002,STRIP_EAST-STRIP_WEST,.032,.009,'f1e9d3')
    for s,x in [(-1,STRIP_WEST),(1,STRIP_EAST)]:
        # Keep stairs within the ends of the terrace.
        for j in range(3):
            h=.162+(TOP-.162)*(j+1)/3
            outer=1.0905-.336*j
            inner=0 if j==2 else outer-.401
            m.box(x+s*(outer+inner)/2,-396.44,.094,outer-inner,5.327,h-.094,'aaa59b','d0cabd')
    plaza=rect(-700.68,-401.42,-595.3,-393.28)
    m.poly(rect(STRIP_WEST-1.22,-401.42,STRIP_EAST+.21,-399.96),.159,'a69a8e','west_brick',2.8)
    paved(plaza);reserve(plaza)
    # A broad solid deck along the street and a separate lower aisle.
    m.meta['lowerArcade']=True
    m.prism(CUT,LOW-.249,.232,'787b78','aca69b',bottom=True)
    m.poly(CUT,LOW,'eff2f5',street_surfaces.STONE,3.049)
    for x,s in ((XE,-1),(XW,1)):
        for i in range(N):
            height=TOP-(i+1)*RISE
            cx=x+s*(i+.5)*RUN
            m.box(cx,(EDGE+LINE)*.5,LOW-.102,RUN+.002,LINE-EDGE+.021,
                  height-LOW+.102,'b2afa7','cecabe')
            d.box(cx+s*(RUN*.5-.039),(EDGE+LINE)*.5,height+.002,.033,LINE-EDGE-.138,.006,'797b74')
    m.box(MIDDLE,EDGE+.104,LOW-.083,WIDTH,.214,TOP-LOW+.06,'c6c7bf')
    arcade_detail.aisle(m,d,XW,XE,EDGE,TOP,LOW)
    m.box(MIDDLE,EDGE+.093,TOP-.024,WIDTH+.087,.306,.108,'cacbbe')
    for j in range(4):
        z=TOP+.183+j*.316
        m.rod((XW,EDGE+.087,z),(XE,EDGE+.087,z),.045,GREEN,8)
    # Open ends and a single slotted drain against the light tiled retaining wall.
    floor_width=WIDTH-2*N*RUN
    m.box(MIDDLE,EDGE+.513,LOW,.316+floor_width,.304,.017,'757978')
    for x in seq(XW+N*RUN,XE-N*RUN,round(floor_width/.107)):
        d.box(x,EDGE+.514,LOW+.018,.028,.206,.006,'373c3e')
    # Trolleys on the upper path, not across the lower walking line.
    for cx in [-611.67,-613.44]:
        d.fitting(parts6.trolley,cx,EDGE-.457,TOP,pi)
        m.box(cx,EDGE-.457,TOP+.163,1.205,.49,.063,'8e4a43')
    # Suspended cap and narrow ledge facing the lower tiled passage.
    m.box(MIDDLE,EDGE+.215,TOP-.071,WIDTH-.025,.119,.122,'bebaa9')
    for x in seq(XW+.114,XE-.114,20):
        d.box(x,EDGE+.088,TOP+.082,.007,.301,.005,'6d7067')
    for x in (-617.36,-618.31,-623.308):
        d.fitting(parts6.carton,x,EDGE+.14,TOP+.092,.14,scale=.576)
    d.fitting(parts6.basket,-619.825,EDGE+.468,LOW+.023,pi*.532,1.031,1.415)
    # Black nosing on the one-step platform at the pastry case.
    a,b=XE+.034,CONFIG['split']+.041
    plinth=rect(a,LINE-2.512,b,LINE+.048)
    m.prism(plinth,TOP,.126,'363635','d4cdbb')
    m.poly(plinth,TOP+.131,'ede6d6','west_tile',4.672)
    d.box((a+b)*.5,LINE-2.495,TOP+.124,b-a,.047,.011,'615a4d')
    f=Front(m,d,XE,EDGE,NORTH,TOP)
    # A-board stands just outside the rail. Keep the whole upper walkway open.
    f.block(.511,.291,.016,.706,.443,.084,'63584c',True)
    f.block(.504,.265,.069,.655,.061,1.486,'895238')
    f.poster(.506,.306,.126,.594,1.371,'display','e3c192',.25,.267)
    for u in (.212,.803):
        f.rod((u,.487,.098),(u,.226,1.521),.026,'827562')
    f.fit(parts6.basket,.014,.611,.006,scale=.72)
    for x in (-605.85,-598.5,-637.88,-657.42):
        for y in (-397.6,-398.31):
            m.pole(x,y,TOP,.302,.019,'656160',16)
            for n in range(-3,4):d.box(x+n*.055,y,TOP+.021,.024,.31,.005,'444642')
    # Brick apron continues west of the strip, then banks up into trees.
    m.surface(rect(-700.73,-401.43,STRIP_WEST-1.254,-399.36),.156,'walk')
    m.surface(rect(-700.73,-395.14,STRIP_WEST-1.248,-393.17),.16,'walk')
    turf=rect(-700.,-399.31,STRIP_WEST-1.32,-395.33)
    m.poly(turf,.164,'95ad76','grass',4.86)

def bay(f,w,deep,color):
    f.block(0,-deep*.5,.018,w,deep,.049,'c6bcac',True)
    f.block(0,-deep+.057,.017,w,.133,2.67,color,True,mat='浅色内墙')
    for s in [-1,1]:f.block(s*(w/2-.04),-deep*.49,.008,.084,deep,2.706,color,True)
    f.block(0,-deep*.5,2.461,w,deep,.103,'dcd7c9',True)
    for x in seq(-w/2+1.72,w/2-1.72,max(1,round(w/5.42))):
        f.fixture(x,-1.18,2.132,False)
    for x in seq(-w/2+.52,w/2-.52,max(1,round(w/2.23))):
        f.glow(x,-1.13,2.386,.791,.257,.081,False)
def label(f,text,x,z,w,h,color='faf4df',offset=.192):
    f.letters(text,x,offset,z,w,h,color,True)
def freezer(f,x,v,w,clr):
    for s in (-1,1):
        f.block(x+s*(w*.5-.116),v,.008,.103,.461,.13,'565854')
    f.block(x,v,.113,w,.766,.713,clr,True)
    f.block(x,v,.817,w+.033,.799,.052,'428fb0')
    f.block(x,v,.871,w-.08,.67,.014,'80a4b2')
    for j in range(3):
        for i in range(8):
            u=x+(i-3.5)*w*.107
            c=['dfbf8a','be864d','90bd74','f9dfc4','68aace','cc8d62','cc4551'][(i+j*2)%7]
            f.block(u,v+(j-1)*.194,.885,w*.094,.17,.019,c,rotation=.037*(j-i%3))
            du=w*.041
            center=v+(j-1)*.194
            arcade_detail.ticket(f.d,(i+5*j)%16,
                [f.point(u+a,center+b,.906) for a,b in ((-du,-.081),(du,-.081),(du,.081),(-du,.081))])
            f.block(u-du,v+(j-1)*.194,.904,.006,.156,.006,'e9dec8')
    f.d.face([f.point(x+a*w,v+b,.929) for a,b in ((-.488,-.33),(.488,-.33),(.488,.33),(-.488,.33))],
             '9ec5d1','shop_glass')
    for t in (-1,1):
        f.block(x,v+.349*t,.876,w,.052,.068,'ccdad9',mat='extrusion')
        f.block(x+.065*t,v+.248*t,.93,.051,.146,.031,'aeb8ba')
    for j in range(8):f.block(x+w*.395,v+.391,.155+j*.025,w*.137,.015,.012,'465052')
    for i in (-1,1):
        f.block(x+i*w*.39,v+.293,.048,.119,.075,.071,'3d4747')
        f.rod((x+i*w*.39,v+.259,.055),(x+i*w*.39,v+.31,.055),.051,'333e3d',10)
        f.block(x+i*w*.46,v+.387,.139,.019,.016,.683,'d0d9d7',mat='extrusion')
        f.block(x+i*w*.456,v+.397,.55,.027,.006,.047,'68797b')
    f.block(x,v+.386,.765,w-.045,.011,.017,'edf3ef')
    for k in (-.5,0.,.5):f.block(x+w*k,v,.876,.043,.707,.064,'d3e3df')
    if clr!='e2e7e3':
        for k in range(4):
            u=x+(k-1.5)*w*.164
            f.block(u,v+.392,.289,.131,.027,.272,'eee0c1')
            arcade_detail.ticket(f.d,k+2,[f.point(u+dx,v+.407,z)
                for dx,z in ((.063,.289),(-.063,.289),(-.063,.561),(.063,.561))])
    else:
        label(f,'冰杯',x-.157,.507,.275,.123,'a63831',v+.402)
        label(f,'冰袋',x-.157,.362,.275,.119,'a63831',v+.402)
def upper_shops(m,d):
    from shops import register
    rng=random.Random(17821)
    split=CONFIG['split']
    f=storefront(m,d,(STRIP_EAST+split)/2,STRIP_EAST-split,TOP)
    w=STRIP_EAST-split
    bay(f,w,2.548,'b7b0a0')
    # Grey projecting tea-shop canopy with a round-ended corner column.
    for s in (-1,1):
        u=s*(w*.5-.231)
        f.m.pole(*f.p(u,1.932),TOP,.379,2.417,'d5d1c7',28)
        f.d.pole(*f.p(u,1.932),TOP+.002,.392,.071,'a79f94',26)
        f.d.pole(*f.p(u,1.932),TOP+2.322,.412,.061,'b7b6aa',24)
        f.block(s*1.711,-.016,.064,.409,1.853,2.329,'ded9d0',True,mat='ceramic')
        f.block(s*1.489,.939,.082,.047,.153,2.284,'ddd5c6',mat='extrusion')
    f.block(0,.906,2.369,w+.34,2.998,.669,'898783',True)
    f.block(0,.907,2.324,w+.3,2.992,.046,'e2decc',mat='ceramic')
    for z in (2.37,2.994):f.block(0,2.419,z,w+.359,.079,.036,'767872',mat='extrusion')
    for x in (-1.199,-.431,.431,1.199):
        for v in (.474,1.564):f.glow(x,v,2.31,.095,.096,.033,True)
    for z in (2.089,2.165,2.239):
        f.block(0,.827,z,3.002,.138,.064,'a5a5a0',mat='extrusion')
    f.info(-1.708,2.311,1.137,.369,.514,'bcb6a6')
    f.info(1.687,2.318,.059,.539,.826,'b25c40')
    f.block(0,1.199,.03,3.737,2.416,.036,'e3d7c8',mat='ceramic')
    label(f,'茶百道',.228,2.688,1.343,.282,'ffffff',2.473)
    label(f,'Chabaidao',.246,2.492,1.274,.157,'ffffff',2.473)
    f.rod((-.817,2.41,2.716),(-.817,2.495,2.716),.243,'3a91c7',28)
    f.rod((-.817,2.499,2.719),(-.817,2.514,2.719),.169,'eef1df',28)
    f.block(0,.276,.104,2.993,.743,.799,'cdc1ac',True)
    for u in seq(-1.471,1.471,36):f.block(u,.653,.254,.047,.041,.636,'b2a992')
    for x in (-1.231,-.391,.504,1.26):
        f.block(x,-1.781,.115,.722,.594,.944,'9a8876',mat='铺内木纹')
        f.block(x,-1.781,1.051,.778,.621,.073,'ded1c1')
    f.block(0,-2.274,1.035,3.069,.113,1.337,'e1d6bb',mat='展馆板墙')
    f.fixture(0,-1.738,2.139,True)
    for z in (1.861,2.187):
        f.block(0.,-2.114,z,2.927,.32,.046,'abac9d',mat='extrusion')
        f.glow(0.,-1.969,z-.033,2.883,.031,.034,True)
    for u in (-.312,1.061):f.fit(parts6.carton,u,-2.072,1.916,scale=.575)
    f.fit(parts6.brewer,-.717,-1.749,1.124)
    f.fit(parts6.dispenser,.428,-1.792,1.124)
    for i in range(3):f.fit(parts6.paper_stack,.838+i*.136,-1.552,1.125,height=1.+i*.193)
    f.fit(parts6.payment,-.867,.323,.981)
    f.fit(parts6.payment,1.019,.398,.98,-.206)
    for i in range(3):f.fit(parts6.tea,-.297+i*.132,.526,.979,.217*i)
    f.fit(parts6.paper_stack,.628,.291,.98)
    for x in (-.824,.747):
        f.block(x,.511,2.098,.058,.057,.205,'717b76')
        f.block(x,.531,1.956,.451,.029,.177,'596368')
    f.block(0,.704,.107,2.974,.065,.221,'54739a')
    f.block(0,.319,.911,3.051,.831,.067,'dfd4bf',mat='ceramic')
    f.glow(0,.724,.851,2.907,.046,.044)
    for x in (-1.277,1.277):
        f.block(x,.273,.982,.144,.196,.123,'bb956d')
        f.block(x,.273,1.106,.139,.191,.009,'e8e1d3')
    f.fixture(0,1.288,2.203,True)
    # The fruit counter and the illuminated bakery case share the next fascia.
    w=split-XE
    f=storefront(m,d,(split+XE)/2,w,TOP+.132)
    bay(f,w,2.75,'dfdbca')
    f.block(0,-2.564,.127,w-.228,.048,2.273,'f9f7ef',mat='吧台暖墙')
    for x in (-2.132,.143,2.413):f.fixture(x,-1.919,2.201,True)
    for j in range(10):f.block(0,-2.485,.34+.211*j,w-.283,.036,.012,'c4bdaa')
    for x in seq(-3.295,3.29,23):f.block(x,-2.487,.341,.011,.036,1.912,'c7c2af')
    for x in seq(-w*.44,w*.44,8):
        f.block(x,-2.488,.272,.019,.028,1.938,'c2bbaa')
    # The fascia projects about two metres beyond the pastry glass.
    f.block(0,.986,2.237,w,2.858,.674,'5b6637',True)
    f.block(0,1.018,2.217,w,2.871,.044,'e4dbce',mat='ceramic')
    for u in seq(-w*.5+.049,w*.5-.049,7):f.block(u,1.12,2.212,.013,2.491,.013,'c1baa9')
    for u in seq(-w/2+.032,w/2-.034,100):f.block(u,2.419,2.243,.026,.049,.665,'7f8148')
    f.glow(0,2.449,2.281,w-.21,.038,.031)
    f.glow(0,2.449,2.857,w-.21,.038,.031)
    label(f,'CoCo鲜果',-.687,2.337,2.454,.441,'e23734',2.504)
    for x in seq(-w*.449,w*.449,7):
        for y in (.268,1.156,2.019):f.glow(x,y,2.193,.109,.102,.031)
    for x in (-1.844,1.863):f.fixture(x,1.468,2.069,True)
    for x,v in ((-2.251,1.923),(-.866,.008)):
        register(f,x,v,1.645,'a73830')
        f.glow(x,v+.374,.799,1.59,.032,.042,True)
        for i in range(2):
            f.fit(parts6.paper_stack,x+.19+.128*i,v-.193,.948,height=1.17-.185*i)
        f.fit(parts6.basket,x+.503,v+.087,.948,scale=.83)
    f.fit(parts6.dispenser,-1.411,-1.739,.091,scale=1.352)
    f.block(.352,-1.652,.076,3.298,.767,.848,'aba193',True)
    f.block(.352,-1.651,.924,3.341,.803,.046,'c1bbae',mat='extrusion')
    f.fit(parts6.brewer,.175,-1.644,.971)
    f.fit(parts6.carton,-.573,-1.592,.971,-.032,.874)
    f.fit(parts6.carton,-.582,-1.592,1.229,.076,.789)
    f.fit(parts6.basket,1.278,-1.588,.972)
    f.letters('水果捞  冰冻西瓜',-2.241,2.332,.425,1.436,.175,'eed68f')
    for i in range(3):
        f.block(3.384,.119,.122+i*.658,.457,.143,.652,'c3af83')
        f.poster(3.384,.208,.143+i*.658,.442,.626,'display','ffe9d0',.231,i*.25)
    f.block(-2.859,2.764,-.116,1.061,.13,1.281,'903733',True)
    label(f,'本店有',-2.859,.899,.844,.196,'ecca62',2.861)
    label(f,'水果捞',-2.859,.559,.844,.217,'ecca62',2.861)
    label(f,'现切水果',-2.859,.137,.962,.211,'ecca62',2.861)
    f.block(1.81,-.015,.098,2.798,.949,.34,'c59c55',True)
    for k in range(3):
        z=.464+k*.275
        f.block(1.81,.089,z,2.776,.77,.053,'ceae8e')
        f.glow(1.81,.479,z+.048,2.681,.032,.024)
        for j in range(9):
            u=.63+j*.295
            variant=parts6.loaf if (k+j//3)%2 else parts6.roll
            f.fit(variant,u,.289,z+.055,rng.uniform(-.067,.067),rng.uniform(.97,1.117))
            if (j+k)%4:f.fit(variant,u,-.009,z+.055,scale=.936)
            f.block(u,.511,z-.031,.129,.022,.066,'efd88c')
            f.block(u,.523,z-.003,.062,.006,.016,'8b4d37')
    for t in (.438,1.821,3.189):f.block(t,.47,.435,.046,.041,.903,'8d826a')
    f.pane(1.81,.497,.461,2.757,.843,False)
    for u in (.403,3.213):
        f.d.wall(f.p(u,-.472),f.p(u,.478),f.h+.461,.846,'bdc4bf','shop_glass')
        for z in (.431,1.302):f.block(u,.005,z,.038,.946,.034,'b5a486',mat='extrusion')
    f.block(1.815,-.006,1.311,2.861,1.008,.072,'cdb08d')
    f.block(1.81,.478,.117,2.771,.064,.296,'efddb1')
    label(f,'当天现烤  当然新鲜',1.81,.158,2.043,.174,'3b3029',.544)
    f.fit(parts6.carton,2.12,-2.13,.072)
    f.fit(parts6.carton,2.25,-2.13,.372,-.062)
    f.block(1.812,.503,.447,2.798,.041,.039,'b7a57a',mat='extrusion')

def groceries(m,d):
    """Long green fascias over the lower stores, and the raised coolers at the far end."""
    from shops import shelf,bottles
    rng=random.Random(112516)
    shop=CONFIG['school'];school=CONFIG['printer']
    f=storefront(m,d,(shop+XE)/2,XE-shop,LOW)
    w=XE-shop
    bay(f,w,2.805,'8b7b63')
    for t in seq(-w/2+1.13,w/2-1.13,8):
        shelf(f,t,-2.321,.139,2.214,rng,1.926)
    f.block(0,.011,2.481,w,.219,.986,'117a4c',True,mat='零食绿底')
    # Shallow, scalloped underside, the painted shutter track and register slots.
    f.block(0,.112,2.45,w,.061,.035,'416254',mat='extrusion')
    for u in seq(-w/2+.43,w/2-.28,12):
        f.block(u,.133,2.492,.004,.003,.936,'237959')
        f.block(u-.106,.15,3.431,.19,.046,.022,'8a9590')
    f.block(0,.06,3.457,w,.291,.169,'898985',mat='extrusion')
    # Origin retained at the first cooler. The long view continues six metres
    # further west than initially inferred from the close pass.
    f=storefront(m,d,-616.575,w,LOW)
    for u in (-3.695,3.074):
        label(f,'可可零食',u,2.971,1.734,.343,'fff6d0')
        label(f,'LOVETOCOCO',u,2.789,1.735,.14,'fcc1c5')
        f.rod((u-1.182,.133,3.055),(u-1.182,.209,3.055),.218,'f4cb37',15)
        f.block(u,.182,2.375,1.996,.082,.061,'a5bfbb')
    for u in [-5.73,-3.47,-.58,2.232,5.164]:
        f.block(u,-.137,.002,.271,.281,2.447,'e7b030',True)
    # Facing the shop after descending: carton pile, ice cream chest,
    # recessed glass entry, water, then flush doors of the chilled cases.
    f.block(-6.576,-.37,.029,2.113,.24,2.361,'d89822',True,mat='黄檐招牌')
    f.block(-4.064,-.183,2.131,3.158,.258,.271,'e4b134',True)
    for u in (-5.547,-2.431):
        f.block(u,-.157,.051,.171,.283,2.298,'e0a635',True)
    for j in range(4):
        f.block(-4.008,-.019,2.024+j*.053,2.952,.085,.04,'999384',mat='extrusion')
    f.pane(-4.819,-.139,.098,1.338,1.921)
    f.block(-4.836,-.081,.986,1.311,.018,.189,'1c7255')
    label(f,'欢迎光临',-4.841,1.014,.892,.132,'f3eadc',-.062)
    f.block(-4.148,-.13,.091,.037,.055,1.975,'a4a9a3')
    f.fit(parts6.door_pull,-4.215,-.079,.684)
    f.block(-3.406,.128,.035,1.433,.681,.031,'aa4539')
    f.block(-2.027,-.219,.057,.842,.211,2.296,'da9e21',True)
    f.fixture(-3.785,-.607,2.148,False)
    freezer(f,-4.879,.627,1.525,'377ca3')
    for u in (-6.027,-5.616):
        for k in range(3):
            f.block(u,.562,.027+k*.334,.411,.511,.048,'c4c3b5',True)
            f.fit(parts6.packed_water,u,.692,.077+k*.334,scale=.967,height=1.189)
            f.fit(parts6.packed_water,u,.484,.077+k*.334,scale=.94,height=1.172)
    # First treads conceal the lower portion of the highest stack.
    for j in range(4):
        f.fit(parts6.carton,-6.562,.448,.037+j*.307,rotation=.033*j)
    arcade_detail.entry_stock(f)
    for x in (-2.105,-1.714):
        for k in range(3):
            f.fit(parts6.packed_water,x,.387,.049+k*.238)
            f.fit(parts6.packed_water,x,.207,.049+k*.238)
        f.fit(arcade_detail.water_red,x,.275,.764,scale=.934)
        f.block(x,.282,.017,.382,.039,.716,'425970',True)
    for j in range(5):
        arcade_detail.cooler(f,-.931+j*1.115,j)
    # Shallow timber cubbies visible before the driving school.
    shelf(f,5.63,-.092,.139,3.564,rng,1.949)
    for z in (.17,.566,.96,1.358,1.753):
        bottles(f,5.628,.276,z,3.322,12,rng)
    for x in (4.066,4.677,6.43):
        for i in range(2):
            f.block(x,.499,.054+i*.346,.521,.422,.337,'af855d',True)
            f.block(x,.72,.153+i*.346,.281,.021,.076,'ece1c4')
    # Second aisle, dry goods and freestanding tower of open cubbies.
    f.block(10.917,-.393,.117,5.819,.122,2.319,'c7ad76',True)
    for i in range(4):
        x=8.382+i*1.497
        shelf(f,x,-.132,.098,1.427,rng,2.125)
        for j in range(6):
            z=.133+j*.407
            f.block(x,.117,z,1.492,.37,.052,'ac8965')
            if j<5:
                for k in (-.417,.411):
                    if (i+j)%2:f.fit(parts6.canned,x+k,.224,z+.055)
                    else:f.fit(parts6.carton,x+k,.174,z+.054,scale=.766)
        f.block(x+.718,.108,.133,.042,.349,2.198,'957555')
        if i in (0,2):f.fixture(x,.645,2.191,True)
    for u in (6.982,7.538):
        f.block(u,.092,.053,.049,.174,2.341,'647f71')
        f.fit(parts6.door_pull,u,.211,.683)
    f.pane(7.25,.124,.073,1.036,2.337)
    f.letters('可可零食',10.633,.184,2.819,2.131,.378,'f6f5df',True)
    # School and printer share a wall. The latter meets the first steps up.
    for title,left,right in [('粤安驾校',shop,school),('西六打印店',school,XW)]:
        driving=title=='粤安驾校'
        w=left-right
        z=LOW if driving else LOW+RISE*2
        f=storefront(m,d,(left+right)/2,w,z)
        bay(f,w,2.852,'dfded2' if driving else 'c1d0bc')
        f.block(0,.051,2.218,w,.343,.631,'e9ba43' if driving else '27565a',True)
        for x in seq(-w*.43,w*.43,4):
            f.glow(x,.239,2.162,.129,.116,.057,False)
        f.block(0,-1.344,.035,w-.091,2.79,.058,'bd9468',True)
        label(f,title,0,2.292,min(w-.193,.466*len(title)),.423,'dd2a1c' if driving else 'f7f9ef',.281)
        f.fixture(0,-.51,2.043,True)
        for u in (-w*.451,w*.451):f.block(u,.019,.034,.094,.117,2.194,'80847c')
        if driving:
            f.block(-w*.411,.628,2.197,.078,1.198,.647,'f4d140')
            side=Front(m,d,*f.p(-w*.411,.789),EAST,z)
            label(side,'学车',0,2.302,.871,.403,'e82625',.073)
            f.pane(0,.021,.135,w-.137,2.031)
            for u in (-.792,-.666):
                f.fit(parts6.door_pull,u,.051,.618)
            f.fit(parts6.payment,.278,-1.296,.927)
            f.fit(parts6.copier,.699,-2.225,.102,pi*.093,.85)
            f.block(0,-1.41,.152,2.368,.525,.711,'ab8f72',True)
            f.block(0,-1.42,.861,2.394,.556,.061,'ddcfae')
            f.block(.01,.061,.946,w-.145,.017,.189,'efcc49')
            label(f,'粤安驾校',0,.968,1.262,.123,'b53c37',.089)
            f.info(-.646,-2.568,.72,.836,1.197,'eabe45')
        else:
            # The printer floor is two treads above the trench. A recessed
            # threshold closes the bottom of the glass right against the stair.
            f.block(-.169,.058,.049,w-.431,.413,.081,'755549',True)
            f.pane(-.067,.041,.142,w-.247,2.045)
            for x in (-.087,.046):
                f.fit(parts6.door_pull,x,.066,.641)
            for x in (-w*.5+.16,-.024,w*.5-.16):
                f.block(x,.077,.123,.038,.05,2.069,'8e9d95',mat='extrusion')
            for k in range(4):
                x=1.019+.117*k
                f.d.pole(*f.p(x,-.37),z+.138,.051,1.028+.074*(k%3),'eee4cd',9)
            f.fit(parts6.copier,-1.212,-.828,.102,pi*.064,.881)
            f.fit(parts6.copier,1.201,-.947,.108,-pi*.107,.795)
            f.block(0,-2.156,.119,w-.394,.645,.782,'85654b',True,mat='铺内木纹')
            f.block(0,-2.155,1.691,w-.315,.424,.073,'997854')
            for k in range(9):
                u=-1.438+k*.36
                f.block(u,-2.137,1.764,.347,.356,.279+rng.random()*.222,rng.choice(['a38366','b49571','caa882']),mat='铺内木纹')
                f.block(u,-1.951,1.819,.277,.03,.083,'d4ceba')
            for u in (-1.19,1.19):
                f.block(u,-1.102,2.271,.725,.692,.046,'ededdf',mat='冰柜柜面')
            for u in (-1.191,.003,1.114):
                f.block(u,-2.12,.928,.676,.113,.459,'333c43')
                f.block(u,-2.05,.955,.592,.054,.368,'c9e4ea',mat='收银屏')
                f.m.pole(*f.p(u,-1.366),z+.129,.046,.469,'3b4041',7)
                f.d.pole(*f.p(u,-1.366),z+.536,.224,.061,'535953',11)
            for u in (-.91,.799):
                f.block(u,.061,.101,.072,.103,2.104,'3e7263')
            for j,t in enumerate(('打印','照相')):
                label(f,t,-.489,1.443-j*.434,.761,.336,'bb2f31',.141)
            f.info(.717,.117,1.127,.405,.897,'a03636')
            f.block(1.415,.154,.759,.631,.317,.581,'97353a',True)
            for i in range(2):f.fit(parts6.carton,1.429,.244,.178+i*.293)
            f.fit(parts6.carton,1.417,.201,1.54,rotation=-.038,scale=.71)
            f.block(.388,.152,.909,.692,.037,.193,'d8a340')
            for i in range(8):f.block(1.415,.18,1.327+i*.025,.589,.273,.023,'ece6d5')

def market(m,d):
    from shops import shelf,bottles,register
    rng=random.Random(5247)
    # Raised supermarket at the west end. The red square is towards the
    # driving-school end of the longer continuous mustard-coloured fascia.
    w=XW-STRIP_WEST
    f=storefront(m,d,(XW+STRIP_WEST)*.5,w,TOP)
    bay(f,w,2.667,'e1ddc5')
    f.block(0,-.553,2.146,w,1.629,.149,'dfdfd2',True)
    for u in seq(-w*.5+1.021,w*.5-.97,10):
        shelf(f,u,-2.33,.091,1.976,rng,1.979)
    # Sliding doors, two chest freezers and tall lit fridge banks.
    f.door(-w*.5+2.423,.19,.056,2.586,2.113,True)
    freezer(f,-w*.5+4.576,.612,1.513,'9bcadb')
    freezer(f,-w*.5+5.96,.537,1.176,'e2e7e3')
    f.block(-w*.5+4.51,.055,1.188,.692,.181,.94,'6899b4')
    for i,t in enumerate('干洗'):
        label(f,t,-w*.5+4.51,1.698-i*.338,.351,.319,'c23a33',.209)
    f.info(-w*.5+4.51,.169,1.041,.532,.274,'b85b43')
    for x in (-w*.5+.22,-w*.5+.688):
        for j in range(5):f.fit(parts6.packed_water,x,.572,.07+j*.245,scale=1.032)
    register(f,-w*.5+.755,-.371,1.091,'ad433a')
    for j in range(13):
        u=-w*.5+6.984+j*1.244
        f.block(u,-.306,.064,1.282,.688,2.113,'b0c4c6',True,mat='冰柜柜面')
        shelf(f,u,-.024,.204,1.181,rng,1.814)
        for du in (-.601,.601):
            f.block(u+du,.233,.185,.047,.079,1.832,'769595')
            f.glow(u+du*.925,.272,.263,.032,.027,1.703,False)
        f.pane(u,.238,.209,1.117,1.786,False)
        for k in range(4):
            f.fit(parts6.canned,u+(-.241 if (k+j)%2==0 else .241),.18,.243+k*.352,
                  scale=.979,height=1.351)
        f.block(u+.459,.321,.725,.031,.079,.532,'b6c2c9')
        f.glow(u,.282,2.013,1.198,.062,.103,False)
        if j%4==1:f.fixture(u,.793,2.114,False)
    full=Front(m,d,(STRIP_WEST+XE)/2,LINE,NORTH,TOP)
    length=XE-STRIP_WEST
    full.block(0,1.27,2.198,length,3.78,.164,'cfcdc2',True)
    full.block(0,3.06,2.355,length,.314,.734,'cc982f',True,mat='黄檐招牌')
    full.block(0,3.218,3.038,length,.051,.048,'78674d',mat='extrusion')
    for u in seq(-length*.5+.16,length*.5-.16,30):
        full.block(u,3.22,2.436,.011,.013,.596,'a97b30')
    full.block(0,3.231,2.333,length,.153,.063,'9b3d36')
    full.lintel(full.x-CONFIG['upperSign'],3.252,2.334,2.55,.788,'973952','阿里之门','faf5ec',.432,depth=.112)
    for v in (-13.817,16.48):
        full.block(v,3.25,2.359,1.15,.096,.732,'317755')
        full.rod((v,3.29,2.74),(v,3.35,2.74),.274,'ae5545',16)
    for i,t in enumerate(seq(-length/2+.363,length/2-.37,47)):
        if t<2.15:
            full.block(t,1.631,2.131,.793,3.144,.082,'424747')
            for j in (-.32,-.16,.0,.16,.32):full.block(t+j,1.636,2.094,.086,3.147,.077,'555a58')
        if t<2.15:
            full.block(t,1.572,2.044,.157,2.452,.068,'a9aead',mat='extrusion')
            full.glow(t,1.572,2.03,.076,2.273,.029,False)
        else:
            for v in (.554,2.36):
                full.block(t,v,2.164,.197,.215,.041,'8d9293')
                full.glow(t,v,2.143,.13,.137,.022,False)
        if i%4==0:full.fixture(t,1.449,1.927,False)
def make(m,d):
    threshold(m,d)
    upper_shops(m,d)
    groceries(m,d)
    market(m,d)


def places(sc):
    spots=[
       ('茶百道',-599.955,1.91,'西六奶茶 Chabaidao 茶饮',[-599.889,-399.267,TOP,178.61,4.6]),
       ('CoCo鲜果',-604.83,1.941,'鲜果 水果捞 西六水果店 面包',[-604.724,-399.02,TOP,178.6,4.]),
       ('可可零食',-612.879,.694,'可可食品 零食店 LOVETOCOCO 西六',[-614.52,WALK,LOW,129.,8.1]),
       ('西六下沉走道',-615.285,1.086,'下沉街 西六商铺 西六楼梯 西六商街',[-607.253,WALK,TOP+.131,-90.,-6.]),
       ('西六打印店',-634.762,.714,'西六文印 西六栋 打印店 照相 粤安驾校',[-632.933,WALK,LOW,227.,7.]),
       ('阿里之门',CONFIG['upperSign'],2.961,'西六超市 西区便利店 西六商店',[-630.557,-399.311,TOP,174.,12.8])]
    for name,x,h,alias,start in spots:
        sc.poi(name,x,LINE-.173,h,21.,3.13,.187,'生活西区',alias)
        sc.landmarks[-1]['arrival']=start
