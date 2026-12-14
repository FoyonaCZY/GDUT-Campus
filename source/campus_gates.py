"""Pedestrian-scale entry courts aligned with the road / plot intersections.

Freestanding signs, shade roofs and flanking fences are visual estimates.
No seasonal arch is permanently installed. The full traffic lane is kept open.
"""
from math import degrees
from frontage import *

def booth(f,u,hand,accent):
    # Stone sill, corner glazing, recessed door, three roof courses and fascia.
    f.slab(u,-.78,.137,4.05,4.12,'bdbbb3',.196)
    f.block(u,-.86,.131,3.33,3.397,2.857,'54666b',True)
    for dz,color in [(0.,'9f9a8e'),(.088,'b8b6ae'),(.61,'aaa69a')]:
        f.block(u,-.86,.156+dz,3.386,3.474,.519 if dz==.088 else .125,color)
    f.poster(u,.851,.819,3.296,1.577,'glazing','9db9c0',.277)
    for x in (-1.641,-.535,.535,1.641):
        f.block(u+x,.922,.789,.073,.105,1.818,'4b5d60')
    for z in (.764,1.923,2.388):f.block(u,.932,z,3.41,.113,.074,'4c5a5a')
    for d in (-1,1):
        f.block(u+d*1.628,-.805,.137,.147,3.447,.678,'bbbbb1')
        f.block(u+d*1.659,-.826,.764,.116,3.409,.064,'4c5a5e')
        for v in (-2.581,-1.493,-.187,.863):
            f.block(u+d*1.686,v,.735,.076,.076,1.78,'c8cec8')
    f.block(u,-.91,2.43,3.758,3.84,.346,'e2e0d8')
    f.block(u,-.89,2.763,3.98,4.28,.273,'777e7f')
    f.block(u,-.943,3.043,4.044,4.27,.087,'aeb5b6')
    f.block(u,.982,.857,3.628,.348,.077,'b5b8b1')
    f.glow(u,1.018,2.406,2.18,.093,.044,False)
    f.info(u+hand*1.226,.981,1.209,.472,.617,accent)
    f.block(u+hand*1.245,.975,1.971,.522,.071,.252,accent)

def fence(f,a,b,depth=-1.39):
    w=b-a
    f.block((a+b)/2,depth,.035,w,.291,.346,'afa99d',True)
    for j in range(3):
        f.block((a+b)/2,depth,.448+j*.578,w,.059,.073,'858e8c')
    for u in seq(a,b,max(1,round(w/1.994))):
        f.block(u,depth,.219,.131,.11,1.496,'7b8987',True)
        f.block(u,depth,1.714,.161,.143,.076,'b6b9af')
    for u in seq(a,b,max(1,round(w/.187))):
        f.block(u,depth,.366,.026,.034,1.18,'768685')

def sign_column(f,u,v,tag,large=True):
    # The slim dark-blue school marker in campus photos, with silver returns.
    w=.99 if large else .773
    h=6.365 if large else 4.124
    f.block(u,v,.024,w+.345,1.074,.295,'aaa697',True)
    f.block(u,v,.299,w,.679,h,'233e54',True)
    for s in (-1,1):
        f.block(u+s*(w*.5-.02),v,.283,.043,.691,h+.055,'9eaeaf')
    f.block(u,v,h+.294,w+.062,.743,.103,'859898')
    text='广东工业大学' if large else tag
    f.rod((u,v+.333,h-.342),(u,v+.391,h-.342),.313,'eee8df',22)
    f.rod((u,v+.39,h-.342),(u,v+.423,h-.342),.263,'ab4144',22)
    f.letters('工',u,v+.455,h-.501,.303,.309,'eee3ce')
    sign(f.d,'gateVert'+hashlib.sha1(text.encode()).hexdigest()[:9],text,*f.p(u,v+.387),f.h+.849,
         w*.621,h-1.713,(-f.r[0],-f.r[1]),'efefea',kai=large,vertical=True)
    f.block(u,v+.357,.479,w*.819,.041,.142,'8e303a')
    for d in (-.328,.328):f.block(u+d*w,v+.418,.421,.031,.034,.204,'a7a590')

def retracted(f,u,side):
    # A folded stainless-steel screen at the side of the pavement.
    for i in range(6):
        a=u+side*i*.212
        f.block(a,-.13,.2,.061,.338,1.189,'8e9797')
        for k in (-1,1):
            f.rod((a,-.024,.721+.478*k),(a+side*.394,-.007,.721-.478*k),.022,'bdc5c4')
        f.rod((a,-.251,.188),(a,.023,.188),.081,'40494c',10)
    f.block(u,-.12,.131,.22,.47,1.319,'5e696d',True)
    f.block(u,.129,.225,.171,.042,1.117,'a2acaf')
    f.block(u,.159,.868,.155,.031,.234,'a33738')

def entry(m,details,x,y,out,half,label,side,school=True,caption=None):
    f=Front(m,details,x,y,(out[1],-out[0]),.096)
    # Leave sight lines open across the lane. All marker positions are referenced
    # to the kerb, independent of the amount of traffic or pedestrians.
    apron=Polygon([f.p(u,v) for u,v in [(-half-5.8,-6.),(half+5.8,-6.),(half+5.8,3.52),(-half-5.8,3.52)]])
    reserve(apron.buffer(1.16))
    for s in [-1,1]:
        safe=half+.47
        f.slab(s*(half+3.),-1.32,.092,5.85,8.54,'c6c4b9')
        retracted(f,s*safe,s)
        if s<0:fence(f,-half-9.4,-half-4.38)
        else:fence(f,half+4.38,half+9.4)
        for d in (1.74,3.62):
            f.m.pole(*f.p(s*(half+d),2.07),.134,.132,.803,'9da5a2',12)
            f.d.pole(*f.p(s*(half+d),2.07),.81,.141,.063,'eee2a9',12)
        for d in (6.37,7.38,8.61):
            hedge(*f.p(s*(half+d),-.78),.891,.097)
    sign_column(f,-side*(half+3.091),.399,label,school)
    booth(f,side*(half+3.733),side,'3b6980')
    if school:
        f.block(-side*(half+5.14),.224,.131,2.91,.427,1.381,'9b978c',True)
        f.block(-side*(half+5.14),.237,1.51,2.97,.492,.067,'cecbc4')
        f.letters(label,-side*(half+5.14),.488,.638,1.998,.478,'6a3e31',True)
    else:
        f.lintel(side*(half+3.733),1.112,2.456,3.582,.389,'52666b',caption or label,'f4e8cf',.278)
    # Asphalt threshold and segmented trench drains are flush with the roadway.
    f.block(0,-2.619,.041,half*1.942,.348,.018,'747978')
    for sx in seq(-half+.3,half-.3,round(half*8.41)):
        f.block(sx,-2.61,.062,.069,.241,.01,'313a40')

    return f


def residential(sc,name,x,y,out,half,side,public_name,aliases,eye=16.,pitch=3.):
    """Derive the sign and walk start from the same entrance axis."""
    m=Mesh('08 道路桥梁',name+' · 入口')
    d=Mesh(TRIM_LAYER,name+' · 门窗与地面标记')
    district=name[:4]
    if name=='生活西区东门':
        from west_east_gate import build
        f=build(m,d,x,y)
    else:
        side_name=name[2:]
        f=entry(m,d,x,y,out,half,district,side,False,side_name)
        # Give each side of the pedestrian approach its own kerb and narrow
        # paving strip. No independent collision bodies for tile grooves.
        for s in [-1,1]:
            u=s*(half+.825)
            f.block(u,-3.85,.098,1.48,3.31,.013,'c9c5b8')
            for i in range(6):
                f.block(u,-5.47+i*.632,.111,1.46,.019,.005,'807e73')
            for j in (-1,0,1):
                f.block(u+j*.086,-3.95,.112,.043,2.918,.009,'b8a575')
        if name=='生活西区西门':
            # Along the river, keep planting on the banks. The bridge deck,
            # handrail and water limits come from the actual channel intersection.
            for s in [-1,1]:
                for u in [8.17,11.08]:
                    f.block(u*s,-4.07,.096,2.72,1.34,.333,'b7ae99',True)
                    f.block(u*s,-4.07,.438,2.57,1.22,.056,'726955')
                    for t in [-.88,-.32,.32,.88]:
                        hedge(*f.p(u*s+t,-4.07),.827,.43)
        if name=='生活西区北门':
            # Lower, narrow opening at the end of West Garden Road 1.
            for s in [-1,1]:
                f.block(s*(half+1.13),-3.25,.115,.073,4.78,.134,'b4b2a4')
    sc.finish(m);sc.finish(d)
    if name=='生活西区东门':
        from west_east_gate import street_scene
        street_scene(sc,x,y)
    az=atan2(out[0],out[1])
    sc.poi(name,x,y,1.88,hypot(eye+5.47,3.57),az,atan2(3.57,eye+5.47),
           district,public_name+' '+aliases)
    a,b=f.p(0,eye)
    sc.landmarks[-1]['arrival']=[round(a,3),round(b,3),.066,round(degrees(atan2(-out[0],out[1])),3),pitch]

def residence_districts(sc):
    # The east / northeast entrance is on the diagonal end of the third
    # cross street. The right-hand building on the plan is outline 58.
    residential(sc,'生活东区东门',281.02,-517.64,(.730824398,-.682565528),5.9,-1,
                '东区东门','生活东区东北门 东区东北门 东生活区东北门 东生活区东门 东北门 广工一路 东苑三横路',15.4)
    residential(sc,'生活东区西门',-171.16,-406.5,(-1.,0.),5.32,1,
                '东区西门','东生活区西门 广工二路 东苑二横路',13.5)
    residential(sc,'生活西区西门',-1022.64,-406.5,(-1.,0.),5.07,1,
                '西区西门','西生活区西门 西四饭堂 国医西路 西苑横路',17.68)
    residential(sc,'生活西区北门',-581.39,-596.65,(0.,-1.),4.81,1,
                '西区北门','西生活区北门 西苑一路 康陵路',15.22)
    residential(sc,'生活西区东门',-487.8,-406.5,(1.,0.),5.11,1,
                '西区东门','西生活区东门 国医东路 西苑横路',17.2,4.)

def create(sc):
    prepare()
    m=Mesh('08 道路桥梁','教学区东门与东侧入口')
    d=Mesh(TRIM_LAYER,'教学区东门与东区 · 五金')
    entry(m,d,828.08,65.48,(.993695,-.11208),5.76,'东门',-1)
    sc.finish(m);sc.finish(d)
    residence_districts(sc)
    m=Mesh('08 道路桥梁','板球场西北门与西区入口')
    d=Mesh(TRIM_LAYER,'西区门口 · 标识与金属件')
    entry(m,d,-508.79,-200.02,(-.117,-.99313),3.97,'西北门',-1)
    from northwest import junction
    junction(m,d)
    # East pavement crossing in front of the side entrance.
    for i in range(14):
        m.box(-483.81,-406.5+(i-6.5)*.661,.061,2.701,.329,.004,'f2ead5')
    sc.finish(m);sc.finish(d)
    m=Mesh('08 道路桥梁','南门两侧与校名石前场')
    d=Mesh(TRIM_LAYER,'南门 · 灯具及引导标识')
    # The main steps and centre of the public plaza remain open.
    for x,y,side in ((359.6,646.8,-1),(489.,612.2,1)):
        f=Front(m,d,x,y,SOUTH,.131)
        sign_column(f,side*6.211,.021,'南门',True)
        retracted(f,-side*5.31,-side)
        for v in (-3.61,-2.51,-1.41):
            f.m.pole(*f.p(side*5.71,v),.114,.092,.699,'939a98',10)
        reserve(rect(x-9.,y-4.91,x+9.,y+3.61))
    for a,b in [(369.,386.54),(394.37,412.47),(422.3,433.41),(461.21,475.16)]:
        for u in seq(a,b,max(1,round((b-a)/2.54))):
            m.pole(u,619.73,.117,.195,.411,'858684',10,.16)
            d.pole(u,619.73,.499,.16,.035,'d3c7a2',10)
    sc.finish(m);sc.finish(d)
