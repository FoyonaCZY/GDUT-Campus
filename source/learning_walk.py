"""Ground-level details from a night circuit of the shared teaching courts.
Keep the walks, the lower light well, and the palm garden independent of
the wall-mounted exhibits and their lighting.
"""
from frontage import *
from entrances import slim_stair

def open_display(f):
    # The illuminated red exhibition is below the terrace, not a room
    # occupying the void between the two teaching blocks.
    f.block(0,-1.274,.134,13.393,.241,2.66,'736655',True)
    f.block(0,-.24,.037,13.743,2.272,.096,'b6aa8e',True)
    f.block(0,-.232,2.479,13.766,2.464,.115,'e6ded2',True)
    f.block(-3.49,-.761,.167,5.966,.191,2.33,'9c4837',True,mat='暖红墙')
    f.letters('创新创业教育成果展',-3.44,-.532,1.416,3.976,.41,'f4ede0',True)
    for x in (-6.511,-.45):
        f.block(x,-.433,.144,.437,.215,2.352,'809a8a',True)
        for t in (-.127,.018,.142):f.glow(x+t,-.29,.362,.023,.048,1.759,False)
    for z in (.44,2.258):
        f.glow(-3.474,-.539,z,5.278,.045,.038,False)
        for s in (-1,1):
            a=-3.474+s*2.643
            f.rod((a,-.539,z),(a+s*.179,-.539,z+.214*(1 if z<1 else -1)),.018,'e5eddf')
    for x in (-6.295,-.653):f.glow(x,-.546,.638,.031,.057,1.425,False)
    f.block(4.37,-.76,.125,4.433,.14,2.367,'ece6d8',True,mat='浅色内墙')
    for i in range(6):
        for j in range(3):
            x=2.986+i*.577;z=.535+j*.561
            f.block(x,-.631,z,.496,.069,.44,'b2935c')
            f.block(x,-.593,z+.044,.418,.014,.357,'765638' if (i+j)%3 else '88533d',mat='铺内木纹')
            for a in [1,2,3]:f.block(x,-.581,z+.096+a*.048,.304,.024,.01,'e6d797')
    f.block(.965,-1.122,.16,2.532,.057,2.351,'ccc1a6',True,mat='浅色内墙')
    for u in (.083,1.787):
        f.block(u,-.897,.831,.801,.131,1.43,'85a5c2',mat='收银屏')
    for x in seq(-6.271,6.286,6):
        f.glow(x,.466,2.429,.337,.103,.053,False)
        if -6.<x<6.:f.fixture(x,.196,2.146,True)
    f.block(0,.896,2.611,13.812,.384,.692,'343739',True)
    f.letters('国家级创新创业教育实践基地 · 工大创谷',-2.33,1.147,2.748,7.988,.351,'f4d987',True)
    f.letters('创新创业学院',4.32,1.148,2.799,3.235,.396,'f8d991',True)
    f.block(-1.587,.814,3.301,9.872,.278,.528,'39393a',True)
    f.letters('广东工业大学创新创业学院欢迎您',-1.587,1.029,3.398,6.386,.319,'ea4f31',True)
    for u in (-6.1,-2.741,.317,3.89,6.01):
        f.block(u,.766,.168,.042,.048,2.361,'7d7666')
    # Small step before the windows.
    f.block(.013,1.38,.01,12.744,.881,.115,'b1a79b',True)
    f.block(.014,1.723,.124,12.743,.086,.025,'d4cfbc')

def outdoor_tables(m,d):
    # Side tables flank the canopies; the two through lanes stay free.
    for u in [209.148,229.55]:
        for sy in [-46.52,-38.271,-25.885,-12.422,-3.72,2.81]:
            for k in range(5):
                d.box(u+(k-2)*.139,sy,4.067,.131,1.909,.059,'b57042',mat='铺内木纹')
            for s in (-1,1):
                m.box(u+s*.744,sy,3.766,.284,1.937,.099,'985839')
                for t in (-1,1):
                    a=(u+s*.738,sy+t*.659,3.354);b=(u+s*.238,sy+t*.659,4.051)
                    d.rod(a,b,.079,'a26842',4)
            for t in (-1,1):m.box(u,sy+.66*t,3.673,1.796,.168,.127,'87533a')
    # Broader portal lights and porcelain tile joints along the sheltered row.
    for x in [205.78,232.65]:
        for y in seq(-47.66,4.13,8):
            d.box(x,y,5.926,.207,1.287,.051,'e7ebee',mat='west_strip')
        for y in (-43.,-29.,-17.,-6.,2.66):
            m.meta.setdefault('soffit',[]).append([x,5.814,y,'cool'])
    for x,y,label in [(232.25,3.54,'← 教学五号楼'),(232.25,-46.71,'← 教学六号楼')]:
        f=Front(m,d,x,y,SOUTH,3.352)
        f.block(0.,-.048,0.,.532,.512,2.742,'d7cbb1',True)
        f.lintel(0,.294,1.909,1.276,.331,'255681',label,'f5f9f4',.168)
    # A drinks machine and the two seats observed against the sheltered passage.
    f=Front(m,d,233.748,-40.32,WEST,3.354)
    f.block(0,.232,.118,1.496,.774,1.988,'ad3232',True)
    f.poster(-.072,.63,.424,1.03,1.413,'counter','c8e7eb',.374)
    for u in (-.643,.498):f.glow(u,.679,.444,.046,.066,1.371,False)
    for z in (.766,1.146,1.506):f.block(-.07,.673,z,1.051,.07,.053,'c5dbd8')
    f.block(.582,.683,.88,.158,.043,.314,'222b2c')
    f.fixture(.12,.954,1.84,False)

def column(f,u,y,base=0.):
    f.block(u,y,base,.711,.711,3.632,'dfd5bc',True)
    f.block(u,y,base+.027,.823,.822,2.113,'4169ae')
    for dv in (.16,.26):f.block(u,y,base+dv,.841,.841,.054,'7dc3d0')
    f.block(u,y+.421,base+.601,.61,.023,1.251,'a0bfdf')
    for j in range(7):f.block(u,y+.45,base+.812+j*.124,.32,.022,.027,'355173')

def north_entrance(m,d):
    # The rear entrance opens towards Ring North Road, with twin stairs.
    f=Front(m,d,219.259,-125.24,NORTH,.153)
    f.block(0,.077,3.52,30.289,6.091,.519,'d9d4c1',True)
    f.block(0,3.231,3.177,14.382,.675,.988,'cabfa9',True)
    f.letters('创新创业学院',0.,3.609,3.416,5.851,.581,'f8bc5e',True)
    f.block(0.,3.162,7.356,23.532,.409,.872,'d2c9b9',True)
    f.letters('工大创谷',0.,3.457,7.427,4.961,.713,'af4236',True)
    for u in (-15.,-11.,-7.32,-3.196,3.196,7.32,11.,15.):
        f.block(u,1.817,.07,.443,.467,3.683,'d5c8ad',True)
    for x in (208.876,229.61):
        # Offset the lower landing towards the outer side of each stair.
        slim_stair(m,(x,-136.41),(x,-128.04),3.817,.163,4.195,'c6c1ad','436956')
        m.box(x,-126.01,3.84,4.201,4.81,.378,'a8a48c')
    for u in seq(-12.,12.,8):
        f.glow(u,.589,3.431,1.181,.14,.071)
        if abs(u)<11:f.fixture(u,1.286,3.216,True)
    for u in (-5.78,5.78):
        for v in [2.22,7.69]:
            f.m.pole(*f.p(u,v),.13,.42,7.6,'dfd7be',15)
    f.block(0.,5.321,7.089,19.72,6.689,.493,'b4b19b',True)
    for u in seq(-8.64,8.64,5):
        f.block(u,5.44,6.811,.228,6.378,.48,'c6b99c')
        f.glow(u,5.41,6.757,.145,5.681,.072)
        f.fixture(u,5.45,6.353,True)
    for u in (-5.,5.):
        for k in (-1,1):f.block(u+k*1.098,10.304,.13,.094,.481,.712,'ad4132',True)
        for z in (.331,.884):f.block(u,10.3,z,2.307,.111,.115,'ae4131')
        f.letters('GDUT',u,10.426,.393,1.51,.38,'973423',True)
    reserve(rect(201.,-142.63,238.73,-115.43))
    paved(rect(200.,-141.644,238.85,-116.))
    for v in (-121.836,-118.963,-78.383,-75.094):
        for x in [206.51,212.48,218.98,225.18,231.78]:
            d.box(x,v,3.467,2.81,.156,.074,'e4e7df',mat='west_strip')
            if v in (-121.836,-75.094):m.meta.setdefault('soffit',[]).append([x,3.376,v,'warm'])

def cafe(m,d):
    import shop_fittings as gear
    # Orientation and setback within the courtyard are inferred.
    f=Front(m,d,233.64,-97.89,WEST,.171)
    f.block(0,-1.243,.061,7.627,.127,3.144,'635344',True)
    f.block(0.,.208,2.975,8.194,3.193,.361,'e1dbca',True)
    f.block(0,.456,2.376,7.535,.428,.661,'e6ded3')
    f.block(.11,-1.101,.191,7.228,.098,1.873,'bb8257',mat='铺内木纹')
    for u in (-3.651,-2.692,-1.581,-.935,0,.935,1.581,2.692,3.651):
        f.block(u,.139,.056,.055,.091,2.327,'8a847a',True)
    for u in (-2.273,2.273):
        f.block(u,-.611,.012,2.2,.686,.913,'876045',True)
        f.poster(u,-.961,1.149,1.398,.716,'display','d8d5be',.489)
        f.fixture(u,.12,2.277,True)
        f.block(u,-.622,.924,2.317,.757,.058,'c7baa4')
        f.pane(u,.161,.115,2.609,2.198)
        f.fit(gear.brewer,u-.19,-.591,.985,scale=.891)
        f.fit(gear.payment,u+.71,-.518,.985,rotation=-.216)
        for j in range(3):f.fit(gear.tea,u-.97+j*.121,-.438,.982)
        for j in range(9):f.block(u-.978+j*.247,-.246,.126,.033,.071,.746,'b07c56')
        f.block(u,-.194,.847,2.216,.027,.032,'eac17c',mat='west_amber')
    for s in (-1,1):
        f.fit(gear.door_pull,s*.098,.195,.749)
        f.pane(s*.452,.173,.086,.887,2.153)
    f.block(1.177,1.133,.044,.685,.161,.918,'c7b9a4',True)
    f.info(1.177,1.23,.288,.448,.536,'6a9880')
    for u in (-3.139,3.139):f.planter(u,1.166,0.,.67)
    for u in (-3.413,3.413):
        column(f,u,1.821)
    for v in [2.623,5.03,7.64]:
        f.block(0,v,3.253,7.415,2.497,.295,'e9e2d9',True)
        f.glow(0,v,3.174,5.488,.109,.071,False)
        f.fixture(0.,v,2.942,False)
    for v in (4.849,7.833):
        for u in (-3.417,3.417):column(f,u,v)
    # Flat illuminated fascia, hanging clear strips and a menu stand.
    f.block(0,.629,2.389,2.472,.331,.613,'d8d9d2',mat='西七灯片')
    f.letters('COFFEE',0.,.849,2.522,1.765,.356,'504f45')
    for u in seq(-.763,.763,7):
        f.pane(u,.222,.261,.208,1.924,False)
        f.block(u+.097,.237,.293,.011,.013,1.883,'b1bab2',mat='extrusion')
    f.info(-1.419,1.081,.138,.548,.857,'525b54','e9e0bd')
    f.block(-1.432,1.084,.058,.663,.354,.096,'454a43')
    f.block(2.712,1.243,.048,.323,.318,.754,'d6b547')
    f.letters('COFFEE',-2.264,.241,1.28,.613,.143,'bb4e4c')
    # Warm garden lights along the paths off the open central line.
    for x in (-7.74,7.74):
        for v in (-105.8,-88.86):
            u=x+219.27
            m.pole(u,v,.15,.138,.535,'5e6b6b',9)
            d.box(u,v,.685,.211,.218,.212,'faf0bc',mat='west_lamp')
            m.meta.setdefault('soffit',[]).append([u,.878,v,'warm'])

def create(sc):
    from canopy import paint
    prepare();paint()
    m=Mesh('02 教学楼','创谷 · 展厅、白棚与北侧入口')
    d=Mesh(TRIM_LAYER,'创谷 · 灯箱、告示与休息处')
    open_display(Front(m,d,219.253,13.748,SOUTH,.174))
    # Add lights to the deep south loggia without filling the upper aperture.
    for x in (208.38,212.711,216.721,221.786,226.587,230.13):
        d.box(x,24.514,7.718,.123,7.154,.069,'e3ded5',mat='west_amber')
        m.meta.setdefault('soffit',[]).append([x,6.926,24.87,'warm'])
        m.meta['soffit'].append([x,3.019,15.258,'warm'])
    outdoor_tables(m,d)
    north_entrance(m,d)
    cafe(m,d)
    from garden_details import garden_gallery
    garden_gallery(m,d)
    sc.finish(m);sc.finish(d)
    for name,x,z,eye,alias in [
        ('创谷成果展',219.255,14.12,[219.31,23.11,.176,0.,5.],'创新创业教育成果展 创新创业学院'),
        ('白棚采光井',219.255,-2.27,[224.11,5.945,3.351,-28.,-8.],'教三教五 中轴 天井'),
        ('创谷北入口',219.29,-128.36,[219.31,-142.05,.066,180.,9.],'创新创业学院 工大创谷北侧'),
        ('教学庭院咖啡店',233.64,-97.89,[221.05,-97.87,.167,90.,4.],'COFFEE 中庭休息区')]:
        sc.poi(name,x,z,3.18 if name!='教学庭院咖啡店' else 1.71,33.,.41,.37,'教学区',alias)
        sc.landmarks[-1]['arrival']=eye
