"""Street surveys of West 1 and West 7. View both façades looking north."""
from frontage import *
from shops import shell,register,shelf,bottles
from west_six import label
import shop_fittings as fittings

# West 1 is an exhibition suite. The red foyer sits between paired display
# rooms. Approximate widths follow the four signs either side of the doors.
HALLS=[(-566.16,-550.26,'友善馆'),(-550.12,-537.62,'诚信馆'),
       (-537.45,-527.51,'社会主义核心价值观教育体验馆'),
       (-527.36,-513.14,'敬业馆'),(-512.93,-498.1,'爱国馆')]
# Calibrated from the continuous pan across the avenue. The inter-shop
# divisions below are estimates. The camera was almost stationary during
# this part of the walk; the bearings are stronger than the sparse depth.
SEVEN=[(-662.13,-643.71,'体育与健康学院'),(-643.56,-638.34,'六悦图文快印'),
       (-638.18,-631.326,'六悦照相馆'),(-631.19,-627.918,'水果店'),
       (-627.819,-623.338,'眼镜'),(-617.484,-610.181,'广东工业大学校园卡管理中心'),
       (-610.04,-601.782,'图文与文具')]

def exhibit(m,trim):
    prepare()
    rng=random.Random(7273)
    for i,(a,b,title) in enumerate(HALLS):
        w=b-a;mid=(a+b)/2
        f=Front(m,trim,mid,-418.71,SOUTH,.199)
        central=i==2
        red=i in (0,2,4)
        warm='暖红墙' if red else '展馆板墙'
        f.slab(0,-.874,.123 if not central else .245,w,3.65,'c7bda4')
        f.block(0,-2.63,.028,w,.213,2.694,'8e342c' if red else 'd2ba94',True,mat=warm)
        for u in [-w*.5,w*.5]:
            f.block(u,-1.176,.037,.148,3.754,2.74,'bda68c',True)
        f.block(0,-.704,2.46,w,3.901,.185,'d9d0c3',True)
        f.block(0,1.047,2.407,w,.203,.57,'5b3435' if central else '595657',True)
        for u in seq(-w/2+.12,w/2-.12,round(w/.183)):
            f.block(u,.787,2.35,.044,1.019,.096,'b4a895')
            if not central:f.block(u,1.219,2.351,.036,.065,.233,'9e8a79')
        for u in seq(-w*.381,w*.381,3):
            f.glow(u,-1.47,2.376,.674,.153,.07)
            f.fixture(u,-1.063,2.186,True)
        if central:
            f.lintel(0,1.162,2.475,w-.223,.522,'632735',title,'fffbf1',.354)
            f.rod((-3.433,1.232,2.74),(-3.433,1.313,2.74),.17,'c5ac73',18)
            f.block(2.469,1.276,2.361,1.973,.113,.124,'a83b36',mat='暖红墙')
            f.block(.24,-2.18,.778,3.436,.238,1.536,'643634')
            f.block(.24,-2.024,.835,3.30,.078,1.405,'303033')
            for u in (-3.41,3.41):
                f.block(u,-2.18,.312,2.182,.581,2.117,'b14233',mat='暖红墙')
                f.info(u,-1.845,.793,.966,1.177,'b04635','e3b59d')
            for u in seq(-3.11,3.16,19):
                f.block(u,-2.028,.367,.023,.063,.187+rng.random()*.268,'e0996d')
            f.block(0,1.119,.007,6.128,1.346,.118,'b8afa7',True)
            f.block(0,.772,.119,6.128,.717,.131,'ccc2ab',True)
            # Slim full-height frames with open centre and red waist stripe.
            for u in (-3.064,-2.409,-1.66,1.66,2.409,3.064):
                f.block(u,.395,.192,.056,.057,2.172,'624942',True)
                if abs(u)<2.:f.block(u,.48,.794,.042,.046,.833,'584d4c')
            for s in (-1,1):
                f.block(2.368*s,.426,1.073,1.378,.041,.061,'b2473e')
                f.block(3.957*s,.393,.153,1.604,.121,2.28,'78453f',True)
            continue
        sign_x=(-.255*w if i==0 else .259*w if i==4 else .01)
        f.block(sign_x,1.218,2.558,2.488,.14,.437,'684046')
        label(f,title,sign_x,2.613,1.237,.344,offset=1.321)
        for side in (-1,1):
            f.block(side*(w/2-.43),.089,.148,.781,.314,2.289,'b4aa9e',True)
        f.block(0,.147,.145,w-.37,.24,.561,'9b9184',True)
        for u in seq(-w*.464,w*.464,round(w/1.918)):
            f.block(u,.163,.681,.069,.127,1.719,'464544',True)
        f.block(0,.164,1.99,w,.103,.065,'403b38')
        for u in [-w*.327,0,w*.327]:
            f.block(u,-1.892,.772,w*.284,.222,1.502,'ddd0ac' if not red else 'a04538',mat=warm)
            if i==3:
                for row in (0,1,2):
                    f.block(u,-1.66,.688+row*.492,w*.284,.36,.046,'ddc788')
                    for k in range(8):
                        x=u+(k-3.5)*w*.032
                        f.block(x,-1.59,.739+row*.492,.224,.19,rng.uniform(.17,.351),
                                rng.choice(['774334','a48464','902e2b','daa44e','836551']))
            elif i==1:
                for k in range(3):
                    f.block(u,-1.717,.832+k*.459,w*.233,.051,.321,'957f6b')
            else:
                f.info(u,-1.646,.887,1.281,.971,'a73934','dfa47e')
        if i in (0,4):
            f.block(sign_x,.367,.145,2.928,.136,2.257,'baaca0',True)
            f.block(sign_x,.461,.215,2.665,.121,2.04,'653f39',mat='暖红墙')
            for u in (-1.277,0.,1.277):
                f.block(sign_x+u,.562,.187,.071,.068,2.129,'454545')
            f.block(sign_x,.58,1.071,2.583,.034,.072,'b94434')
            f.block(sign_x,.916,.079,3.173,.855,.097,'cabbab',True)
        if i==3:
            for u in (-4.657,3.594):
                f.block(u,-1.296,1.204,.839,.116,.613,'383329')
                f.block(u,-1.222,1.238,.763,.054,.534,'b1d8dc',mat='冰柜柜面')
    # Colour-coded upright frames and small caption panels on the pavement.
    for a,tone in [(-551.5,'963a32'),(-541.2,'82a646'),(-518.6,'76458c'),(-502.36,'4071a1')]:
        f=Front(m,trim,a,-415.952,SOUTH,.193)
        for x in (-.95,.95):f.block(x,0,.035,.082,.202,2.018,tone,True)
        f.block(0.,0.,2.047,1.992,.202,.105,tone)
        f.block(0.,.012,.125,1.98,.218,.355,'a0957c',True)
        f.block(-1.269,.081,.048,.055,.064,.68,'6b6359')
        f.block(-1.269,.091,.711,.483,.223,.052,'a68979')

def paper_bays(f,w,title,photo):
    left=-w*.5
    # Curved magenta panels, interrupted by a white column of services.
    f.block(0,.924,2.184,w,.401,.773,'a73a59' if not photo else 'b8467c',True,mat='暖红墙')
    for u in (left+.61,):f.block(u,1.132,2.186,1.222,.036,.768,'f3e9e7',mat='西七灯片')
    f.letters('六悦',left+.563,1.176,2.391,.807,.295,'9b4053',True)
    if photo:
        f.block(w*.333,1.132,2.185,w*.334,.036,.769,'ece3df',mat='西七灯片')
    label(f,'照相馆' if photo else '图文快印',-.363 if photo else .429,
          2.32,2.045 if photo else 2.481,.52,offset=1.175)
    label(f,'西七分店',.669 if photo else w*.38,2.248,.642,.106,offset=1.177)
    for x in seq(left+.394,w*.5-.422,max(1,int(w/1.482))):
        f.glow(x,.721,2.144,.114,.113,.042,False)
        f.block(x,.72,2.18,.181,.198,.028,'8d8f87')
    f.fixture(.031,-.513,2.14)
    f.fixture(left+1.162,.654,2.105,True)
    # Display window and door glass remain behind the projecting sign and
    # advertising column. The shop closes at a folding metal service gate.
    a=left+.113; b=(w*.118 if photo else w*.472)
    for x in seq(a,b,3):
        f.block(x,.082,.101,.058,.074,2.028,'7d847e',mat='extrusion')
    f.block((a+b)/2,.084,2.106,b-a,.131,.083,'bac3b7')
    f.pane((a+b)/2,.092,.152,b-a,1.953)
    for x in (b-.927,b-.798):f.fit(fittings.door_pull,x,.101,.694)
    f.block((a+b)/2,-2.058,.123,b-a,.386,1.467,'a28b6d',True)
    f.block((a+b)/2,-2.065,1.58,b-a,.479,.068,'8a7d69')
    for j in range(6):f.fit(fittings.carton,a+.387+j*(b-a-.703)/5,-2.053,1.656,scale=.824)
    f.fit(fittings.copier,b-.591,-.929,.127,-.123,.916)
    register(f,a+1.136,-.736,1.767,'9e7374')
    for k in range(8):
        f.block(a+1.682,-.71,.954+k*.022,.347,.273,.018,'e8e5df',rotation=.008*k)
    if photo:
        col=left+.411
        f.pane(2.077,-.141,.15,2.48,1.925)
        for x in seq(b+.172,w*.5-.2,9):f.fit(fittings.fold_gate,x,.029,.127)
        f.block(w*.331,.129,.207,1.129,.212,.994,'ada79d',True)
        f.block(col,.279,.125,.747,.56,2.112,'f4e9dc',True,mat='西七灯片')
        for j,t in enumerate(('六悦','照片冲印','证件照','相片过塑','照相','证照')):
            z=1.903-j*.272
            f.block(col,.577,z,.623,.026,.205,['b14f5f','4870a1','4398aa','96509b','a98d62','65753b'][j])
            f.letters(t,col,.596,z+.028,.513,.112,'f9f5e6')
        f.info(b+.21,.757,.19,.832,1.119,'863c37')
        f.block(b+.21,.719,.081,.836,.551,.133,'575152',True)
        for j,t in enumerate(('照相','快印','扫描')):
            f.letters(t,b+.206,.837,.973-j*.277,.573,.215,'902c34')
    else:
        col=left+1.95
        f.block(col,.144,.128,2.594,.134,1.992,'faf3e6',True,mat='西七灯片')
        for j,title0 in enumerate(('打印','复印','图文','广告')):
            f.letters(title0,col,.244,1.653-.414*j,.557,.242,'533f3c')
            for s in (-.884,.884):
                f.block(col+s,.219,1.641-.413*j,.617,.029,.239,
                        ['b2424b','4e9358','4877ad','ac7554'][j],mat='展馆板墙')
                f.block(col+s,.241,1.738-.413*j,.432,.012,.037,'eee6d6')
        for c,items in enumerate((('照','相','回','执'),('打','印','照','片'))):
            for k,t in enumerate(items):
                f.letters(t,.977+.316*c,.151,1.661-.318*k,.234,.251,'963638',True)

def fruit_stall(f,w):
    f.lintel(0,.829,2.236,w,.654,'383938','水果店','bcf4be',.464,offset=.184)
    f.rod((-1.185,1.02,2.545),(-1.185,1.094,2.545),.215,'efe7d9',16)
    f.fixture(-.435,.668,2.089,True)
    f.fixture(.491,-1.031,2.083)
    # Ascending bins with a clear strip between them and the pavement.
    for j in range(5):
        v=-.204-j*.361;z=.151+.298*j
        f.block(0,v,.122,2.87,.387,z+.043,'98673e',True)
        for k in range(4):
            f.fit(fittings.produce,(k-1.5)*.686,v,.122+z+.044,scale=.987)
    for u in (-1.484,1.484):
        f.block(u,-.914,.126,.089,2.159,2.107,'997859')
        f.block(u,.277,.091,.13,.125,2.136,'bcbbae')
    f.block(.983,.958,.104,.993,.729,.821,'b5b5a4',True,mat='ceramic')
    f.block(.983,.959,.938,1.063,.812,.062,'cbcac3')
    f.block(.983,1.346,.408,.94,.046,.302,'935446')
    f.fit(fittings.payment,1.114,1.057,1.015)
    # Purple umbrella, nearby red stool, crates and a short folding A-board.
    x=-2.188;v=2.336
    f.m.pole(*f.p(x,v),f.h+.016,.043,2.119,'475356',9)
    for a,b in zip(seq(0,pi*2,12),seq(0,pi*2,12)[1:]):
        def tip(t):return (x+1.27*cos(t),v+1.27*sin(t),1.863)
        for r in (1,-1):
            f.d.face([f.point(x,v,2.263),f.point(*tip(a)),f.point(*tip(b))][::r],
                     '53536e' if int(a*2)%2 else '67607b')
        f.rod((x,v,2.172),tip(a),.009,'918e88')
    for sx in (-2.788,-2.094):
        for offset in (0,.308):f.fit(fittings.carton,sx,2.577,.037+offset,scale=1.018)
    f.fit(fittings.basket,-2.496,3.18,.01,rotation=.073)
    for x in (-1.932,-1.621):
        for y in (3.072,3.374):
            f.rod((x,y,.036),(x,y,.438),.025,'ad3130')
    f.block(-1.776,3.226,.418,.394,.411,.051,'d44342')
    f.info(-1.868,2.659,.565,.398,.812,'955238')

def optics(f,w):
    left=-w*.5
    f.lintel(0,.862,2.227,w,.747,'515657','眼镜','db4635',.368,offset=.891)
    label(f,'飞达',-1.405,2.431,1.073,.321,'9c3c38',.992)
    label(f,'布克造型 · 精剪',.699,2.255,1.856,.171,offset=1.057)
    for x in (-1.43,.479,1.587):
        f.fixture(x,-.554,2.047)
        f.glow(x,.687,2.174,.134,.125,.051,False)
    for x in (-w*.486,-.791,.31,1.662):
        f.block(x,.031,.077,.046,.129,2.118,'b4b6ad',mat='extrusion')
    f.pane(-.229,.052,.138,w-.522,2.059)
    for x in (-.384,-.252):f.fit(fittings.door_pull,x,.088,.688)
    f.block(1.912,.144,.127,.584,.281,2.06,'edece6',True,mat='西七灯片')
    for k,t in enumerate('布克造型精剪'):
        f.letters(t,1.912,.341,1.872-.281*k,.229,.232,'474a49')
    for i in range(12):f.d.pole(*f.p(1.949,1.002),f.h+2.314+i*.054,.064,.061,('cc3239','eeead8','3286ae')[i%3],10)
    for z in (.673,.996,1.336,1.666):
        f.block(-.998,-1.853,z,2.177,.446,.034,'bfaf91')
        for j in range(6):f.block(-1.858+.353*j,-1.656,z+.056,.183,.077,.057,'3d4446')
    for k in range(3):
        f.block(.604+.431*k,-2.282,.536,.41,.082,1.662,'9eb0ab',mat='glass')
    for x in (.494,1.294):
        f.d.pole(*f.p(x,-.961),f.h+.136,.204,.066,'4e5350',11)
        f.d.pole(*f.p(x,-.961),f.h+.203,.041,.435,'787d79',9)
        f.block(x,-.961,.632,.483,.381,.089,'383937')
        f.block(x,-.776,.721,.507,.098,.43,'414343')
        for y0 in (-.232,.232):f.block(x+y0,-.982,.822,.053,.269,.053,'656c68')
    f.block(-.706,.677,.128,1.438,1.036,.017,'ac5846')
    f.info(.743,.853,.117,.594,.841,'a55245')

def waiting_windows(m,d):
    # White return tiles and the grille under the short striped awning.
    f=Front(m,d,-620.411,-419.22,SOUTH,.166)
    f.block(0,.193,.074,5.76,.431,2.681,'d1cebf',True)
    f.poster(0,.42,.107,5.727,2.61,'entry_plaster','e6e2d8',2.114)
    f.block(-.694,.437,.971,4.179,.106,1.263,'403e38')
    f.poster(-.692,.497,.997,4.115,1.188,'glazing','c9c1b5',.293)
    for i in range(5):
        x=-2.746+i*.832
        f.block(x,.532,.968,.047,.074,1.255,'3a3f42')
        for k in (0,1,2,3):
            u=x+.093+k*.192
            f.block(u,.537,1.033,.019,.026,1.093,'b4a283')
            for z in (1.164+.246*(k%2),1.731+.163*(k%2)):
                f.block(u+.1,.532,z,.197,.033,.019,'b6a78c')
    f.block(-.682,.477,.909,4.262,.181,.091,'353c41')
    f.block(-.888,.661,.087,3.666,.347,.367,'514a44',True)
    f.block(-.684,.644,2.195,4.269,.87,.089,'878a92')
    for j in range(29):
        f.block(-2.748+j*.148,1.059,2.102,.136,.122,.122,'55627e' if j%2==0 else 'a99e8b')
    f.block(1.493,.783,.133,.449,.538,.761,'285443',True)
    f.block(1.482,.783,.888,.515,.573,.071,'204638')
    f.info(1.927,.512,1.513,.427,.604,'a79276')
    f.block(0,.716,2.273,5.76,.85,.742,'888781',True)

def card(f,w,title):
    f.lintel(0,.638,2.201,w,.728,'ded9cd',title,'373a3a',.398)
    f.letters('GUANGDONG UNIVERSITY OF TECHNOLOGY',0,.763,2.242,4.31,.103,'484640')
    f.block(-.713,-.137,.119,4.669,.197,2.102,'30383a',True)
    for i,x in enumerate(seq(-2.878,-.419,9)):
        f.fit(fittings.fold_gate,x,.174,.125)
        f.block(x,.19,.224,.057,.152,1.847,'8b9691',mat='extrusion')
    f.block(1.863,.077,.174,2.243,.171,2.106,'51575b',True)
    f.info(1.816,.326,.686,2.216,1.207,'857556')
    f.block(2.903,.322,.107,.535,.129,1.948,'b9a786')
    for i,t in enumerate(('打印','复印','洗相','横幅','海报')):
        f.letters(t,2.911,.416,1.783-.342*i,.389,.196,'81362d')
    f.block(-3.328,.151,.123,.668,.263,2.123,'b4aba0',True)
    f.info(-3.331,.316,1.074,.469,.718,'984237')
    for s in (-1,1):
        f.block(1.745+s*1.016,.429,.085,.053,.071,1.811,'676965')
        f.block(1.741+s*1.018,.427,.019,.154,.521,.076,'535a56')
    f.fixture(.06,.612,2.067)

def west_seven(sc):
    prepare()
    m=Mesh('13 西区街景','西七 · 文印、橱窗和校园卡管理中心')
    d=Mesh(TRIM_LAYER,'西七沿街 · 陈列和发光字')
    for i,(a,b,title) in enumerate(SEVEN):
        w=b-a;f=Front(m,d,(a+b)/2,-419.22,SOUTH,.166)
        f.block(0.,-1.193,.017,w,2.944,.101,'c8c3b6',True)
        f.block(0,-2.502,.107,w,.138,2.619,'d9d3c1',True,mat='浅色内墙' if i in (1,2,3,4) else 'base')
        for u in (-w*.5,w*.5):f.block(u,-1.045,.093,.106,3.174,2.752,'b2afa2',True)
        f.block(0,-.783,2.663,w,3.728,.155,'d1ccba',True)
        if i in (1,2):paper_bays(f,w,title,i==2)
        elif i==3:fruit_stall(f,w)
        elif i==4:optics(f,w)
        elif i==5:card(f,w,title)
        else:
            f.block(0.,-.125,.078,w,.231,2.241,'50595a',True)
            f.lintel(0,.819,2.202,w,.671,'963535' if i else 'a69d93',title,'ece2cd' if i else '365977',.342)
            for u in seq(-w*.456,w*.456,7):f.block(u,.068,.207,.056,.049,1.992,'96978f')
            if i==6:
                f.door(0,.127,.121,1.976,2.108,False)
                f.block(2.473,.23,1.036,1.923,.057,.86,'973338')
                f.letters('图文  复印',2.477,.299,1.303,1.447,.233,'ebcb75')
            else:
                # A shallow planted bed between the display window and the curb.
                f.block(5.326,2.442,.013,7.434,2.527,.131,'90908a',True)
                f.block(5.328,2.448,.143,7.116,2.289,.172,'698350')
                for j in range(9):
                    hedge(f.x+2.298+j*.757,f.y+2.539,.446,.238)
        for u in seq(-w*.48,w*.48,7):f.block(u,1.131,2.876,.034,.041,.104,'c7c3b6')
    waiting_windows(m,d)
    for a,b,_ in SEVEN:
        m.poly(rect(a,-419.22,b,-412.474),.164,'eee7d8','west_tile',3.447)
    m.poly(rect(-623.31,-419.22,-617.511,-412.474),.164,'eee7d8','west_tile',3.447)
    paved(rect(-663.,-419.33,-601.,-412.43));reserve(rect(-663.,-419.33,-601.,-412.43))
    sc.finish(m);sc.finish(d)
    for title,x,alias in [('西七校园卡服务点',-613.83,'校园卡管理中心 西七栋'),
                          ('西七图文与照相馆',-638.747,'六悦图文快印 六悦照相馆 西七分店 打印'),
                          ('西七水果店',-629.555,'水果店 眼镜 布克造型')]:
        sc.poi(title,x,-419.,1.618,17.,.012,.154,'生活西区',alias)
        sc.landmarks[-1]['arrival']=[x,-409.82,.07,0.,4.]
