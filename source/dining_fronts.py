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
    p=Front(m,d,-32.04,-345.54,EAST,.622)
    # Two side screens, an open centre and a recessed serving room. Keep
    # fixtures on the inner side of the jambs, off the three entrance treads.
    for s in (-1,1):
        p.block(s*1.66,.234,.018,.117,.556,2.936,'78675d',True)
        p.block(s*1.70,.504,.013,.052,.023,2.897,'ffdfb2')
        p.block(s*3.09,.064,1.066,2.82,.044,.042,'a79973')
        p.pane(s*1.53,-.496,.037,1.04,2.741,False)
        p.block(s*1.53,-.495,.086,.053,1.17,.087,'514f48')
        p.block(s*1.53,-.994,.081,.067,.069,2.725,'444548')
        p.rod((s*1.43,-.948,.503),(s*1.43,-.948,1.86),.021,'c6b08d',12)
        p.fixture(s*2.42,-1.446,3.927,True)
        for j in range(2):
            x=s*(2.29+1.337*j)
            p.block(x,-3.671,.011,1.12,.698,.757,'9e7956',True)
            p.block(x,-3.671,.769,1.18,.742,.053,'d6c2ab',mat='ceramic')
    p.block(0,.208,2.765,3.394,.631,.17,'7c6855')
    p.block(0,.515,2.76,3.43,.03,.044,'ffeed7')
    p.block(0,-5.442,.027,7.82,.752,.963,'b78d65',True)
    for i in range(5):
        p.poster(-3.04+i*1.52,-5.839,1.557,1.393,.724,'display','efded1',.233,i*.17)
    p.slab(0.,-.881,.014,2.55,1.243,'777a75',.012)
    p.letters('东二一楼食堂 ②号门',0,.89,3.19,5.13,.464,'fff4da')
    # Place handles against the actual upper doors, clear of the landing.
    import east_flight as flight
    for s in (flight.TOTAL+.38,flight.TOTAL+1.67,flight.END-.38):
        x,y=flight.xy(s,flight.SPEC['wallRadius']-flight.R-2.93)
        d.pole(x,y,flight.TOP+1.04,.033,.883,'d7dace',12)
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

def create(sc):
    prepare()
    import west_dining
    from west_faculty import fourth
    east_one(sc);east_two(sc);west_dining.create(sc);west_four(sc);fourth(sc)
