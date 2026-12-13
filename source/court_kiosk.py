"""Coffee kiosk and the recessed light trough at the west side of the court."""
from frontage import Front,EAST,seq,sin,cos,pi

def screen(f):
    # A flexible strip is bent at two heights and has a reflective return.
    # The entrance still has one continuous sheet for collision.
    f.block(0,.239,2.191,1.966,.134,.093,'959793',mat='extrusion')
    for i in range(10):
        u=-.864+.192*i
        for j in (-1,1):f.block(u+.061*j,.311,2.195,.013,.021,.052,'505754')
        sides=[]
        for z,a in ((2.196,0.),(1.122,.027),(.173,.101)):
            wave=a*sin(i*4.17+z*.619)
            shift=.073*max(0.,1.-z)*cos(i*4.621)
            sides.append((f.point(u-.094+shift,.31+wave,z),f.point(u+.093+shift,.287+wave,z)))
        for top,bottom in zip(sides,sides[1:]):
            f.d.face([*top,*bottom[::-1]],'a3aba6','shop_glass')
            f.d.rod(top[1],bottom[1],.004,'adb4b0',5)
        f.block(u,.327,2.208,.164,.028,.021,'b2b9b7',mat='extrusion')
    for u in (-.932,.932):
        f.block(u,.227,.131,.038,.022,2.051,'a9b1b0',mat='extrusion')
        for h in (.389,1.994):
            f.block(u,.249,h,.091,.024,.042,'878985')
    f.block(.683,.365,1.214,.374,.014,.42,'e6e4dd')
    f.block(.683,.374,1.345,.286,.009,.054,'a96d58')
    for j in range(3):
        f.block(.671,.375,1.483+.036*j,.198+.037*(j%2),.006,.009,'616561')
    f.block(.047,.358,.919,.031,.009,.275,'8d5b49')

def takeaway(f):
    # Recessed shelves behind the window and an espresso machine on the left.
    import shop_fittings as fittings
    f.block(0,-1.29,.014,7.578,.174,3.309,'473d36',True)
    f.block(0,-.623,.036,7.578,1.656,.056,'716251',True)
    f.block(0,-.441,2.271,7.614,1.46,.136,'756955',True)
    for j in range(13):
        f.block(-3.394+.568*j,-1.198,.176,.032,.039,1.963,'584937')
    for u in (-2.183,.616,2.413):
        f.block(u,-1.096,1.591,1.392,.193,.044,'735a42')
        for i in range(8):
            x=u-.536+.164*i
            f.block(x,-1.081,1.639,.135,.127,.199+.047*cos(i*5.132),
                    ('755143','b69975','443836','b09670')[i%4],rotation=.087*sin(i))
            f.block(x,-1.011,1.72,.074,.018,.065,'d7c7a7')
    f.block(-.094,-.581,.067,5.728,.669,.854,'675644',True)
    f.block(-.094,-.572,.918,5.826,.773,.06,'b7ab94',True)
    for j in range(34):
        f.block(-2.761+.163*j,-.249,.095,.033,.047,.769,'7e674c')
    for x in (-2.484,-2.072,-.911,.101,.473):
        f.fit(fittings.tea,x,-.55,.984,scale=.82)
    f.fit(fittings.brewer,-1.436,-.646,.987,scale=.961)
    f.fit(fittings.payment,.929,-.549,.984,rotation=-.246)
    for i in range(3):
        x=1.972+.157*i
        for j in range(6-i):
            f.rod((x,-.588,.984+j*.029),(x,-.588,1.064+j*.029),.042,'e2d6c1',9)
    for x in (-2.148,1.791):
        f.glow(x,-.727,2.222,.086,.687,.041,False)
        f.fixture(x,-.374,2.073,True)
    for s in (-1,1):
        f.block(s*3.224,.044,.038,.261,.313,2.381,'37352f',True)
        f.block(s*3.018,.168,.063,.051,.087,2.232,'443d32',mat='extrusion')
        f.pane(s*2.019,.166,.073,2.153,2.202)
        f.pane(s*.463,.181,.078,.929,2.111)
        f.fit(fittings.door_pull,s*.065,.17,.763,scale=.9)
        f.block(s*2.023,.177,.06,2.134,.102,.061,'564b3e',mat='extrusion')
        # Short black return against the stone pilaster.
        f.block(s*3.474,.068,.145,.371,.162,2.252,'473f32')
    f.block(0,.194,2.282,6.197,.067,.086,'3a3634')
    f.block(0,.032,2.351,7.259,.556,1.019,'e7e5da',True)
    f.block(0,.36,2.329,2.236,.186,.38,'d6d9d3')
    f.letters('COFFEE',0.,.466,2.404,1.603,.245,'65645e',True)
    screen(f)

def patio(f):
    # Floor-standing yellow board, open A-frame, pots and umbrella stand.
    f.block(1.853,.518,.062,.216,.26,1.157,'dcae2b',True)
    f.block(1.852,.649,.516,.124,.015,.277,'c09632')
    for j in range(8):f.block(1.853,.656,.254+j*.098,.105,.012,.012,'805a21')
    for x in (-1.63,-1.011):
        f.rod((x,.564,.079),(x,.74,.998),.021,'544a3b')
        f.rod((x,1.104,.079),(x,.74,.998),.021,'544a3b')
    f.d.face([f.point(u,v,z) for u,v,z in
              ((-.997,1.089,.119),(-1.64,1.089,.119),(-1.64,.759,.946),(-.997,.759,.946))],
             'a7bbac','fabric')
    for dz in (.31,.553,.61,.677):
        f.block(-1.314,1.157-.396*dz,dz,.422,.021,.018,'596d5a')
    f.block(-1.306,1.043,.089,.66,.111,.04,'594f44')
    for u in (1.493,2.338):
        f.block(u,.51,.053,.289,.299,.367,'ede5d7',True,mat='ceramic')
        for j in range(5):
            a=j*2.38+u
            p=(u+.164*sin(a),.51+.113*cos(a),.756+.147*cos(j*1.7))
            f.rod((u,.51,.381),p,.008,'756348',5)
            for h in (-.137,.0):
                f.d.face([f.point(*p),f.point(p[0]+.197*sin(a+h),p[1]-.04,p[2]+h+.047),
                    f.point(p[0]+.125*sin(a+h),p[1]-.132,p[2]+.014)],'567845','fabric')
    for i,clr in enumerate(('7b2728','354554','918066','365c65','9f9f93')):
        u=-2.76+i*.126;v=.573+.102*cos(i*2.45)
        h=.847+.051*sin(i)
        f.rod((u,v,.12),(u-.04,v+.051,h-.087),.048,clr,8)
        f.rod((u-.04,v+.051,h-.087),(u-.074,v+.051,h+.083),.014,'4e4338')
    for j in range(3):f.block(-2.454,.798,.144+j*.146,.829,.038,.026,'393835')
    f.block(-2.454,.677,.077,.814,.373,.064,'42423e',True)

def vault(f):
    # Shallow rectangular tray with recessed luminous slots and repeated
    # quarter-circle brackets over the square colonnade.
    for s in (-1,1):
        f.block(1.974*s,17.532,3.167,3.294,35.104,.266,'e3dfce',True)
        f.glow(s*.298,17.532,3.226,.044,34.966,.057,False)
    f.block(0,17.532,3.411,1.02,35.104,.063,'d2d2dc',True)
    f.block(0,17.532,3.402,.609,35.071,.008,'c6d0ec',mat='冰柜柜面')
    for v in seq(1.242,34.314,14):
        for s in (-1,1):
            for offset in (1.363,2.637):
                f.block(s*offset,v,3.134,.122,1.081,.052,'aeaca2')
                f.glow(s*offset,v,3.094,.074,1.014,.056,False)
        f.fixture(0,v,2.882,False)
    for v in (1.046,4.527,10.145,15.739,21.376,26.918,32.447):
        f.block(0,v,3.057,6.798,.247,.126,'d7cdb6')
        for s in (-1,1):
            u=3.408*s
            f.block(u,v,.013,.623,.633,3.215,'dbd9c8',True)
            f.block(u,v,.009,.641,.651,.101,'b7ae99')
            for h in (.567,1.126,2.691):f.block(u,v,h,.627,.637,.011,'bfb6a3')
            for i in range(8):
                def corner(j):
                    a=pi*j/16
                    return ((2.585+.531*cos(a))*s,2.51+.542*sin(a))
                x,z=corner(i);a,b=corner(i+1)
                f.block((x+a)*.5,v,z,abs(a-x)+.01,.251,3.082-z,'d9cfbb')
                f.rod((x,v+.133,z),(a,v+.133,b),.012,'f4ebdd')
            if v<2.:
                f.block(u,v,1.013,.648,.659,.926,'284788')
                for j in range(5):f.block(u,v+.338,1.24+j*.112,.38,.013,.023,'8babcd')
            elif s>0:
                f.block(u,v,.098,.874,.867,2.299,'245399')
                f.block(u,v+.449,.428,.659,.022,1.527,'97b9d2')
                for j in range(9):
                    f.block(u,v+.468,.704+j*.11,.27+.137*cos(j),.011,.018,'516f9b')
                for j in range(4):
                    f.block(u-.292+j*.193,v+.453,.112,.195,.044,.108+.133*(j%2),
                            ('68956c','5f85a5','bc7a3d','4a788b')[j])
    for u in (-3.187,3.187):
        f.block(u,17.531,3.434,.175,35.061,.06,'6a7566')

def kiosk(m,d):
    from teaching_route import CAFE,LEVEL
    f=Front(m,d,*CAFE,EAST,LEVEL)
    takeaway(f);patio(f);vault(f)
