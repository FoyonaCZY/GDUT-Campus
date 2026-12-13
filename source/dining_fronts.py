"""Details specific to the four dining halls, not an interchangeable door."""
from frontage import *

def panel(f,x,y,z,w,h,c,ink):
    f.block(x,y,z,w,.053,h,c)
    f.block(x,y+.033,z+h*.779,w*.876,.04,.114,ink)
    for j in range(4):
        f.block(x-w*.09*(j%2),y+.041,z+h*(.19+j*.125),w*(.837-.141*(j%2)),.036,.03,'cdc4b2')

def trestle(f,x,y,width=.866):
    f.m.box(*f.p(x,y),f.h+.12,width,.471,.73,'83735e',angle=f.angle)
    for a in [-1,1]:
        for b in [-1,1]:
            u=x+a*(width*.5-.06)
            f.rod((u,y+b*.385,.037),(u,y,1.113),.027,'72654f')
    panel(f,x,y+.299,.171,width,1.,'a23c34','edc668')

def east_one(sc):
    m=Mesh('06 生活东区配套','东一 · 转角雨棚与正门')
    d=Mesh(TRIM_LAYER,'东一 · 门贴与候餐区')
    p=Front(m,d,208.48,-515.43,SOUTH,.616)
    for s in [-1,1]:
        panel(p,s*2.946,.034,.987,.614,.964,'71a0a7','e0d6be')
        p.glow(s*2.861,1.06,3.812,1.342,.137,.044)
        p.fixture(s*2.397,1.41,3.49,True)
        for u in [4.13,4.33,4.53]:p.block(s*u,.234,2.89,.079,.148,.349,'8f3b30')
    # Contrasting horizontal shadow reveals in the double-height return.
    p=Front(m,d,164.16,-532.69,SOUTH,5.36)
    p.lintel(0,.029,-.464,12.76,.506,'92422f','东一食堂','f2d397',.399)
    p.glow(0,.105,-.504,11.64,.08,.043)
    for u in (-5.2,1.884):p.fixture(u,.069,-1.107,True)
    # Glazed return, display case and short entrance mat beside the doors.
    a=Front(m,d,164.12,-535.21,SOUTH,.155)
    for u in [-3.877,3.877]:a.info(u,.083,.883,.574,.861,'853930')
    trestle(a,-2.87,1.217)
    a.slab(0.,1.263,.063,5.58,1.483,'717776',.033)
    for u in (-3.98,-1.327,1.33,3.981):
        a.block(u,1.32,4.637,.413,.412,.083,'737576')
        a.glow(u,1.32,4.593,.321,.322,.054)
    sc.finish(m);sc.finish(d)

def east_two(sc):
    m=Mesh('06 生活东区配套','东二 · 玻璃门与弧廊')
    d=Mesh(TRIM_LAYER,'东二 · 门框与灯箱')
    p=Front(m,d,-31.32,-345.54,EAST,.185)
    # Several food counters are visible under the outer balcony. Signs use
    # colour strips in bays where the tenant wording is not established.
    for u in (-3.61,-1.77,.01,1.81,3.61):
        p.block(u,.182,3.071,1.703,.129,.301,'3d7674' if u<.1 else 'ad553a')
        p.glow(u,.273,3.114,1.39,.041,.036,False)
        for i in (-.504,-.22,.182,.362):
            p.block(u+i,.269,3.209,.108,.044,.076,'f4f6df')
    for u in (-4.41,4.336):
        p.grille(u,.084,.046,.581,2.748,'78888b',True)
        p.fixture(u*.536,1.346,3.173,False)
    for u in (-2.23,2.29):panel(p,u,.15,.959,.534,.822,'438c8c','ded7b2')
    p.slab(0.,.856,.047,4.877,1.162,'6d7672',.053)
    trestle(p,-3.38,1.34,.716)
    for y in (-357.99,-356.32,-354.61):
        d.box(-32.15,y,6.33,.068,.087,.883,'d7dace')
    sc.finish(m);sc.finish(d)

def west_four(sc):
    # Photo 082. Cream face, pale cut letters, glass transom and the laminated
    # turquoise posters beside a narrow, dark central doorway.
    m=Mesh('06 生活西区配套','西四 · 前厅与等候处')
    d=Mesh(TRIM_LAYER,'西四 · 门窗和陈列')
    p=Front(m,d,-943.25,-341.416,SOUTH,.157)
    for u in (-2.278,2.278):
        panel(p,u,.049,1.164,.563,.871,'57a9b4','d4e7db')
        p.fixture(u,1.004,3.526,False)
    p.block(0,.313,.023,3.59,.982,.053,'67716b')
    p.block(0,.119,2.616,5.87,.094,.067,'1e2d30')
    p.block(0,.067,3.366,6.43,.093,.816,'e3d8c4')
    p.letters('廣工西四食堂',0,.149,3.425,3.963,.703,'f4f5e9',True)
    p.glow(0.,.656,4.155,4.16,.151,.048,False)
    for k in range(3):
        for j in range(2):
            x=2.423+j*.418;z=.041+k*.319
            p.block(x,.127,z,.399,.369,.315,'8c372d',True)
            for jj in (0.,.105,.21):
                p.block(x,.326,z+.012+jj,.378,.047,.051,'b64034')
                for l in (-.116,0,.116):p.block(x+l,.323,z+.061,.052,.037,.143,'673430')
    trestle(p,-1.643,.63,.73)
    sc.finish(m);sc.finish(d)

def west_three(sc):
    m=Mesh('06 生活西区配套','西三 · 玻璃厅与西北转角')
    d=Mesh(TRIM_LAYER,'西三 · 外廊、漏花墙与点餐窗')
    # Low covered sitting area with timber battens, a narrow green sunshade
    # and clusters of warm lights in the footage at the dining-hall corner.
    f=Front(m,d,-564.23,-389.92,NORTH,.202)
    f.block(0,.164,.153,7.933,.222,3.686,'484339',True)
    f.poster(0,.292,.36,7.731,3.111,'west_canteen','e1ccad',.62)
    for x in seq(-3.763,3.76,6):
        f.block(x,.351,.289,.072,.106,3.19,'393f3d')
    f.block(0,.41,2.383,7.78,.127,.074,'4d514c')
    f.block(0,.656,3.435,8.56,.203,.708,'4b3a30',True)
    f.letters('麦当劳',0,.788,3.499,2.15,.538,'f4d6a6',True)
    f.poster(-2.614,.481,.957,1.726,1.188,'display','f9e7ce',.516)
    f.door(.522,.551,.09,2.312,2.266,False,'544a42')
    f.block(-3.171,1.031,.136,1.69,.733,.807,'6e523b',True)
    for i in range(3):f.glow(-3.171,1.392,.446+i*.155,1.398,.051,.042)
    for u in (-3.11,2.63):f.fixture(u,1.87,3.032,True)
    place=Front(m,d,-569.832,-381.234,WEST,.157)
    place.canopy(0.,1.82,3.57,8.677,3.97,'6d9151',True)
    for i in range(4):
        u=-3.198+i*2.132
        for s in (-1,1):
            place.block(u+s*.713,2.31,.403,.478,.663,.076,'987555',True)
            place.block(u+s*.732,2.31,.117,.104,.157,.311,'665845')
        place.block(u,2.36,.751,.686,.678,.056,'77563d',True)
        place.block(u,2.36,.102,.128,.123,.681,'605851')
    for u in seq(-4.09,4.09,13):
        place.rod((u,3.622,3.531),(u,3.622,3.204),.012,'5d6654')
        place.glow(u,3.622,3.112,.081,.079,.112)
    for v in (-4.126,4.126):place.block(v,3.521,.14,.106,.119,3.51,'c4d0b1',True)
    # Perforated screen and planter in front of the window wall.
    for u in (-559.46,-552.45):
        for i in range(8):
            for j in range(11):
                x=u+(i-3.5)*.166+(.077 if j%2 else 0.)
                d.box(x,-391.292,.413+j*.241,.121,.186,.181,'925645' if i%3 else 'a76f54')
        m.box(u,-391.293,.175,1.557,.317,.226,'b4a180')
        m.box(u,-391.293,3.017,1.557,.316,.114,'b4a180')
    for sx in (-524.71,-505.3):
        p=Front(m,d,sx,-390.737,NORTH,.191)
        for dx in (-1.916,1.913):p.info(dx,.052,1.154,.497,.785,'65878a')
        p.block(0,.614,.034,3.642,1.121,.041,'62695e')
    z=Front(m,d,-570.63,-363.45,WEST,.154)
    for u in [-3.601,3.601]:z.info(u,.122,.938,.571,.861,'ae4e63')
    for u in (-2.33,1.31):z.fixture(u,1.19,3.544)
    sc.finish(m);sc.finish(d)
    sc.poi('西三 · 麦当劳',-565.6,-391.14,2.54,28.,3.06,.233,'生活西区','麦当劳 西三饭堂 西区转角')

def create(sc):
    prepare()
    east_one(sc);east_two(sc);west_three(sc);west_four(sc)
