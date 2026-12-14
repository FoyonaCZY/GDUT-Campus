"""Native step-through campus bicycles. Sizes and profiles are in metres.

One geometry prototype per livery, instanced at the common wheel anchors.
Front is +X. Both tire patches are at zero height, 1.11 m apart.
"""
from math import sin,cos,pi
from geometry import Mesh,seq,tint,at

PAINTS=['f9bd13','19bdab','f2a915','e3e8e9','188dd7']
TIRE='303234'
RIM='b0b8b8'
INK='33393c'
LOCK='454e51'

def rim(m,x,radius,tube,colour,n=42,sides=6,z=.333):
    pts=[];idx=[]
    for a in range(n):
        t=2*pi*a/n
        for j in range(sides):
            f=j*2*pi/sides
            r=radius+tube*cos(f)
            pts.append((x+r*cos(t),tube*sin(f),z+r*sin(t)))
            i=a*sides+j;b=a*sides+(j+1)%sides
            k=((a+1)%n)*sides+j;d=((a+1)%n)*sides+(j+1)%sides
            idx.extend((i,b,d,i,d,k))
    m.batches['base'].add(pts,idx,colour,None)

def wheel(m,x,rear,paint):
    rim(m,x,.312,.021,TIRE,48,8)
    rim(m,x,.289,.013,RIM,48,6)
    m.rod((x,-.096,.333),(x,.096,.333),.026,INK,12)
    m.rod((x,-.051,.333),(x,.051,.333),.048,RIM,12)
    for s in (-1,1):
        m.rod((x,s*.087,.333),(x,s*.107,.333),.019,'939485',6)
        for t in seq(0,pi*2,16)[:-1]:
            a=t+.194*(s>0)
            u=a+(.19 if round(t*8/pi)%2 else -.183)
            start=(x+cos(a)*.035,s*.039,.333+sin(a)*.035)
            end=(x+cos(u)*.285,.002*s,.333+sin(u)*.285)
            m.rod(start,end,.00262,'acb4b3',4)
        # A curved plastic spoke guard covers the top of the rear wheel.
        if rear:
            for i in range(21):
                def p(j,r):return (x-r*cos(.026+j*.147),s*.049,.341+r*sin(.026+j*.147))
                q=[p(i,.101),p(i+1,.101),p(i+1,.289),p(i,.289)]
                m.face(q[::s],paint,'fabric')
                u=[p(i,.132),p(i+1,.132),p(i+1,.249),p(i,.249)]
                m.face([(px,py+s*.003,h)for px,py,h in u[::s]],'e2dec9','fabric')
            m.box(x,s*.058,.497,.287,.011,.059,'f0edd3')
            for k in range(6):
                m.box(x-.099+.039*k,s*.065,.51,.012+.003*(k%3),.009,.026,INK)
            for k in (-1,1):
                m.rod((x+k*.222,.04*s,.41),(x+k*.222,.059*s,.41),.009,'9da197',7)
    # Folded fender: upper shell, turned lip and thin wire stays.
    low,high=(-.638,2.89) if rear else (.373,2.82)
    def edge(t,y,r):return (x+cos(t)*r,y,.333+sin(t)*r)
    for a,b in zip(seq(low,high,22),seq(low,high,22)[1:]):
        for s in (-1,1):
            q=[edge(a,0,.36),edge(b,0,.36),edge(b,s*.036,.352),edge(a,s*.036,.352)]
            m.face(q,paint,'fabric')
            m.face([q[3],q[2],edge(b,.036*s,.339),edge(a,.036*s,.339)],tint(paint,.83),'fabric')
    for s in (-1,1):
        m.rod((x,.057*s,.333),edge(2.93 if rear else 2.422,s*.034,.352),.005,LOCK,5)
    if rear:
        m.box(-.913,0,.362,.044,.067,.083,'91342f')
        m.box(-.938,0,.379,.011,.058,.049,'df6040')

def basket(m,c):
    # Rounded, outward-tapered basket rails. Front mesh remains see-through.
    def p(u,v,t):return (.552+u*(.149+t*.022),v*(.167+t*.022),.736+.203*t)
    for t in (0.,.216,.438,.662,.854,1.):
        r=.0087 if t in (0.,1.) else .0036
        tone=c if t==1 else LOCK
        for s in (-1,1):
            m.rod(p(s,-.85,t),p(s,.85,t),r,tone,5)
            m.rod(p(-.85,s,t),p(.85,s,t),r,tone,5)
            for k in (-1,1):m.rod(p(s,.85*k,t),p(s*.85,k,t),r,tone,5)
    for s in (-1,1):
        for x in seq(-.831,.831,8):
            m.rod(p(x,s,0.),p(x,s,1.),.0044,LOCK,4)
            m.rod(p(s,x,0.),p(s,x,1.),.0044,LOCK,4)
        m.rod((.396,s*.071,.633),p(.743,s*.712,0.),.014,INK,6)
    m.box(.555,0,.728,.314,.341,.026,LOCK)
    m.box(.719,0,.765,.031,.309,.121,tint(c,1.028))
    m.box(.739,0,.797,.018,.183,.054,'e4dcb4')
    for k in (-1,1):m.box(.742,k*.116,.81,.019,.028,.042,'8c886f')

def saddle(m):
    # Tapered nose and flared upholstered rear. The seat follows the post.
    pts=[(-.354,.041,.837),(-.342,.088,.861),(-.297,.115,.889),(-.199,.115,.88),
         (-.134,.074,.866),(-.068,.033,.87),(-.039,.021,.864)]
    for a,b in zip(pts,pts[1:]):
        def slab(p,r,h=0.):return (p[0],p[1]*r,p[2]+h)
        for s in (-1,1):
            m.face([slab(a,0),slab(b,0),slab(b,s,-.017),slab(a,s,-.017)],'3a3f42','fabric')
            m.face([slab(a,s,-.017),slab(b,s,-.017),slab(b,s*.86,-.059),slab(a,s*.86,-.059)],'242b2e','fabric')
            m.face([slab(a,s*.86,-.059),slab(b,s*.86,-.059),slab(b,0,-.061),slab(a,0,-.061)],INK,'fabric')
    for s in (-1,1):
        m.rod((-.296,s*.062,.824),(-.194,s*.042,.787),.006,LOCK,5)
        m.rod((-.195,s*.042,.788),(-.085,s*.022,.83),.006,LOCK,5)

def handlebars(m,c):
    m.rod((.321,0,.879),(.282,0,1.034),.026,'aaa99e',10)
    m.rod((.278,-.071,1.037),(.278,.071,1.037),.026,'4c5455',10)
    for s in (-1,1):
        pts=[(.279,s*.067,1.034),(.269,s*.12,1.04),(.247,s*.147,1.047),
             (.204,s*.174,1.062),(.187,s*.229,1.069)]
        for a,b in zip(pts,pts[1:]):m.rod(a,b,.016,'a6afab',8)
        m.rod(pts[-1],(.171,s*.349,1.067),.023,INK,10)
        m.rod((.201,s*.221,1.067),(.191,s*.246,1.067),.026,'686f6a',8)
        m.rod((.212,s*.212,1.074),(.274,s*.291,1.046),.007,'52595a',6)
        # Sheathed brake cables curve down into the fork.
        a=(.225,s*.194,1.083)
        b=(.602,s*.253,.984)
        e=(.373,s*.072,.751)
        last=a
        for k in range(1,10):
            t=k*.11111111
            pt=at(at(a,b,t),at(b,e,t),t)
            m.rod(last,pt,.0043,INK,5);last=pt
    m.box(.291,0,1.048,.129,.147,.057,INK)
    m.box(.29,0,1.105,.105,.115,.007,'babcb3')
    for j in range(7):m.box(.254+.012*j,.003,1.113,.006,.072,.002,'33393a')
    m.pole(.2,.203,1.071,.032,.033,'89918c',8,.021)
    m.pole(.2,.203,1.095,.018,.012,'424748',8)

def prototype(sc,paint,version):
    m=Mesh('11 单车与停车','自行车')
    wheel(m,-.555,True,paint);wheel(m,.555,False,paint)
    def tube(a,b,r,t=None,c=None):
        m.rod(a,b,r,c or paint,9,t)
    for s in (-1,1):
        a=(-.555,s*.054,.333);b=(-.24,s*.059,.554)
        tube(a,b,.016,.023)
        tube(b,(-.165,s*.021,.637),.023,.016)
        tube(a,(-.045,s*.056,.277),.019,.021)
        tube((.555,s*.058,.333),(.419,s*.066,.604),.019,.022)
        tube((.419,s*.066,.604),(.358,s*.039,.734),.023,.022,'f5f4ed' if version==2 else paint)
        if version==2:
            tube((.482,s*.062,.476),(.419,s*.066,.604),.028,.028,INK)
        tube((-.169,s*.082,.721),(-.331,s*.071,.583),.019,.02,LOCK)
    # Bent step-through construction and head tube.
    end=(-.044,0,.282)
    tube((-.185,0,.709),end,.034,.037)
    tube((-.196,0,.802),(-.162,0,.654),.025,.025,'797e7d')
    tube((-.185,0,.73),(-.176,0,.676),.039,.039,'565f5f')
    tube((.333,0,.916),(.386,0,.697),.038,.044)
    p=end
    shoulder=.681 if version in (2,3,4) else .456
    for j in range(1,13):
        t=j/12
        q=at(at(end,(.164,0,.285),t),at((.164,0,.285),(.36,0,.776),t),t)
        tube(p,q,.037,.037);p=q
    if version!=0:
        tube((-.113,0,shoulder),(.341,0,.763),.018,.028,'238bda' if version==3 else paint)
    # Rear lock housing and reflectors.
    m.box(-.351,0,.576,.123,.143,.128,LOCK)
    m.box(-.358,0,.661,.111,.15,.043,paint)
    m.box(-.321,-.081,.617,.031,.012,.021,'b7e3ce')
    m.box(-.374,.012,.584,.054,.159,.032,'a8aba5')
    # Crank, chain case, pedal shafts and foot reflectors.
    m.rod((-.045,-.097,.282),(-.045,.105,.282),.097,'505856',16)
    m.rod((-.045,-.102,.282),(-.045,-.108,.282),.066,'9da49a',14)
    m.rod((-.052,.104,.282),(-.053,.108,.282),.078,paint,12)
    for s in (-1,1):
        k=(-.045+s*.139,.117*s,.282-.059*s)
        tube((-.045,s*.103,.282),k,.014,.011,'979e98')
        tube(k,(k[0],.211*s,k[2]),.009,.009,'a7b2ab')
        m.box(k[0],.173*s,k[2]-.019,.088,.112,.038,INK)
        m.box(k[0]+.046,.173*s,k[2]-.008,.007,.083,.016,'d39435')
    m.rod((-.553,.082,.359),(-.047,.087,.395),.018,paint,8)
    m.rod((-.556,.078,.294),(-.038,.087,.195),.009,'767e74',6)
    # Kick stand remains in contact with the pavement.
    m.rod((-.286,-.023,.305),(-.35,-.198,.016),.014,'696f71')
    m.box(-.343,-.195,.003,.062,.052,.026,INK)
    saddle(m)
    handlebars(m,paint)
    basket(m,paint)
    return sc.finish(m,True)

def upgrade(sc):
    # Preserve all node/instance references. Only the prototype is replaced.
    ids=[j for j,m in enumerate(sc.g['meshes']) if m['name']=='自行车']
    if len(ids)!=len(PAINTS):raise ValueError('Unexpected bicycle inventory')
    for i,(idx,paint) in enumerate(zip(ids,PAINTS)):
        before=sc.g['meshes'][idx]
        oldtris=sum(sc.g['accessors'][p['indices']]['count']//3 for p in before['primitives'])
        k=prototype(sc,paint,i)
        if k!=len(sc.g['meshes'])-1:raise ValueError('Bicycle prototype ID')
        sc.g['meshes'][idx]=sc.g['meshes'].pop()
        sc.ntri-=oldtris
    return sum(node.get('mesh')in ids for node in sc.g['nodes'])
