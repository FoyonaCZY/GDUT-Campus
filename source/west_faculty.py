"""The west end of Xiyuan Henglu, looking from the fitness park to Dining 4."""
from frontage import *
from shops import register, bottles
from west_six import label
import shop_fittings as fittings

def staff(sc,m,g):
    prepare()
    d=Mesh(TRIM_LAYER,'教师宿舍 · 面包、文印和维修橱窗')
    outer=dil(g,-.17)
    bays=[(-826.75,-811.96),(-847.49,-833.16)]
    for a,b in bays:outer=outer-rect(a,-387.1,b,-382.87)
    # The exterior shows terracotta ground-floor cladding below a pale tile band.
    m.prism(outer,.031,3.446,'a86046','d1cabc',mat='entry_plaster',scale=2.45)
    for a,b in [(-902.53,-847.51),(-811.927,-757.23)]:
        for u in seq(a+2.04,b-2.07,round((b-a)/6.6)):
            f=Front(m,d,u,-386.19,NORTH,.165)
            f.block(0,.014,.67,3.677,.076,1.851,'373f43',True)
            f.poster(0,.061,.733,3.537,1.73,'glazing','9d9c9d',.213)
            for x in seq(-1.773,1.773,8):
                f.block(x,.139,.721,.029,.04,1.791,'b1afa6')
            f.block(0,.13,2.558,3.9,.644,.068,'b6b1a5')
            f.block(0,.073,.581,3.748,.26,.106,'baaa93')
    rng=random.Random(421)
    for i,(a,b) in enumerate(bays):
        w=b-a
        f=Front(m,d,(a+b)/2,-386.083,NORTH,.179)
        f.slab(0,.205,.085,w,5.885,'bfae9b')
        for u in (-w*.5,w*.5):f.block(u,-1.2,.025,.119,3.28,3.033,'95543f',True)
        f.block(0,-2.896,.051,w,.216,2.918,'bfaf9e',True,mat='吧台暖墙' if i==0 else '浅色内墙')
        f.block(0,-.991,2.964,w,3.89,.142,'ddd7c9',True)
        f.block(0,.378,3.034,w,.551,1.235,'dcdcd2',True)
        f.poster(0,.665,3.038,w,1.208,'entry_plaster','eceeed',2.63)
        f.block(0,.537,2.331,w,.524,.826,'615555' if i==0 else '059cb6',True,mat='base' if not i else '青色灯箱')
        for u in seq(-w/2,w/2,12):f.block(u,.021,.04,.047,.116,2.352,'899492')
        f.block(0,.023,.12,w,.108,.061,'938f88')
        f.block(0,.023,2.04,w,.107,.047,'858988')
        for u in seq(-w*.434,w*.434,5):
            f.glow(u,.361,2.281,.286,.137,.046,i==0)
            f.fixture(u,-.414,2.135,i==0)
        for s in (-1,1):
            f.pane(s*(w*.25+.484),.025,.196,w*.5-1.04,2.115)
            f.fit(fittings.door_pull,s*.069,.082,.772)
        if not i:
            label(f,'Bread',-1.263,2.862,1.091,.179,'ffcf76',.867)
            label(f,'DearMill',-.156,2.407,3.12,.486,'fffdf2',.855)
            for u in [-5.6,-2.98,2.968,5.566]:
                f.block(u,-.668,.109,2.344,1.166,.477,'a17549',True,mat='铺内木纹')
                for j in range(3):
                    z=.57+j*.274
                    f.block(u,-.615,z,2.277,1.058,.037,'b99568')
                    f.glow(u,-.083,z,2.156,.051,.028)
                    for k in range(6):
                        f.fit(fittings.roll if (k+j)%2 else fittings.loaf,u+(k-2.5)*.355,
                              -.303,z+.037,rng.uniform(-.073,.084),1.284)
                for x in (-1.107,1.107):f.block(u+x,-.126,.322,.025,.036,1.092,'c0b9ad',mat='extrusion')
                f.block(u,-.618,1.35,2.267,1.102,.041,'b7a689')
                f.pane(u,-.089,.626,2.22,.719,False)
        else:
            for u in (-3.51,3.53):
                label(f,'中国移动',u-.373,2.794,1.765,.29,offset=.865)
                label(f,'5G+',u+1.179,2.769,.704,.278,offset=.856)
            f.block(0,.829,2.314,w,.051,.421,'e5ebe9',mat='浅色内墙')
            for title,u in [('水果店',-4.61),('101快印',-1.373),('手机电脑维修',1.248),('布克造型',4.739)]:
                label(f,title,u,2.378,min(2.30,len(title)*.326),.269,'7a4436',.879)
            for x in (-5.248,-.932,4.984):register(f,x,-1.114,3.138,'6f817e')
            for j in range(3):
                f.fit(fittings.produce,-5.104+j*.733,-.345,.119,scale=1.043)
            for x in (-2.616,1.717):f.fit(fittings.copier,x,-.795,.089)
            for y in (1.11,1.878):
                f.block(3.534,-2.569,y,4.21,.416,.066,'ccb198')
                for k in range(9):
                    f.block(1.627+k*.445,-2.565,y+.068,.363,.321,.457,'af9275')
                    f.block(1.627+k*.445,-2.392,y+.159,.206,.04,.061,'eae8de')
            for u in [-2.19,2.728]:
                for t in (-.441,.441):
                    f.block(u+t,-1.32,1.244,.614,.091,.369,'46504a')
                    f.block(u+t,-1.256,1.279,.568,.029,.293,'c7d4e2',mat='收银屏')
        for k in (0,1):
            f.block((k-.5)*1.079,.091,.985,.044,.052,.758,'464648')
    # Short perpendicular parking bays stop before the entrance apron.
    park=rect(-890.53,-401.34,-762.,-386.3)
    m.surface(park,.155,'walk','cabdb2')
    for q in seq(-887.7,-767.3,42):m.box(q,-397.96,.159,.049,6.01,.012,'d1ad45')
    for q in (-876.12,-840.28,-811.44,-784.22):
        for u in [-.608,.608]:
            m.box(q+u,-395.37,.164,.787,.219,.189,'876d39')
            d.box(q+u,-395.48,.164,.341,.037,.201,'3f4138')
    reserve(park);paved(park)
    sc.finish(d)
    sc.poi('西区教师宿舍沿街',-829.88,-386.27,1.73,25.9,3.144,.134,'生活西区',
           '面包店 DearMill 中国移动 水果店 101快印 手机电脑维修')
    sc.landmarks[-1]['arrival']=[-829.64,-398.41,.156,179.67,3.]

def fourth(sc):
    prepare()
    m=Mesh('06 生活西区配套','西四 · 临街平台与台阶')
    d=Mesh(TRIM_LAYER,'西四 · 玻璃转角与饮品柜台')
    deck=rect(-978.42,-399.13,-926.31,-383.65)-rect(-933.07,-393.01,-924.73,-388.85)
    # Platform is higher than the pavement. Leave the continuous low walk by the road.
    z=1.239
    m.prism(deck,.016,z-.026,'cabb96','d7cbb8')
    m.surface(deck,z,'walk')
    for s,x in ((-1,-978.42),(1,-926.31)):
        for k in range(7):
            h=.154+(z-.154)*(k+1)/7
            m.box(x+s*(6.5-k)*.312,-396.02,.063,.316,5.82,h-.063,'b2aba1','d1c9ba')
        rail(m,(x,-398.81),(x+2.19*s,-398.81),z,1.04,'4f7569')
    for dz in (.301,.619,.906,1.233):
        m.box(-952.364,-399.04,z+dz,52.048,.113,.083,'4f745e')
    for x in seq(-978.37,-926.39,18):m.box(x,-399.04,z,.081,.097,1.258,'497460')
    # A shallow ramp beside the first stair, shown along the glass shopfront.
    a=-933.127;b=-921.31
    m.face([(a,-393.009,z+.021),(b,-393.009,.154),(b,-388.856,.154),(a,-388.856,z+.021)],'cec6bc')
    m.face([(a,-393.,.159),(b,-393.,.159),(a,-393.,z)],'bcab92','fabric')
    for k in range(6):
        m.pole(-925.121,-390.13+k*1.42,.149,.146,.671,'abaca4',12)
    # Recess the red shop sign at the east corner. Only the wordmark is modelled.
    f=Front(m,d,-933.93,-389.397,EAST,z)
    f.block(0,-.818,.018,8.625,1.683,2.69,'796650',True,mat='吧台暖墙')
    f.block(0,.971,2.922,9.18,3.754,.305,'d5d1bd',True)
    f.block(0,.25,2.112,6.589,.346,1.063,'cb1725',True,mat='暖红墙')
    label(f,'蜜雪冰城',0,2.301,3.25,.629,offset=.485)
    for u in (-3.614,3.614):f.fixture(u,1.154,2.502,True)
    for q in seq(-4.261,4.261,8):f.block(q,.144,.041,.058,.091,2.477,'666a69')
    f.block(0,.144,1.843,8.52,.114,.054,'686e69')
    f.block(.411,.437,.08,3.662,.586,.762,'c64e46',True)
    f.poster(.391,.756,.165,3.492,.59,'display','f5eee1',.723)
    f.glow(0.,1.011,2.91,3.676,.212,.065,False)
    h=Front(m,d,-954.663,-394.26,NORTH,z)
    h.block(0,.446,3.151,43.993,1.811,.383,'dadbce',True)
    for q in seq(-21.7,21.7,26):h.block(q,.061,.17,.066,.08,2.991,'637477')
    for q in seq(-21.43,21.43,10):
        h.glow(q,.661,3.081,.26,.32,.087,False)
        h.fixture(q,.621,2.83,False)
    for q in (-11.29,11.37):
        h.block(q,.126,.053,3.488,.283,2.995,'656b65',True)
        h.poster(q,.281,.072,3.288,2.881,'glazing','b8bfbb',.432)
    h.lintel(.57,.62,3.341,7.148,.594,'bcc6c3','广工西四食堂','3b504f',.401)
    # Short green shelters protect the bicycles, not the main passage.
    for u in (-6.,6.07):
        h.block(u,.852,2.536,3.671,1.677,.073,'478368',True)
        for du in (-1.685,1.685):h.block(u+du,1.569,.05,.053,.054,2.487,'547062')
    reserve(dil(deck,2.7));paved(dil(deck,3.152))
    sc.finish(m);sc.finish(d)
    sc.poi('西四临街平台',-935.104,-391.843,3.14,24.,1.118,.235,'生活西区','西四饭堂 蜜雪冰城 饮品')
    sc.landmarks[-1]['arrival']=[-924.29,-392.43,.178,-107.,7.]

def parking(sc,cars,cycles):
    rng=random.Random(8623)
    for i,x in enumerate(seq(-878.,-779.,33)):
        if -836.<x<-825. or i%7 in (1,6):continue
        sc.place(cars[rng.choice((0,1,2,3,5))],'11 单车与停车','停车',x,-398.22,.164,pi/2+rng.uniform(-.054,.054))
    for x in seq(-913.19,-891.17,26):
        sc.place(cycles[rng.choice([0,0,1,4])],'11 单车与停车','单车',x,-395.921,.195,pi/2+rng.uniform(-.24,.27))
