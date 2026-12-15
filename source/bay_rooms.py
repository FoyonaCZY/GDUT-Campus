"""Physical depth behind the cut-out dormitory and teaching façades.

Only the part of the rooms visible through the apertures is constructed.
Coarse enclosure belongs to the wall. These objects have no walk collision.
"""
from math import pi,sin,cos
from sections import tube,elbow_path,panel,band,sweep
from bay_joinery import DORM,STUDIO,LAB,STEEL,FRAME,WHITE,sheet
from geometry import tint


def curtain(m,kind,v,corner):
    dorm=kind=='res'
    a,b,z,t=DORM if dorm else LAB if kind=='lab' else STUDIO
    if not corner and v==1:return
    widths=((.483,.539)if corner else ((.491,.391),(.0,.0),(.221,.099),(.117,.455))[v])
    palette=('899397','747d7b','a7b9bb','8e9696')if dorm else ('adb8b7','a0aeae','8099a8','9aabac')
    for side,(x,f)in enumerate(zip((a,b),widths)):
        w=f*(b-a);s=1-2*side
        col=palette[(v+side)%4]
        folds=max(4,round(w/.14)) if f else 1
        def vertex(i,j):
            u=i/(folds*6);d=j/8
            th=u*folds*2*pi
            phase=th+.61*d*sin(u*7.1)+.24*sin(d*4-u*5.3+v)
            reach=(.983+.043*d) if not corner else 1.
            dx=u*w*reach+.009*d*sin(phase)-.013
            y=.36+.041*sin(phase)+.007*sin(2*phase+1.2)+d*.007*sin(th*.5)
            if side:y+=.053
            return (x+s*dx,y,t+.031-d*(t-z+.081+.019*sin(phase*1.5))+.016*sin(th*.5)*d*d)
        for i in range(folds*6):
            shade=(.801+.173*cos((i+.5)*pi/3))*(1+.044*sin(i*.324))
            for j in range(8):
                p=[vertex(i,j),vertex(i+1,j),vertex(i+1,j+1),vertex(i,j+1)]
                m.face(p[::-1] if s==1 else p,tint(col,shade*(.914 if j==0 else 1)),'fabric')
            p,q=vertex(i,8),vertex(i+1,8)
            m.face([p,q,(q[0],q[1]-.004,q[2]+.026),(p[0],p[1]-.004,p[2]+.026)],tint(col,.71),'fabric')
    m.rod((a-.075,.382,t+.049),(b+.074,.382,t+.049),.018,STEEL,10)


def chair(m,x,y,r,colour):
    # Bent plywood back with shallow wings. The returning curve is visible
    # from a side bay. Tube uprights continue down to the cantilever feet.
    def point(u,v,z):return (x+u*cos(r)-v*sin(r),y+u*sin(r)+v*cos(r),z)
    for i in range(8):
        def part(t,z):return point(t*.221,.006-.069*t*t+(z-.75)*.134,z-.023*t*t)
        a=i*.25-1;b=a+.25
        m.face([part(a,.714),part(b,.714),part(b,1.072),part(a,1.072)],colour,'fabric')
    for s in (-1,1):
        tube(m,elbow_path([point(.172*s,.017,1.01),point(.172*s,-.008,.482),point(.172*s,.382,.482),
                           point(.172*s,.333,.087),point(.172*s,-.046,.087)],.036,3),.012,'495352',n=7)
    panel(m,(0,0,.0),.443,.41,.034,.048,.007,colour,mat='base',n=2,
          mapper=lambda u,v,h:point(u,h+.188,.503-v))


def books(m,x,y,z,number,phase):
    sizes=[.209,.255,.236,.275,.303,.212,.221]
    ink=('845249','9a906b','434e61','b8aca0','486d71','9d995e','739399')
    for j in range(number):
        i=(j*11+phase)%len(ink)
        w=.029+i*.003;height=sizes[i]
        m.box(x+w*.5,y+.082,z,w,.161,height,ink[i])
        m.box(x+w*.5,y,z+.028,w-.002,.006,.011,'c9c4b2')
        x+=w+.002


def private_room(m,v):
    # The bed rail, rounded desk and locker occupy different depth planes.
    # Keep the ventilating transom clear; do not imply an enterable room.
    s=1 if v in (0,1)else -1
    x=.28+.626*s
    for a in (-.638,.638):
        m.box(x+a,1.525,.08,.038,.043,2.614,'505952')
    m.box(x,1.34,1.776,1.311,.569,.089,'5f6259')
    panel(m,(x,1.34,1.874),1.242,.55,.129,.052,.015,'839495',mat='base',n=3,
          mapper=lambda a,b,h:(a,h-1.874+1.34,1.874-(b-1.34)))
    for y in [1.049,1.587]:
        tube(m,elbow_path([(x-.628,y,1.766),(x-.628,y,2.229),(x+.628,y,2.229),
                           (x+.628,y,1.766)],.061,4),.02,'555d5b',n=8)
    for a in (-.521,-.372,-.223,-.074,.075,.224,.373,.522):
        m.pole(x+a,1.049,1.809,.008, .409,'5d6b66',6)
    m.box(x,1.361,.773,1.231,.572,.058,'a08a69')
    for a in (-.556,.556):
        m.box(x+a,1.377,.068,.048,.47,.709,'686e69')
    # A recessed cupboard and shelf with turned handles.
    cx=x-1.053*s
    m.box(cx,1.38,.079,.698,.501,2.207,'9b8567')
    for a in (-.161,.161):
        panel(m,(cx+a,1.115,1.196),.306,2.018,.03,.009,.003,'95795c','base',n=1)
        tube(m,elbow_path([(cx+a*.237,1.119,1.011),(cx+a*.237,1.074,1.011),
                           (cx+a*.237,1.074,1.149),(cx+a*.237,1.119,1.149)],.012,3),.006,STEEL,n=6)
    m.box(.508,.582,1.068,1.509,.249,.037,'97927d')
    books(m,.055,.508,1.089,5+v,v)
    for a in (-.092,.085):
        m.pole(.867+a,.592,1.092,.043,.224,'a4ac9e' if a<0 else '826249',13,.039)
        m.pole(.867+a,.592,1.315,.04,.017,'bdc0be',13)
    if v==1:
        m.box(.136,1.461,2.594,1.168,.11,.043,WHITE)
        m.box(.136,1.461,2.582,1.089,.097,.012,'ffe0b5',mat='west_amber')


def classroom(m,v,lab=False):
    # The worktop is perpendicular to a real cabinet end and has a rolled
    # front. Vary the window-side desks and the room beyond independently.
    cx=(.173,-.13,.265,-.284)[v]
    ink='9d7752' if not lab else '717979'
    for a in (-1,1):
        m.box(1.482*a,1.439,.074,.211,1.554,3.31,'a7a499')
    if not lab:
        panel(m,(cx,2.211,2.065),2.523,1.24,.054,.02,.004,FRAME,'extrusion',n=1)
        sheet(m,cx-1.207,cx+1.207,1.491,2.637,2.178,'345456')
        sweep(m,[(cx-1.26,y,h) for y,h in [(2.181,1.482),(2.107,1.482),(2.106,1.506),
              (2.093,1.506),(2.093,1.471),(2.189,1.464),(2.189,1.5),(2.181,1.5)]],
             (2.52,0,0),STEEL,'extrusion')
        for j in range(2):
            x=-.67+j*1.297
            angle=.084*cos(v+j*2.)
            chair(m,x+.074,1.567,angle,ink)
            m.box(x,.952,.79,1.222,.501,.046,'b19a6c')
            m.box(x,.738,.48,1.171,.038,.316,'806a47')
            for a in (-.529,.529):
                tube(m,elbow_path([(x+a,1.239,.08),(x+a,1.081,.08),(x+a,1.081,.766),
                                    (x+a,.773,.766),(x+a,.773,.08),(x+a,.602,.08)],.037,3),.019,'535e61',n=6)
            if j==v%2:
                m.box(x+.012,.94,.839,.297,.211,.035,'b8ada1')
                m.pole(x-.296,.979,.853,.041,.23,'918976',11,.035)
    else:
        for j in range(3):
            x=j-.99
            m.box(x,2.062,.12,.957,.37,2.614,'596868')
            for z in (1.151,1.672,2.194,2.712):
                m.box(x,1.886,z,.94,.324,.028,'969c92')
                books(m,x-.31,1.811,z+.028,7+(j+v)%4,v+j)
        m.box(0,1.011,.847,2.859,.713,.084,'858984')
        for x in (-.661,.655):
            m.box(x,1.091,.935,.36,.27,.024,'4c5359')
            m.box(x,1.113,.94,.059,.09,.33,'5e6a6c')
            panel(m,(x,1.129,1.377),.654,.427,.035,.019,.004,'293438','base',n=2)
            sheet(m,x-.309,x+.309,1.198,1.575,1.108,'293b43')
    # A suspended pair with enough depth to read when looking up through
    # an open top light. Use the existing day/night surface inventory.
    for d in (1.258,1.968):
        for s in (-.597,.597):m.pole(s,d,3.207,.004,.521,'6b7374',5)
        m.box(.0,d,3.192,1.537,.215,.074,'bbbdb6')
        for off in (-.048,.048):
            m.box(.0,d+off,3.181,1.442,.034,.013,'e7ecdf',mat='west_strip' if v in (1,3) else 'base')
