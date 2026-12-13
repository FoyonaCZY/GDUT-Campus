"""Street-level infill for the two residence districts.

Town-campus walk-through, west pavement pan, GDUT logistics move notice
and campus-card service directory. Tenant labels not legible in the survey
are descriptive categories only. All shop interiors are indicative.
"""
from frontage import *

BAYS=[(-570.65,-559.5,'生活服务','service'),(-559.25,-550.7,'图文服务','print'),
      (-550.45,-539.4,'营业厅','phone'),(-539.1,-525.85,'社会主义核心价值观教育体验馆','gallery'),
      (-525.6,-513.4,'饮品','drinks'),(-513.2,-504.7,'便利店','market'),
      (-504.45,-493.0,'生活服务','books')]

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
    x=u-w*.258
    f.block(x,v,.92,.055,.077,.256,'484645')
    f.block(x,v,1.074,.336,.089,.232,'292e33')
    f.block(x,v+.049,1.095,.287,.026,.182,'617783')
    f.block(u+.1,v+.116,.932,.11,.153,.191,'dfd9bf')

def bottles(f,u,v,z,w,n,rng):
    for k in range(n):
        col=rng.choice(['b96b47','a8bf72','4c9365','975f40','dec8a0','ceac3f','df945a'])
        a=u+(k-(n-1)*.5)*w/n
        h=rng.uniform(.114,.218)
        f.block(a,v,z,.089,.091,h,col)
        f.block(a,v,z+h,.064,.077,.039,'eee5cc')
        f.block(a,v+.048,z+.034,.073,.012,.052,'f4ce86')

def gallery(f,w):
    # The red bay and screen belong to a public exhibition space.
    f.block(0,-2.548,.081,w-.36,.155,2.589,'ae342c')
    f.block(0,-2.397,.144,7.008,.24,2.504,'ecded2')
    f.block(0,-2.212,.186,6.731,.173,2.44,'bc4236')
    f.block(.083,-2.041,.64,3.917,.074,1.817,'913432')
    f.block(0,-1.97,.703,3.772,.083,1.639,'343338')
    f.block(0,-1.907,.748,3.644,.051,1.546,'4a484b')
    f.block(0,-1.803,.087,5.775,.48,.244,'b44537',True)
    for s in (-1,1):
        f.block(s*2.773,-2.047,.227,.256,.133,2.18,'e6bb69')
        for j in range(4):
            f.block(s*2.33,-2.073,.702+j*.31,.383,.051,.172,'db8367')
        f.block(s*4.886,-1.93,.116,3.083,.462,2.5,'92312f')
        f.info(s*4.866,-1.653,.676,1.571,1.17,'c85948','e5d4b4')
        f.block(s*3.918,.071,.131,.144,.19,2.142,'484348',True)
        f.block(s*3.987,.125,1.28,3.7,.048,.061,'9c4e45')
        f.glow(s*4.094,-.956,2.198,1.59,.21,.051)
        f.grille(s*5.998,.109,.155,.733,1.999,'928779')
    f.block(0,-1.42,.116,6.822,.644,.114,'dad1c2',True)
    for i in range(3):f.block(0,-1.657+i*.192,.215,6.78,.023,.018,'b5ad99')
    f.door(0,.076,.092,4.07,2.13,True,'846b59')
    f.glow(2.47,.788,2.418,3.58,.023,.044)
    f.rod((-3.226,.754,2.674),(-3.226,.828,2.674),.187,'d9a757',16)
    f.block(0,.883,.105,w*.66,.117,.023,'9b8b6e')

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

def drinks(f,w,rng):
    window(f,-w*.5+.158,w*.5-.177,.934)
    register(f,0,-.512,w-.824,'655146')
    f.poster(0,-1.49,1.52,w-.96,.801,'display','fff1d6',1.65)
    for j in range(3):
        x=(j-1)*w*.276
        f.glow(x,-1.01,2.19,1.384,.22,.049)
        f.block(x,-.653,.942,.088,.17,.221,'bbbcb2')
        bottles(f,x+.747,-.387,.958,1.659,10,rng)
        for dx in (-1.,-.716):
            for stack in range(3):
                f.block(x+dx,-.48,.945+stack*.118,.207,.214,.105,'ebe3cf')
        f.block(x-.248,-1.766,.914,.647,.39,.542,'b8b6af')
        f.block(x-.248,-1.537,.979,.511,.079,.367,'564c40')
    for x in [-4.6,-1.84,2.3,4.21]:
        f.rod((x,-.354,2.569),(x,-.354,1.913),.013,'393f40')
        f.block(x,-.354,1.897,.211,.211,.146,'473f36')
        f.glow(x,-.354,1.891,.192,.193,.044)

def grocery(f,w,rng):
    f.door(0,.106,.086,2.27,2.082,True)
    for s in (-1,1):
        u=s*(w*.5+1.11)*.5
        a,b=sorted([1.222*s,(w*.5-.162)*s])
        window(f,a,b,.379)
        shelf(f,u,-1.67,.153,b-a-.123,rng,1.891)
        shelf(f,u,-.263,.482,b-a-.25,rng,.893)
        for row in range(2):
            bottles(f,u,.051,.487+.305*row,b-a-.387,11,rng)
        f.info(u+.5*s,.256,1.221,.422,.595,'d95736','e5d39b')
    f.block(0,-2.577,.102,w*.437,.174,1.949,'92755a')
    f.poster(0,-2.468,.191,w*.427,1.76,'counter','ffffff',1.1)
    for j in range(3):
        f.glow((j-1)*.86,-.673,2.339,.53,.06,.06,False)


def service(f,w,kind,rng):
    f.door(0.,.062,.086,2.561,2.124,True,'646466')
    for s in [-1,1]:
        a,b=sorted([s*1.334,s*(w*.5-.121)])
        u=(a+b)/2
        window(f,a,b,.463)
        if kind=='books':
            shelf(f,u,-1.486,.153,b-a-.132,rng,1.749)
            for k in range(14):
                a0=u+(k-6.5)*(b-a-.483)/14
                f.block(a0,-.46,.517,.122,.268,rng.uniform(.239,.422),rng.choice(['978460','ab4936','bcbdc9','416576','238483']))
        elif kind=='phone':
            f.block(u,-1.84,.104,b-a,.37,2.101,'b4c5c9')
            f.block(u,-1.64,1.77,b-a-.19,.075,.241,'397c9f')
            for k in range(3):
                sx=u+(k-1)*.859
                f.block(sx,-1.63,.468,.74,.148,1.233,'44556c')
                f.block(sx,-1.51,.549,.671,.149,1.106,rng.choice(['85b6bd','cccfd9','468d9e']))
                f.glow(sx,-1.41,1.49,.466,.06,.04,False)
        else:
            f.poster(u,-2.42,.331,b-a-.24,1.844,'west_louvre','9aa39a',1.23)
        register(f,u,-.661,b-a-.318,'71725c' if kind=='books' else '5b787d')
        f.info(u,.261,.993,.479,.717,'768e90')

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

def west(m,trim):
    prepare()
    colors={'gallery':'63323d','phone':'384959','print':'425359','drinks':'3b454a',
            'market':'4b4850','books':'504642','service':'485050'}
    rng=random.Random(3261)
    for x,X,t,kind in BAYS:
        w=X-x
        f=Front(m,trim,(x+X)*.5,-418.71,SOUTH,.195)
        shell(f,w,t,colors[kind],kind not in ['service','phone'])
        if kind=='gallery':gallery(f,w)
        elif kind=='market':grocery(f,w,rng)
        elif kind=='drinks':drinks(f,w,rng)
        elif kind=='print':print_room(f,w)
        else:service(f,w,kind,rng)
    # Keep the red entry apron clear of street clutter.
    for x in (-561.07,-546.26,-517.13,-503.26):
        f=Front(m,trim,x,-416.63,SOUTH,.197)
        for angle in (-1,1):
            for u in (-.278,.278):
                f.rod((u,angle*.282,.031),(u,0.,.977),.027,'c1c7c8')
        f.info(0.,.13,.176,.543,.792,'765d45')
        f.block(0,0.,.864,.654,.526,.071,'997755')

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
    m=Mesh('13 西区街景','西七校园卡服务点')
    d=Mesh(TRIM_LAYER,'西七 · 服务橱窗')
    campus_card(Front(m,d,-705.28,-430.63,WEST,.164),10.815,False)
    sc.finish(m);sc.finish(d)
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
    for x,y,X,Y in [(298.2,-326.2,325.76,-317.05),(-8.7,-345.44,.1,-327.12),
                    (-710.68,-437.,-704.26,-423.06)]:
        paved(rect(x,y,X,Y));reserve(rect(x,y,X,Y))
    sc.finish(m);sc.finish(d)
    sc.poi('东一驿站',317.61,-325.17,1.68,31.,.21,.139,'生活东区','菜鸟驿站 东一文印室 快递')
    sc.poi('东十校园卡服务点',-2.44,-338.31,1.61,28.,-1.49,.208,'生活东区','校园卡管理中心 自助服务')
    sc.poi('西六打印店',-655.24,-393.24,1.74,28.,3.131,.11,'生活西区','西六文印 西六栋 打印店')
    sc.poi('阿里之门',-631.695,-393.24,1.704,34.,3.137,.126,'生活西区','西六超市 西区便利店')
    sc.poi('西七校园卡服务点',-705.35,-430.98,1.58,29.,-1.56,.21,'生活西区','校园卡管理中心 西七栋')
