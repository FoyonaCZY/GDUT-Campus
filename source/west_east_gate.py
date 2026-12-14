"""West district east gate. Local +u points south, +v into the district.

The survey view looks out towards Guoyi East Road. Ratios follow the window
and the tent in the photograph. Dimensions and the street side are estimates.
"""
from math import sin, cos, pi
from frontage import Front, WEST, EAST, seq, rect, reserve

DIVIDER = -.64
JAMB = -2.96
POST = 4.17
INK = '343839'
ZINC = 'a2abad'

def tiles(f, a, b, v, bottom, top, colour):
    # Align the joints across interrupted panels at the sliding window.
    f.d.wall(f.p(b,v),f.p(a,v),f.h+bottom,top-bottom,colour,'entry_plaster',
             -(b-a)/1.17,(top-bottom)/2.34,b/1.17,-top/2.34)

def kiosk(f):
    a,b=JAMB-4.22,JAMB
    u=(a+b)/2
    left,right=u-1.19,u+1.19
    # The booth is a small open volume with a glazed front, not a printed
    # facade. The solid sill prevents crossing through the glass.
    f.block(u,-1.742,.02,4.237,3.586,.126,'767577',True)
    for x in (a+.082,b-.082):
        f.block(x,-1.753,.133,.161,3.501,2.765,'a6a8a7',True)
        f.block(x,-1.739,.017,.178,3.532,.593,'393839')
    f.block(u,-3.381,.13,b-a,.178,2.831,'bebfba',True)
    f.block(u,0,.046,b-a,.188,.991,'b5b5b0',True)
    f.block(u,0,2.192,b-a,.188,.782,'c6c3be',True)
    for l,r in ((a,left),(right,b)):
        f.block((l+r)/2,0,1.037,r-l,.188,1.155,'b8b7ae',True)
        tiles(f,l,r,.102,1.037,2.192,'dadcdf')
    tiles(f,a,b,.102,.029,.601,'464649')
    tiles(f,a,b,.102,.601,1.037,'dddfe2')
    tiles(f,a,b,.102,2.192,2.953,'daddde')
    f.block(u,.121,.579,b-a,.036,.027,'373839')
    f.block(u,.139,.952,2.565,.298,.082,'646866',mat='extrusion')
    f.block(u,.286,.976,2.576,.021,.027,'a9aaa1')
    for j in range(4):
        x=left+(j+.5)*.595
        v=.046+.037*(j%2)
        f.pane(x,v,1.047,.576,1.126,False)
        for z in (1.04,2.137):
            f.block(x,v,z,.587,.065,.048,ZINC,mat='extrusion')
    for j in range(5):
        x=left+j*.595
        f.block(x,.074,1.026,.047,.117,1.177,'c3cecb',mat='extrusion')
        f.block(x+.019,.136,1.026,.009,.007,1.177,'545956')
    for s in (-1,1):
        f.block(u+s*.56,.143,1.397,.014,.041,.147,'656764')
        f.block(u+s*1.206,.125,1.043,.036,.081,1.174,'626869')
    f.block(u,.104,2.191,2.502,.173,.133,'45484b',mat='extrusion')
    for k in range(38):
        f.block(u-1.194+k*.064,.195,2.209,.018,.022,.102,'9b9f9e')
    # Counter, task screens, chair, file rack and glazed return door.
    f.block(u,-.463,.168,2.171,.478,.694,'87928d')
    f.block(u,-.494,.855,2.324,.736,.046,'d1d5cc')
    for x in (u-.761,u+.295):
        f.block(x,-.584,.892,.062,.09,.258,INK)
        f.block(x,-.588,1.11,.486,.064,.317,'303538')
        f.block(x,-.55,1.143,.453,.008,.259,'516b77',mat='收银屏')
    f.block(u+.816,-1.032,.549,.449,.41,.068,'363a40')
    f.block(u+.816,-1.246,.573,.451,.061,.493,'444647')
    for z in (.22,.66,1.1,1.54,1.98):
        f.block(a+.423,-1.92,z,.592,1.952,.041,'adb3ab')
    for j in range(7):
        f.block(a+.425,-1.331-j*.15,1.142,.478,.115,.316,'6c8993' if j%3 else 'd2b99a')
    f.block(u+.695,-3.251,.163,.942,.077,2.229,'596668')
    f.block(u+.681,-3.201,.995,.771,.016,1.22,'426671')
    f.block(u-.682,-3.255,1.077,1.29,.038,.956,'dae2e0')
    for dx in (-.898,.639):
        f.glow(u+dx,-1.45,2.756,.119,1.707,.054,False)
    f.fixture(u,-1.304,2.378,False)
    f.fixture(u-.611,-.804,1.958,False)
    f.glow(u,-3.123,2.582,2.083,.101,.081,False)
    f.block(b-.386,.155,1.144,.351,.094,.19,'957035')
    for j in range(4):f.block(b-.385,.207,1.181+j*.031,.297,.007,.009,'373838')
    # Overhanging slab with the dark fascia, pale soffit and exposed conduit.
    f.block(u+.159,-1.52,2.845,5.379,4.282,.169,'d1d4d1',True)
    f.block(u+.159,-1.52,3.011,5.415,4.317,.352,'403933',True)
    f.block(u+.159,-1.52,3.341,5.443,4.326,.037,'575453')
    f.glow(b+.211,.189,2.796,.394,.143,.04,False)
    f.fixture(b+.15,.89,2.328,False)
    for h in (2.246,2.595):
        f.block(b-.197,.166,h,.19,.083,.099,'5c6461')
    cable=[(b-.293,.23,2.331),(b-.38,.235,2.507),(b-.367,.301,2.75),
           (b-.354,.68,2.997),(b-.226,.68,3.193),(b+.152,.68,3.243),(b+.681,.68,3.141)]
    for p,q in zip(cable,cable[1:]):f.rod(p,q,.014,'393834')
    # Street-facing identification is confined to the booth itself.
    outside=Front(f.m,f.d,*f.p(u,-3.51),EAST,f.h)
    outside.block(0,.029,1.034,2.801,.074,1.284,'344747')
    outside.poster(0,.084,1.067,2.746,1.202,'glazing','87a6b1',.361)
    for x in (-1.39,-.475,.475,1.39):outside.block(x,.097,1.038,.043,.058,1.292,'a0a8a3')
    outside.letters('生活西区',0.,.129,2.444,1.614,.271,'594f43',True)
    outside.letters('西区东门',1.761,.104,1.581,.49,.149,'52453d')

def shelter(f):
    # Narrow peaked blue canopy. Pitch, short valance and the visible
    # folding truss are separate from the flat concrete roof.
    cx,cy=-1.739,-.782
    r=1.197
    peak=2.857
    def p(x,y,h):return f.point(cx+x,cy+y,h)
    for k in range(4):
        c,s=cos(k*pi/2),sin(k*pi/2)
        def pt(q,d,z):
            return p(r*d*(q*c-s),r*d*(q*s+c),z)
        def cloth(q,t):
            return pt(q,t,2.214+(peak-2.214)*(1-t)**1.42-.041*(1-q*q)*t)
        for j in range(8):
            a,b=-1+j*.25,-.75+j*.25
            for n,m in ((.018,.33),(.33,.698),(.698,1.)):
                f.d.face([cloth(a,m),cloth(b,m),cloth(b,n),cloth(a,n)],
                         ('284582','304983','213b76','334e88')[k],'fabric')
            f.d.face([cloth(a,1.),cloth(b,1.),pt(b,1.,1.954),pt(a,1.,1.954)],'203771','fabric')
        f.d.rod(pt(-1,1,1.951),pt(1,1,1.951),.009,'93abca',6)
        f.d.rod(pt(-1,1,2.22),p(0,0,peak),.011,'6f86bb',5)
        for u in (-.921,-.461,0,.461):
            for z,h in ((1.872,2.152),(2.152,1.872)):
                f.d.rod(pt(u,.951,z),pt(u+.461,.951,h),.012,ZINC,5)
    f.rod((cx,cy,2.213),(cx,cy,peak+.023),.019,'909997',8)
    # The north canopy legs hug the wall, the other pair flank the divider.
    for x in (JAMB+.051,cx+1.135):
        for y in (cy+1.194,cy-1.194):
            f.block(x,y,0,.035,.036,2.168,'b4bbbb',True)
            f.block(x,y,.047,.043,.047,.997,'788286')
            f.block(x,y,.023,.176,.132,.027,'515352')
            f.block(x,y,1.816,.054,.062,.094,'858a87')
    f.letters('物业管理',cx,cy+r+.018,2.024,.863,.103,'ced4dd')
    f.block(cx,cy+r+.014,1.985,1.368,.009,.008,'93a5bd')
    f.glow(cx,cy,2.132,.736,.064,.032,False)

def fences(f):
    # Separate square-tiled end post, black pickets and folded links on wheels.
    f.block(POST,-.393,0,.503,.561,2.712,'7b7771',True)
    tiles(f,POST-.254,POST+.254,-.106,0,2.717,'978e8d')
    f.block(POST,-.389,2.711,.53,.604,.047,'4f4945')
    for a,b in ((POST+.25,14.57),(JAMB-11.72,JAMB-4.224)):
        for z in (.209,1.116,2.153,2.277):
            f.block((a+b)*.5,-.389,z,b-a,.052,.046,INK)
        f.block((a+b)*.5,-.395,.025,b-a,.113,.195,'494847',True)
        for u in seq(a,b,round((b-a)/2.168)):
            f.block(u,-.39,.184,.094,.115,2.142,'292d2c',True)
        for u in seq(a,b,round((b-a)/.134)):
            f.block(u,-.389,.19,.019,.022,2.136,'202325')
    for i in range(10):
        u=POST+.374+i*.098
        f.block(u,.186,.146,.042,.315,1.167,'757877',mat='extrusion')
        for sign in (-1,1):
            f.rod((u,.353,.747+.479*sign),(u+.196,.353,.747-.479*sign),.018,'989a95')
        f.rod((u,.056,.112),(u,.241,.112),.082,'202226',10)
    f.block(POST+.371,.176,.083,.258,.382,1.326,'424346',True)
    f.fixture(POST+.369,.712,.913,True)
    for k in range(24):
        a=k*pi/12
        f.block(POST+.373+.1*cos(a),.374,.877+.1*sin(a),.018,.018,.022,'f74452',mat='暖红墙')
    # Three crowd-control barriers run along the road. The tubes carry
    # their own collision, leaving two independent walkable gaps.
    for i in range(3):
        v=1.879-i*1.924
        u=DIVIDER+.024*sin(i*4.12)
        for h in (.161,1.048):
            f.m.rod(f.point(u,v,h),f.point(u,v-1.91,h),.019,'bec3bf',9)
        for j in range(14):
            y=v-.036-j*.142
            f.m.rod(f.point(u,y,.161),f.point(u,y,1.049),.013,'b5bab6',6)
        for y in (v-.062,v-1.85):
            f.rod((u,y,.022),(u,y,1.036),.023,'949d97',8)
            for s in (-1,1):
                f.rod((u+s*.28,y,.018),(u,y,.166),.018,'737976')
                f.block(u+s*.261,y,.006,.096,.056,.025,INK)
        if i==0:
            f.block(u-.038,v-.881,.264,.011,.609,.569,'788d96')
            f.block(u-.046,v-.881,.304,.01,.561,.428,'99a8ae')

def build(m,d,x,y):
    f=Front(m,d,x,y,WEST,.061)
    reserve(rect(x-6.8,y-11.97,x+4.75,y+11.97))
    kiosk(f);shelter(f);fences(f)
    return Front(m,d,x,y,EAST,.061)

def street_scene(sc,x,y):
    """Temporary carts across the public road. They have their own visual mesh."""
    from geometry import Mesh
    from layout import tree
    from frontage import TRIM_LAYER
    d=Mesh(TRIM_LAYER,'西区东门外 · 流动摊车与灯箱')
    m=Mesh('08 道路桥梁','西区东门外 · 路灯与树池')
    f=Front(m,d,x,y,WEST,.066)
    # The two lamp arms bend in towards the lane. Keep light sources high
    # enough that they illuminate the sidewalk without washing out the booth.
    for u,v,s,h in ((-5.718,-11.76,1,6.631),(6.095,-7.667,-1,5.735)):
        m.pole(*f.p(u,v),.099,.076,h,'b1afa6',12,.048)
        m.pole(*f.p(u,v),.101,.135,.442,'686a67',12)
        f.rod((u,v,h-.563),(u+s*.411,v,h-.051),.031,'c9c6b8')
        f.rod((u+s*.411,v,h-.051),(u+s*.975,v,h+.086),.031,'c9c6b8')
        f.block(u+s*.944,v,h+.027,.536,.221,.076,'9a9a91')
        f.block(u+s*.944,v,h+.002,.448,.187,.034,'ffdfbd',mat='west_lamp')
        f.fixture(u+s*.944,v,h-.177,True)
    # Keep the walking and cycling line completely clear.
    for u,v,size in ((-6.211,3.46,.787),(6.156,3.447,.889),
                     (6.875,-3.224,.751),(-7.14,-8.218,.73)):
        a,b=f.p(u,v)
        tree(a,b,'broad',size,.153)
        m.box(a,b,.094,1.079,1.052,.063,'75624a')
        for s in (-1,1):
            d.box(a+s*.546,b,.147,.079,1.163,.061,'928578')
            d.box(a,b+s*.546,.147,1.014,.079,.061,'928578')
    # The green canvas peeking out beyond the stone pier belongs to a stall.
    # Its outer edge remains to the side of the zebra crossing.
    for j in range(12):
        a=j*pi/6
        b=a+pi/6
        d.face([f.point(5.076,-6.477,2.846),
                f.point(5.076+1.391*cos(a),-6.477+1.391*sin(a),2.224),
                f.point(5.076+1.391*cos(b),-6.477+1.391*sin(b),2.224)],'31864a','fabric')
        f.rod((5.076,-6.477,2.806),(5.076+1.39*cos(a),-6.477+1.39*sin(a),2.213),.016,'547257')
    f.block(5.076,-6.477,.021,.05,.05,2.787,'b9bdb0')
    f.block(5.076,-6.182,.331,1.586,.676,.632,'467459')
    f.block(5.076,-6.182,.968,1.663,.721,.069,'acacab')
    f.block(5.076,-5.901,1.458,1.377,.089,.33,'82c7b6',mat='西七灯片')
    f.glow(5.05,-6.019,1.904,1.528,.125,.072,False)
    f.fixture(4.653,-5.679,1.784,False)
    m.pole(*f.p(2.26,-29.549),.072,.102,11.159,'b1b2aa',12,.059)
    f.rod((2.26,-29.549,9.874),(1.336,-29.549,11.309),.052,ZINC)
    f.block(1.094,-29.549,11.265,.619,.276,.14,'f9e0ab',mat='west_lamp')
    f.fixture(1.174,-29.45,10.981,True)
    # A changing mix of folded counters, illuminated edges and metal wheels.
    # The positions follow the far pavement, beyond the road and its crossing.
    palette=('493f33','324e68','865349','476455','806341','863c42')
    for j,u in enumerate((-4.2,-.93,2.8,6.1,9.87,12.6)):
        v=-30.036+.202*u+.467*sin(4.73*j)
        w=(2.06,2.55,2.34,2.19,2.177,2.49)[j]
        f.block(u,v,.36,w,.912,.626,palette[j])
        f.block(u,v,.982,w+.077,.982,.067,'a2aaa5',mat='extrusion')
        for s in (-1,1):
            for t in (-1,1):
                a=u+s*(w/2-.133)
                f.block(a,v+t*.39,1.02,.041,.042,1.126,'838d8f',mat='extrusion')
                f.rod((a,v+t*.35,.251),(a,v+t*.432,.251),.217,'2e2d30',12)
                f.rod((a,v+t*.435,.251),(a,v+t*.448,.251),.104,'84898c',10)
        f.block(u,v,2.168,w+.181,1.331,.102,palette[j])
        f.block(u,v-.342,1.066,w-.167,.053,.69,'9c9d95',mat='冰柜柜面')
        for s in (-1,1):
            f.block(u+s*w*.452,v+.51,1.027,.032,.045,.847,'e0e3e1',mat='west_strip')
        if j in (1,2,4):
            f.block(u,v+.469,.518,w-.093,.047,.302,'65b6e2' if j==1 else 'ce795a',mat='青色灯箱' if j==1 else '暖红墙')
            for k in range(4):
                f.block(u+(k-1.5)*.262,v+.504,.57,.132,.013,.128,'fff6ae')
        if j%2:
            f.block(u-.592,v,2.239,.858,.094,.288,'e9dab4',mat='西七灯片')
        f.block(u,v+.579,1.889,w+.124,.117,.325,palette[j])
        f.block(u,v+.647,1.913,w+.033,.019,.266,'d6e7e6' if j%2 else 'ffdbc0',
                mat='西七灯片' if j%2 else '黄檐招牌')
        for i in range(7):
            f.block(u+(i-3)*w/8,v+.666,1.97,.087+.063*((i+j)%3),.019,.051+.051*(i%3),palette[j])
        f.glow(u,v+.55,1.858,w,.073,.068,j%2==0)
        for i in range(5):
            d.pole(*f.p(u+(.34*i-.69),v+.176),1.12,.092,.142+.091*cos(i+j),'bcb4a3',9)
        f.fixture(u,v+.756,1.693,j%2==0)
    sc.finish(m);sc.finish(d)
