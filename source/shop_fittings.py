"""Human-scale repeatable shop fittings. Local +Y is towards the visitor.

The survey distinguishes a fridge bank from a flat shelf, a copier from a
till and a pastry case from a service counter. Individual items on the
shelves and their colours are representative. No tenant artwork is used.
"""
from geometry import sin,cos,pi,seq,tint

ALLOY='adb7b6'
DARK='3f494b'
WHITE='edeae1'

def turned(m,x,y,profile,colors,n=10):
    """Revolve a silhouette of (radius, height) points, sharing profile rings."""
    rings=[[(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z) for i in range(n)] for r,z in profile]
    for a,b,c in zip(rings,rings[1:],colors):
        ix=[]
        for j in range(n):
            k=(j+1)%n
            ix.extend((j,k,n+k,j,n+k,n+j))
        m.batches['base'].add(a+b,ix,c,None)
    for ring,c in ((rings[0][::-1],colors[0]),(rings[-1],colors[-1])):
        ix=[k for j in range(1,n-1) for k in (0,j,j+1)]
        m.batches['base'].add(ring,ix,c,None)

def tea(m):
    turned(m,0,0,[(.032,0),(.036,.007),(.039,.049),(.044,.104),(.047,.153),
                  (.051,.154),(.051,.162),(.044,.166),(.04,.17)],
           ['977455','b6834a','f0e7cf','d7ae7f','ddd5bf','f8f5e8','e9e5d9','faf7ed'],12)
    m.rod((.014,.018,.169),(.035,.018,.24),.005,'6a6e64',7)
    m.rod((.018,.035,.081),(.018,.043,.081),.013,'4b93a3',9)

def paper_stack(m):
    turned(m,0,0,[(.032,0),(.048,.107),(.05,.248)],['e1d4bc',WHITE],10)
    for i in range(7):m.pole(0,0,.118+.019*i,.052,.005,'c8c0a9',10)

def brewer(m):
    # Two heads, raised pressure gauge, cup rail and a slotted catch tray.
    for x in (-.222,.222):
        for y in (-.151,.151):m.pole(x,y,0,.024,.04,DARK,7)
    m.box(0,-.103,.039,.541,.213,.312,DARK)
    m.box(0,.021,.036,.587,.431,.052,ALLOY)
    for i in range(11):m.box(-.24+i*.048,.13,.088,.017,.159,.004,DARK)
    m.box(0,.013,.304,.589,.405,.139,'c9c4b7')
    m.box(0,.221,.322,.562,.019,.063,'314244')
    for x in (-.131,.131):
        m.pole(x,.132,.24,.059,.072,'585d5a',10,.069)
        m.rod((x,.149,.28),(x+.085,.302,.29),.019,DARK,7)
        for u in (-.056,0,.056):
            m.rod((x+u,.23,.351),(x+u,.243,.351),.012,'9cd1bf',8)
        turned(m,x,.129,[(.034,.09),(.048,.164),(.051,.17)],['ebdfca',WHITE],11)
    for s in (-1,1):
        m.rod((s*.246,.152,.318),(s*.321,.166,.14),.009,ALLOY,7)
        m.box(0,.168*s,.443,.57,.015,.043,ALLOY)
        m.box(.284*s,0,.443,.015,.331,.043,ALLOY)
    m.rod((0,.226,.354),(0,.24,.354),.039,'86857e',14)
    m.rod((0,.239,.354),(0,.244,.354),.031,'ecddc8',14)
    m.rod((0,.245,.354),(-.017,.246,.371),.002,'773832')
    paper_stack_at(m,-.167,.511)

def paper_stack_at(m,x,z):
    turned(m,x,.031,[(.032,z-.068),(.046,z+.059),(.047,z+.137)],['dbd3bf',WHITE])
    for i in range(6):m.pole(x,.031,z+.065+.014*i,.049,.004,'c1b9a7',9)

def dispenser(m):
    for x in [-.084,.084]:
        m.pole(x,0,.079,.078,.271,'858d8c',12,.083)
        m.pole(x,0,.346,.087,.04,DARK,12)
        m.pole(x,0,.385,.024,.028,'464d4c',8)
        m.rod((x,.049,.161),(x,.123,.161),.012,ALLOY,7)
        m.pole(x,.121,.14,.017,.044,DARK,8)
        m.box(x,.08,.188,.104,.008,.087,'d0aa6f')
    m.box(0,.039,0,.383,.273,.042,DARK)
    m.box(0,-.013,.038,.339,.166,.052,ALLOY)

def payment(m):
    # Countertop terminal: an articulated arm and a sloped framed panel.
    m.box(0,0,0,.212,.175,.024,DARK)
    m.rod((0,-.029,.023),(0,.032,.166),.029,'687270',8)
    for x in (-.106,.106):m.box(x,.023,.146,.041,.041,.038,DARK)
    def face(w,h,d,c):
        p=[(s*w*.5,.042+d-t*h*.127,.21+t*h*.481) for s,t in ((1,-1),(-1,-1),(-1,1),(1,1))]
        m.face(p,c)
        return p
    frame=face(.31,.216,.0,'262f31')
    reverse=face(.31,.216,-.033,'31393a')
    m.face(reverse[::-1],'333c3e')
    for j in range(4):m.face([frame[j],reverse[j],reverse[j-1],frame[j-1]],DARK)
    face(.272,.18,.003,'7098a1')
    m.box(-.052,.054,.232,.136,.006,.023,'cfe4da')
    m.box(-.052,.064,.191,.136,.006,.009,'d4c4a9')
    m.box(.096,.076,.158,.052,.007,.046,'5ab596')
    m.box(0,.034,.101,.263,.041,.023,DARK)

def copier(m):
    for x in (-.281,.281):
        for y in (-.213,.213):m.pole(x,y,0,.032,.071,'383b38',8)
    m.box(0,0,.054,.655,.532,.722,'9c9e99')
    for j in range(4):
        z=.101+.141*j
        m.box(0,.268,z,.625,.067,.131,'e2e1d8')
        m.box(0,.303,z+.082,.223,.011,.029,'505455')
        m.box(-.262,.303,z+.049,.046,.005,.019,'bc6550')
    m.box(0,-.12,.748,.623,.33,.194,'e6e0d4')
    m.box(0,.047,.722,.673,.469,.055,'444b49')
    m.box(-.11,.116,.762,.303,.231,.03,'f2efe3')
    m.box(-.277,.053,.758,.111,.498,.181,'6c7272')
    m.box(0,.032,.924,.71,.59,.096,'d3d5ce')
    m.box(0,.069,1.02,.69,.493,.035,DARK)
    m.box(0,.041,1.054,.66,.523,.086,'eeeee4')
    m.box(-.186,.041,1.112,.276,.365,.112,'c3c4bf')
    m.box(-.052,.041,1.167,.484,.305,.037,DARK)
    m.box(.123,.041,1.203,.31,.223,.024,WHITE)
    m.box(.139,.364,.893,.346,.19,.132,DARK)
    m.box(.134,.457,.909,.25,.014,.078,'6496ab')
    for k in range(4):m.box(.303,.456,.923+k*.021,.019,.025,.01,'a6bba3')
    for i in range(8):m.box(.33,-.042,.213+.029*i,.019,.253,.01,'5b615e')

def packed_water(m):
    # Shrink-wrapped half-litre bottles. A shallow backing hides the rear rows.
    for x in (-.166,-.083,0,.083,.166):
        for y in (-.046,.047):
            turned(m,x,y,[(.031,0),(.038,.013),(.037,.078),(.038,.14),
                           (.038,.17),(.021,.204),(.016,.224),(.017,.235)],
                   ['5d89aa','92bad1','417eba','9cc8d9','bcd6e2','85b8cf','e6e6db'],7)
    m.box(0,.085,.106,.381,.01,.034,'d4e2ec')
    m.box(0,.097,.069,.124,.014,.057,'dec451')

def canned(m):
    for j,c in enumerate(['c4533a','b64438','ca963d','c98f4d','91aa65','598172']):
        x=(j-2.5)*.09
        turned(m,x,0,[(.029,0),(.035,.01),(.035,.079),(.035,.129),(.031,.142),(.032,.147)],
            ['cbc8b8',c,'f4e1b1',c,'cecec4'],7)
        m.box(x,.035,.101,.034,.006,.009,c)

def carton(m):
    m.box(0,0,0,.434,.371,.292,'b38554')
    m.box(0,0,.29,.068,.375,.006,'ceaf7c')
    m.box(0,.188,.114,.069,.006,.181,'cda26f')
    m.box(-.092,.19,.062,.132,.006,.079,'eeebd9')
    for j in range(8):m.box(-.137+j*.013,.195,.078,.003+j%3*.002,.004,.038,'5a5650')
    for y in (-.179,.179):m.box(0,y,.292,.42,.011,.008,'816049')

def basket(m):
    m.box(0,0,0,.412,.285,.023,'913d36')
    for s in (-1,1):
        for j in range(3):
            x=.201*s;y=.142*s
            m.box(0,y,.025+j*.071,.419,.013,.031,'b73e38')
            m.box(x,0,.025+j*.071,.018,.296,.031,'b04036')
        for k in range(9):m.box(-.192+k*.048,y,.023,.018,.017,.167,'d04941')
        for k in range(5):m.box(x,-.121+k*.06,.023,.019,.015,.167,'b74239')
        m.rod((-.191,y,.187),(.192,y,.187),.01,'525754')
        m.box(x,0,.183,.025,.312,.02,'cc4a3f')

def loaf(m):
    """Domed bun, toasted cap, scoring and folded paper tray."""
    m.box(0,0,0,.211,.184,.012,'b98751')
    for x in (-.104,.104):m.box(x,0,.009,.009,.183,.022,'e8c386')
    turned(m,0,0,[(.068,.01),(.083,.039),(.079,.065),(.062,.091),(.031,.103)],
           ['e0aa65','f4c576','d39142','b46529'],10)
    for x in (-.027,.002,.026):
        m.rod((x-.006,-.033,.094),(x+.011,.034,.101),.006,'edc584',5)

def roll(m):
    m.box(0,0,0,.214,.18,.011,'d8bb88')
    for y in (-.04,.038):
        m.rod((-.071,y,.044),(.071,y,.044),.039,'d19951',9,.037)
        for x in (-.043,-.004,.038):
            m.rod((x-.011,y-.024,.073),(x+.011,y+.026,.079),.008,'f8d996')
    for s in (-1,1):m.box(0,s*.086,.009,.206,.012,.021,'cfb885')

def produce(m):
    # Open timber crate with slats, corner blocks, citrus and a price card.
    m.box(0,0,0,.673,.389,.037,'845538')
    for s in (-1,1):
        for z in (.032,.101):
            m.box(0,s*.189,z,.672,.018,.061,'b18351')
            m.box(s*.322,0,z,.027,.374,.06,'9a663a')
        for y in (-.173,.173):m.box(.321*s,y,.028,.028,.025,.15,'97603e')
    for j in range(6):
        for k in range(3):
            x=(j-2.5)*.098+.011*(k%2)
            y=(k-1)*.094
            z=.089+(j*k%3)*.012
            c=['d8792f','df8b2c','e4a232','d97828','e9a837'][(j+2*k)%5]
            turned(m,x,y,[(.036,z),(.051,z+.045),(.041,z+.078),(.022,z+.094)],
                   [tint(c,.78),c,tint(c,1.09)],7)
    m.box(.095,.21,.103,.167,.015,.107,'ffc956')
    m.box(.094,.219,.149,.117,.007,.02,'a53322')

def fold_gate(m):
    for z in (.065,1.91):m.box(0,0,z,.268,.081,.04,ALLOY)
    for x in (-.12,.12):
        m.box(x,0,.051,.026,.084,1.91,'97a09c')
    for i in range(4):
        z=.083+.454*i
        for s in (-1,1):
            m.rod((s*.119,.018*s,z),(-s*.119,.018*s,z+.452),.014,'b7beba')
        m.rod((0,.021,z+.226),(0,.056,z+.226),.02,DARK,7)

def door_pull(m):
    m.pole(0,.091,0,.017,.823,ALLOY,9)
    for h in (.073,.733):
        m.rod((0,.0,h),(0,.095,h),.016,'989b91',8)
        m.rod((0,-.006,h),(0,.01,h),.032,'5c605d',11)
    m.pole(0,.091,.324,.019,.125,'b7ac83',10)

def trolley(m):
    for x in (-.488,.488):
        for y in (-.177,.177):
            m.rod((x,y-.036,.074),(x,y+.036,.074),.074,'353933',11)
            m.rod((x,y-.039,.074),(x,y+.039,.074),.043,'8a8981',10)
            m.box(x,y,.107,.073,.072,.067,'5e6668')
    m.box(0,0,.156,1.234,.523,.074,'86423c')
    for x in seq(-.574,.574,9):m.box(x,0,.23,.067,.48,.009,'a25e51')
    for s in (-1,1):
        m.rod((-.491,.179*s,.227),(-.605,.179*s,.949),.024,'525b5a',8)
    m.rod((-.605,-.18,.949),(-.605,.18,.949),.027,'3e4447',8)
    m.rod((-.573,-.18,.741),(-.573,.18,.741),.012,'717c7c',7)
