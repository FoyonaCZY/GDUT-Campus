"""Street-level infill for the two residence districts.

Town-campus walk-through, west pavement pan, GDUT logistics move notice
and campus-card service directory. Tenant labels not legible in the survey
are descriptive categories only. All shop interiors are indicative.
"""
from frontage import *
import shop_fittings as fittings

def shell(f,w,label,color,glow=True,ink='fff7e5'):
    # Open recess. The door slides parallel to the shopfront. The display
    # tables and shelving are behind the mullions, not an image at the curb.
    f.slab(0,-.74,.091,w,4.18,'d5cbb3',.136)
    f.block(0,-2.76,.08,w,.191,2.784,'746751',True)
    f.block(0,-1.37,2.642,w,3.392,.114,'d8cdb0',True)
    for u in (w*-.5,w*.5):
        f.block(u,-1.115,.045,.177,3.382,2.75,'a49780',True)
        f.block(u,.548,.102,.241,.254,2.67,'d2c7ab')
        f.block(u,.632,.166,.254,.151,.291,'756f69')
    for u in seq(-w*.5+.642,w*.5-.645,max(2,round(w/2.31))):
        f.glow(u,-1.28,2.522,1.283,.222,.081,glow)
        f.block(u,-.13,2.524,1.364,.116,.062,'837b68')
    f.canopy(0,.242,2.261,w+.038,.92,'8b8a83',glow)
    f.lintel(0,.65,2.37,w+.071,.587,color,label,ink,.391 if len(label)>6 else .432,offset=-2.62 if label=='饮品' else 0.)
    f.block(0,.636,2.922,w,.294,.048,'8e8e85')
    f.block(0,.691,2.299,w,.064,.063,'535551')
    for u in seq(-w*.5+.24,w*.5-.24,round(w/.51)):
        f.block(u,.716,2.91,.033,.037,.065,'999991')

def window(f,a,b,till=.728):
    w=b-a;c=(a+b)/2
    f.block(c,.063,.073,w,.147,till-.073,'625a51',True)
    f.block(c,.17,till-.068,w+.075,.289,.096,'a39a7c',True)
    for u in seq(a+.039,b-.039,max(1,round(w/1.36))):
        f.block(u,.118,till,.059,.109,2.31-till,'424747',True)
        f.block(u,.178,till,.022,.012,2.31-till,'a9a99d')
    f.block(c,.122,1.964,w,.113,.073,'554f4a')
    f.block(c,.095,2.057,w,.097,.126,'78827e')
    f.block(c,.096,.103,w,.109,.081,'454845')
    f.block(c,.143,.293,w,.06,.037,'8c877a')
    for k in range(4):f.block(c,.34,2.10+k*.043,w+.146,.065,.031,'8a8f88')

def shelf(f,u,v,z,w,rng,height=1.434):
    f.block(u,v,z,w,.371,height,'9f937d',True)
    f.poster(u,v+.197,z+.032,w-.031,height-.031,'counter',repeat=w/3.116,start=rng.uniform(.03,.7))
    for k in range(6):
        f.block(u,v+.259,z+k*.193*height,w,.166,.023,'e9e1cb')
    for s in (-1,1):f.block(u+s*.49*w,v+.271,z,.043,.116,height,'92897e')

def register(f,u,v,w,accent):
    f.block(u,v,.105,w,.607,.788,'a19276',True)
    f.block(u,v+.322,.135,w-.129,.047,.648,accent)
    f.block(u,v,.86,w+.138,.734,.084,'d2cfbc',True)
    for t in seq(-.431,.431,max(2,round(w/.271))):
        f.block(u+t*w,v+.362,.161,.023,.014,.62,tint(accent,.779))
    f.fit(fittings.payment,u-w*.262,v-.071,.946,rotation=.105,scale=.986)
    f.block(u+.1,v+.116,.941,.11,.153,.191,'dfd9bf')
    f.block(u+.097,v+.195,.997,.075,.014,.087,'728375')

def bottles(f,u,v,z,w,n,rng):
    for k in range(n):
        a=u+(k-(n-1)*.5)*w/n
        if k%5==3:
            f.fit(fittings.paper_stack,a,v,z,scale=min(.886,w/n*8.),height=.699)
        else:
            f.fit(fittings.tea,a,v,z,rng.uniform(-.329,.227),scale=min(1.09,w/n*8.4),height=rng.uniform(.793,1.112))

def print_room(f,w):
    f.door(-w*.206,.097,.093,2.136,2.081,True)
    window(f,-.213,w*.5-.135,.502)
    register(f,w*.218,-.477,2.54,'4f7e85')
    f.poster(1.514,-2.642,.474,3.033,1.969,'west_louvre','c7bfba',1.8)
    for u in (.617,2.117):
        f.block(u,-1.41,.116,1.162,.671,.89,'cec7b7')
        for j in range(3):
            f.block(u,-1.031,.257+j*.21,1.009,.136,.182,'c9c7c1')
            f.block(u,-.957,.317+j*.21,.517,.04,.052,'575d5b')
        f.block(u,-1.3,1.02,1.123,.537,.242,'525a5a')
        f.block(u,-1.14,1.259,1.017,.324,.046,'d9d7ce')
    f.info(w*.42,.236,1.09,.479,.661)
    for i in range(9):f.block(w*.371,-.447,.94+i*.026,.324,.266,.021,'e0dfd7')

def parcel(f,w):
    f.door(-1.,.082,.093,2.97,2.079,True)
    for u in (-4.41,1.21,3.32,5.28):
        f.block(u,-1.171,.093,1.764,1.475,2.086,'646a6d',True)
        for j in range(5):
            f.block(u,-.318,.147+j*.417,1.78,.427,.049,'a4afb2')
            for k in range(4):
                i=4*j+k
                color=['a3784b','bf986a','cfb184','8c684a','ddd7c8'][(i+int(abs(u*10)))%5]
                sx=u+(k-1.5)*.415
                f.block(sx,-.241,.193+j*.417,.396,.251,.244+.043*((i+j)%3),color)
                f.block(sx,-.098,.227+j*.417,.192,.048,.093,'e6deca')
    for u in (-3.18,4.34):
        f.block(u,.136,.117,.206,.182,2.166,'d3d6cf',True)
        f.info(u,.246,.964,.481,.799,'357b9e')
    f.glow(0,.761,2.408,w-.28,.068,.066,False)

def campus_card(f,w,with_bank):
    shell(f,w,'广东工业大学校园卡管理中心','dbd9d2',False,'385c90')
    f.door(0,.135,.089,2.44,2.092,True,'787d7c')
    for s in [-1,1]:
        u=s*w*.273
        f.block(u,-1.685,.079,w*.389,.268,2.49,'bdc3bd',True)
        f.poster(u,-1.53,.537,w*.371,1.698,'glazing','a5b9b3',.273)
        f.info(u,-1.423,.927,.521,.864,'4088a7','c3d3c9')
        register(f,u,-.51,w*.326,'809da2')
        f.block(s*1.37,.142,.121,.323,.427,2.17,'d5cfc3',True)
    if with_bank:
        u=w*.5+2.943
        f.lintel(u,.354,2.367,5.745,.53,'d2d1cc','自助银行','454745',.348)
        f.block(u,.305,.114,5.634,.381,2.241,'c9c9c5',True)
        for s in (-1,1):
            a=u+1.23*s
            f.block(a,.617,.126,1.948,.33,2.104,'424743',True)
            f.block(a,.782,.242,1.81,.042,1.472,'8c9491')
            f.block(a,.819,1.967,1.863,.061,.123,'ac3c3b')
            f.block(a,.847,.341,.037,.035,1.495,'445155')

def district(sc):
    prepare()
    from west_windows import west_seven
    west_seven(sc)
    m=Mesh('06 生活东区配套','东区社区沿街门面')
    d=Mesh(TRIM_LAYER,'东区 · 服务点灯箱和货架')
    # East 10 west end, East 1 ground-level parcel counter. Setbacks and
    # individual tenant widths are approximate, based on the shared arcade.
    campus_card(Front(m,d,-2.49,-338.99,WEST,.16),10.27,True)
    sc.finish(m);sc.finish(d)
    m=Mesh('06 生活东区配套','东一 · 文印室和快递驿站')
    d=Mesh(TRIM_LAYER,'东一 · 货架和纸箱')
    f=Front(m,d,306.19,-325.01,SOUTH,.148)
    shell(f,10.16,'东一文印室','3c595e',False)
    print_room(f,10.16)
    f=Front(m,d,318.24,-325.01,SOUTH,.148)
    shell(f,13.442,'菜鸟驿站','289ab1',False)
    parcel(f,13.442)
    for x,y,X,Y in [(298.2,-326.2,325.76,-317.05),(-8.7,-345.44,.1,-327.12)]:
        paved(rect(x,y,X,Y));reserve(rect(x,y,X,Y))
    sc.finish(m);sc.finish(d)
    sc.poi('东一驿站',317.61,-325.17,1.68,31.,.21,.139,'生活东区','菜鸟驿站 东一文印室 快递')
    sc.poi('东十校园卡服务点',-2.44,-338.31,1.61,28.,-1.49,.208,'生活东区','校园卡管理中心 自助服务')
    from west_six import places
    places(sc)
