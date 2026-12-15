"""Building-specific pedestrian approaches and sheltered thresholds.

The original footprints constrain the walls and open corridors. Door bay
assignments and non-photographed secondary elevations remain approximate.
"""
from frontage import *

ENTRIES=[
        ('教一','教学一号楼',453.88,22.25,SOUTH,8.71,'class','658072',.157),
        ('教二','教学二号楼',491.43,-73.4,SOUTH,9.38,'class','70865e',.156),
        ('教三','教学三号楼',252.73,30.11,SOUTH,7.37,'class','416f64',.157),
        ('教四','教学四号楼',263.34,-65.67,SOUTH,7.36,'class','678064',.156),
        ('教五','教学五号楼',166.41,30.14,SOUTH,7.22,'class','4b7167',.159),
        ('教六','教学六号楼',182.11,-66.07,SOUTH,6.212,'class','587863',.16),
        ('工一','工学一号馆',484.11,450.17,SOUTH,9.87,'lab','5e7982',.16),
        ('工二','工学二号馆',548.93,370.6,SOUTH,9.85,'lab','517c85',.16),
        ('工三','工学三号馆',492.87,289.537,SOUTH,9.74,'lab','975c42',.162),
        ('工四','工学四号馆',492.95,210.05,SOUTH,9.75,'lab','9f694c',.162),
        ('实一','实验一号楼',687.44,369.77,SOUTH,9.82,'lab','4a746d',.163),
        ('实二','实验二号楼',671.05,290.14,SOUTH,9.93,'lab','52796d',.162),
        ('实三','实验三号楼',703.12,210.17,SOUTH,10.19,'lab','507669',.162),
        ('实四','实验四号楼',680.43,124.98,SOUTH,10.39,'lab','587e77',.164),
        ('理学','理学馆',670.17,450.21,SOUTH,10.46,'lab','a25e48',.164),
        ('综合楼','综合楼',352.38,428.43,EAST,9.45,'civic','52657a',5.55),
        ('行政楼','行政楼',352.43,515.49,EAST,9.31,'civic','506678',5.55),
        ('会议中心','会议中心',431.27,506.42,WEST,9.73,'civic','715548',5.55),
        ('立德A','立德科技楼 A',816.14,367.18,SOUTH,9.17,'office','8b7254',.162),
        ('立德B','立德科技楼 B',824.93,288.8,SOUTH,10.117,'office','847863',.16),
        ('结构','结构实验楼',815.53,119.63,NORTH,10.17,'lab','6c7e7d',.162),
        ('创新A','创新科技楼 A',398.24,-161.27,SOUTH,9.97,'office','596b6d',.16),
        ('创新B','创新科技楼 B',313.41,-161.28,SOUTH,10.18,'office','566970',.161),
        ('求是A','求是科技楼 A',482.378,-166.82,SOUTH,12.12,'office','6d7c87',.166),
        ('求是B','求是科技楼 B',490.17,-215.67,SOUTH,9.26,'office','6d7c87',.158),
        ('活动中心','文化活动中心',-4.13,-94.47,EAST,13.15,'gym','477076',2.046),
        ('体育馆','体育馆',-409.64,-86.12,SOUTH,16.36,'gym','527488',5.493),
        ('服务中心','东区服务中心',120.76,-516.17,SOUTH,9.71,'office','406752',.159),
        ('校医院','校医院',98.62,-586.18,SOUTH,10.916,'office','578471',.16),
        ('物业','西苑服务站',-644.09,-299.11,SOUTH,6.515,'lab','607268',.16),
        ('西苑','西苑配套用房',-686.73,-288.45,SOUTH,7.155,'lab','596e73',.16)
    ]
def apron(f,w,d,lead=-.8):
    corners=[f.p(u,v) for u,v in [(-w*.5,lead),(w*.5,lead),(w*.5,d),(-w*.5,d)]]
    g=Polygon(corners)
    reserve(g.buffer(.39))
    if f.h<1.:
        paved(g)
        f.m.surface(g,f.h+.002,'walk','dcdad2')

def mullions(f,u,v,z,w,height,frame='44595f',tone='a2b3b9'):
    f.block(u,v-.076,z,w,.193,height,'415962',True)
    f.poster(u,v+.029,z+.035,w-.017,height-.06,'glazing',tone,w/10.16)
    for sx in seq(u-.5*w+.044,u+.5*w-.044,max(1,round(w/1.29))):
        f.block(sx,v+.092,z,.052,.097,height,frame)
    for s in [.078,.689,.976]:
        f.block(u,v+.104,z+height*s,w,.091,.074,frame)
    f.block(u,v+.094,z+.938,w,.066,.052,'9b4a3a')

def public_entry(f,name,width=9.48,variant='lab',accent='517570'):
    h={'lab':3.87,'hall':4.03,'class':3.84,'gym':5.25,'civic':3.34,'office':3.73}[variant]
    steel='44595d'
    elevated=f.h>1.
    wide=width>11.8
    # Dark glass is recessed inside the outer frame, with deep returns.
    door_w=3.64 if wide else 2.572
    dh=2.527 if variant!='civic' else 2.319
    floor=.075
    f.slab(0,.244,floor,width+.55,1.637,'c3bca9')
    f.block(0,.531,.071,width+.531,.063,.026,'c9c6b0')
    f.block(0,-.227,floor,width-.24,.279,h-.36,'4d5756',True)
    f.door(0.,.248,floor,door_w,dh,False,steel)
    half=width/2
    for s in (-1,1):
        inner=door_w/2+.081;outer=half-.398
        mid=(outer+inner)*.5*s
        mullions(f,mid,.012,floor,outer-inner,h-.819,steel)
        f.block(s*(half-.19),.205,.042,.361,.721,h-.39,IVORY,True)
        f.poster(s*(half-.19),.578,.217,.349,h-.774,'entry_plaster','e3e2d9',.163)
        f.block(s*(half-.19),.23,.068,.377,.759,.221,'807d72')
        if wide:
            f.block(s*(inner+.626),.211,.12,.085,.108,dh+.065,steel)
            f.block(s*(inner+1.226),.209,.11,.075,.114,dh+.07,steel)
            for i in (.14,.31):
                f.rod((s*(inner+.405+i),.328,.8),(s*(inner+.405+i),.328,1.69),.023,STEEL,7)
        if s>0:f.info(mid,.207,1.153,.482,.738,accent)
    # Transom, mat edges and top jamb.
    f.block(0,.084,dh+.145,door_w+.141,.273,max(.11,h-dh-.836),'465d63',True)
    for sx in seq(-door_w/2,door_w/2,3):
        f.block(sx,.225,dh+.162,.051,.067,max(.103,h-dh-.864),'7b8989')
    depth=1.182 if variant in ('class','civic') else 2.52
    fascia='d7d1bc';letters='4b4944'
    if variant=='lab':
        f.block(0,.64,h-.65,width+.079,.68,.58,accent)
        for sx in seq(-half+.103,half-.103,max(4,round(width/.196))):
            f.block(sx,.999,h-.648,.068,.044,.494,tint(accent,.68))
        fascia=accent;letters='ece5cf'
    elif variant=='class':
        fascia='558373';letters='edf2df'
    elif variant=='gym':
        fascia='3d5561';letters='ececeb'
        for z in (dh+.27,dh+1.43):
            f.block(0,.165,z,width-.73,.071,.088,'7a8a8f')
    elif variant=='civic':
        fascia='e4dccd';letters='465a73'
    f.canopy(0,.247+depth*.5,h-.816,width+.38,depth,'cfc7b9',variant in ('civic','office'))
    f.lintel(0,.227+depth,h-.756,width+.343,.674,fascia,name,letters,.472)
    if not elevated:
        apron(f,width+.863,depth+2.56)
        for s in [-1,1]:
            dx=s*(half-.223)
            if variant in ('lab','office','gym'):
                f.block(dx,depth+.046,.124,.19,.176,h-.774,STEEL,True)
                f.block(dx,depth+.046,.102,.216,.203,.397,'7f837e')
            if variant in ('gym','office'):f.planter(dx-s*.556,1.051,.071,.913)
        f.block(0,1.804,.019,width+.124,.122,.013,'68645d')
    if variant=='class':
        f.block(-half+.499,.719,.873,.326,.156,1.557,accent)
        for i in range(3):f.block(-half+.499,.817,1.907-i*.324,.154,.026,.117,'efebd8')

def hall_rows(sc):
    # For each selected entrance the reference point is on the exposed face
    # closest to the pedestrian approach. Elevated thresholds match the deck.
    for code,name,x,y,side,width,style,tone,floor in ENTRIES:
        # Plot 56 has a walkable double-return hall in market_hall.
        if code=='服务中心':continue
        m=Mesh('08 道路桥梁',code+' · 入口构架')
        d=Mesh(TRIM_LAYER,code+' · 雨棚与门窗')
        f=Front(m,d,x,y,side,floor)
        public_entry(f,name,width,style,tone)
        dressing(f,name,width,style,tone)
        approach(f,code)
        if code=='求是A':
            # The broad white soffit reaches past the entrance and its side glazing.
            f.block(0,.75,3.15,23.14,.513,1.139,'e1e1d6')
            for u in [-9.09,9.09]:
                mullions(f,u,.574,.071,4.72,3.112,'778689','9bc2c1')
            f.canopy(0,1.262,3.817,22.461,2.365,'dedfd6')
        if code=='校医院':
            f.block(-3.58,2.86,3.116,.556,.086,.554,'f6f7ed')
            for w,h in [(.147,.424),(.421,.146)]:
                f.block(-3.58,2.932,3.393-h*.5,w,.052,h,'ad4344')
            f.block(0,2.861,3.038,8.51,.071,.664,'d5e1d8')
            f.letters('校医院',0,2.959,3.132,2.608,.519,'397161',True)
        if code=='体育馆':
            f.block(0,2.864,4.083,16.5,.156,.331,'c3c7c7')
            for u in (-5.44,-3.61,3.61,5.44):
                f.block(u,.377,.912,.517,.109,.508,'a35842')
                f.block(u,.453,1.086,.234,.022,.077,'ddb99b')
        sc.finish(m);sc.finish(d)

def create(sc):
    prepare()
    hall_rows(sc)


def approach(f,code):
    if f.h>1.:return
    length={
        '教一':39.7,'教二':44.1,'教三':31.7,'教四':15.02,'教五':31.2,'教六':8.17,
        '工一':20.3,'工二':20.3,'工三':20.3,'工四':20.3,'实一':20.3,'实二':20.3,
        '实三':20.1,'实四':14.8,'理学':21.2,'立德A':22.85,'立德B':21.77,'结构':52.82,
        '创新A':14.3,'创新B':13.77,'求是A':16.2,'求是B':19.69,
        '服务中心':15.67,'校医院':27.14,'物业':12.4,'西苑':13.45
    }.get(code,9.)
    width=4.86 if code not in ['校医院','服务中心','教二','求是A'] else 6.42
    g=Polygon([f.p(u,v)for u,v in [(-width/2,3),(width/2,3),(width/2,length),(-width/2,length)]])
    paved(g);reserve(g.buffer(.25))
    for k in (-1,1):
        f.block(k*(width/2-.062),3.57,.017,.112,3.41,.016,'9b9c8e')
    if code=='校医院':
        f.block(0,5.03,.014,7.38,1.984,.07,'c6c6c1',True)
        for u in [-2.74,2.74]:
            for v in [4.29,5.51]:f.m.pole(*f.p(u,v),.181,.045,.921,'a1a7a3',8)
            for z in (.498,.932):f.rod((u,4.24,z),(u,5.57,z),.038,'94a29e')

def protected(x,y,margin=0.):
    # Keep procedural planting and parked vehicles out of entrance approaches.
    for code,_,a,b,(rx,ry),w,_,_,h in ENTRIES:
        if h>1.:continue
        u=(x-a)*rx+(y-b)*ry
        v=(x-a)*-ry+(y-b)*rx
        if -1.8-margin<v<16.+margin and abs(u)<(w/2+.67 if v<6 else 2.587)+margin:return True
    if 341.3<x<378.3 and -192.<y<-152.6:return True
    if -567.42<x<-497.1 and -418.71<y<-415.75:return True
    if -663.1<x<-600.86 and -419.5<y<-414.88:return True
    if -661.1<x<-597.13 and -399.98<y<-389.5:return True
    if -503.41<x<-482.53 and -394.04<y<-308.1:return True
    if -984.7<x<-920.2 and -399.98<y<-383.1:return True
    if -886.<x<-760. and -400.17<y<-381.:return True
    if -756.31<x<-717. and -399.91<y<-355.78:return True
    if 201.5<x<236.5 and -158.17<y<-115.3:return True
    if 222.53<x<235.48 and -102.88<y<-93.05:return True
    return False

def dressing(f,name,width,variant,c):
    half=width*.5
    if variant=='class':
        # Porcelain lower band, number tile and recessed notice panel.
        for s in (-1,1):
            u=s*(half-.214)
            f.poster(u,.617,.237,.391,2.722,'entry_plaster','ffffff',.146)
            f.block(u,.633,2.877,.491,.121,.082,'a8b293')
        f.info(half-.921,.195,.823,.782,1.216,'397272','dbd9ca')
        for u in (-1.72,1.72):
            f.glow(u,.967,2.957,.83,.19,.063,False)
        if name in ('教学一号楼','教学三号楼','教学四号楼'):
            for s in (-1,1):
                f.block(s*(half+.623),.303,.076,1.021,.561,3.512,'d7d0b7',True)
                f.grille(s*(half+.619),.615,.497,.822,2.512,'5d796d')
    elif variant=='lab':
        # Ribbed service bay and flush metal returns, visible from the street.
        for s in (-1,1):
            u=s*(half-.782)
            if '工学' in name:
                f.block(u,.381,.129,.939,.557,2.871,'d2cdbc',True)
                f.grille(u,.694,.377,.808,2.431,'c2ccbf')
            else:
                for dx in (-.303,0.,.303):
                    f.block(u+dx,.207,.169,.063,.223,2.852,'939a9b')
                f.block(u,.392,2.818,.981,.471,.128,'d5d1bf')
        if '工学' in name:
            f.info(-half+1.846,.205,.889,.774,1.363,c)
            for xx in (-half+.147,half-.147):
                f.block(xx,1.839,2.889,.157,2.168,.176,'798b8d')
                f.block(xx,2.717,.176,.345,.396,2.869,'e2ddcf',True)
                f.block(xx,2.786,.133,.364,.389,.26,'777f7d')
        else:
            f.block(0,2.921,3.063,width*.836,.062,.063,'e1ded3')
            f.block(-2.07,.182,.312,1.037,.17,2.314,'59777a')
            f.info(-2.07,.293,.87,.887,1.371,'f4efe5','52717b')
    elif variant=='office':
        for s in (-1,1):
            u=s*(half-.733)
            f.block(u,.31,.13,.442,.275,2.801,'939b9e')
            for x in seq(u-.175,u+.175,5):
                f.block(x,.497,.196,.032,.087,2.78,'c5c6c2')
        f.glow(0,2.812,2.923,width*.789,.039,.035)
    elif variant=='gym':
        for u in seq(-half+.61,half-.61,8):
            f.block(u,.266,2.842,.054,.106,1.39,STEEL)
        for s in (-1,1):
            f.info(s*(half-1.24),.263,.798,.84,1.571,'486976')
            f.block(s*(half-.376),1.381,.037,.641,.662,4.388,'c1c4bd',True)
            f.glow(s*(half-.381),1.734,1.17,.068,.061,2.71,False)
    elif variant=='civic':
        for s in (-1,1):
            f.info(s*2.773,.276,1.061,.383,.521,'805842')
            f.planter(s*(half-.217),1.076,f.h*.001,.974)
        for u in seq(-half+.072,half-.072,27):f.block(u,.914,2.429,.087,1.111,.106,'986c47')
