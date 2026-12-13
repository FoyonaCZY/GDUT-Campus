"""The blue roof, podium lights and track-side practice ground in the flyover."""
from architecture import *

def metal_hip(m):
    # Each folded panel slopes all the way to its ridge. The perimeter seams
    # reflect the lighter sky when viewed from the swimming pool.
    x,y=-393.68,-127.28
    def p(j,i):
        z=18.91+4.62*j/10
        return (x+(1-j/10)*(-42.34 if i%4 in (0,3)else 42.34),
                y+(1-j/10)*(-45.47 if i%4<2 else 45.47),z)
    for i in range(4):
        for j in range(10):
            a,b,c,d=p(j,i),p(j,i+1),p(j+1,i+1),p(j+1,i)
            color=['557f98','3d6886','5787a5','7b9aa8'][i]
            m.face([a,b,c,d],tint(color,1.+.048*cos(j*11)))
            m.rod(a,b,.094,'acbfc3' if j==0 else '758c9c',6)
        a,b=p(0,i),p(0,i+1)
        m.beam(a,b,18.38,.45,.643,'d6ddda')
        m.rod(a,(x,y,23.57),.123,'acbdc2',7)
        for j in range(1,19):
            a0=at(a,b,j/19)
            m.rod(a0,at(a0,(x,y,23.53),.897),.018,'526e82',4)
    m.box(x,y,18.36,84.82,91.,.456,'c8cbc5','9fbbca')

def platform(m):
    # Six ranks of coloured square clerestories on each side of the spine.
    terrace=rect(-343.71,-178.97,-284.63,-69.28)
    m.surface(terrace,5.488,'walk','e6dbd0')
    for sx in seq(-341.,-286.,5):m.box(sx,-123.9,5.493,.093,106.38,.009,'9d9283')
    for y in seq(-173.,-75.,12):m.box(-314.,y,5.498,58.34,.107,.008,'978c82')
    for row,x in enumerate(seq(-331.6,-293.91,5)):
        for i,y in enumerate((-159.21,-151.06,-142.92,-103.32,-95.18,-87.04)):
            w=2.692
            m.box(x,y,5.48,w,w,.35,'817e74','b6b29f')
            m.box(x,y,5.819,w-.338,w-.338,.146,'a3a298','686f78')
            c=['985f51','98865c','526845','496470','908a59','78615a'][row]
            for t in seq(-1,1,5):m.box(x+t,y,5.968,.339,2.228,.157,'5f655d',c)
    for y in (-123.7,-75.5):
        hole=rect(-334.86,y-2.93,-318.11,y+2.93)
        m.prism(frame(hole,.387),5.49,.381,'d7d3cb','e8e4d1')
        m.poly(dil(hole,-.355),5.501,'5e6866','glass')
        for side in (-1,1):rail(m,(-334.56,y+side*2.83),(-318.42,y+side*2.83),5.88,1.08,'e1e5dd',True)
    for y in (-149.,-105.):
        for sign1 in (-1,1):
            m.box(-349.01,y+sign1*7.48,5.57,4.74,.35,3.11,'c5c5b5')
            m.rod((-351.06,y+sign1*7.48,9.11),(-347.03,y+sign1*7.48,8.21),.154,'dadbd4')
        m.box(-349.33,y,8.364,5.011,15.55,.233,'d1d3c8')
        m.wall((-351.8,y-6.75),(-351.8,y+6.75),5.59,2.725,'97abb0','glazing',1,.4)

def bridge(m):
    # A landing connects to the ring-road verge. Its unseen stair return
    # is estimated, with the deck kept clear of the road and service lane.
    x=-313.83
    def z(y):return 5.47+min(1.,max(0.,(-y-179.38)/27.72))*.931
    for a,b in [(-179.32,-207.12),(-207.12,-269.47)]:
        def p(u,v,h):return (x+u,v,z(v)+h)
        m.face([p(-3.,a,0),p(-3.,b,0),p(3.,b,0),p(3.,a,0)],'ded9c9')
        m.face([p(-3.,a,-.72),p(3.,a,-.72),p(3.,b,-.72),p(-3.,b,-.72)],'b8b2a5')
        for sign1 in (-1,1):
            u=3.*sign1
            m.face([p(u,a,-.72),p(u,b,-.72),p(u,b,.146),p(u,a,.146)],'b1aa9d','fabric')
            lo=b if sign1<0 else max(b,-265.41)
            for y in seq(a,lo,round((a-lo)/2.57)):m.pole(*p(u,y,.12),.051,1.079,'879696',7)
            for h in (.43,.65,.886,1.192):m.rod(p(u,a,h),p(u,lo,h),.047,'a8b2b6')
    for y in (-181.85,-196.56,-218.96,-227.61,-264.78,-268.32):
        for u in (-2.16,2.16):
            m.pole(x+u,y,.067,.425,z(y)-.71,'d3cfbd',12)
            m.pole(x+u,y,z(y)-1.2,.453,.542,'c0beaf',12,.73)
    m.box(x,-269.54,5.69,6.03,.253,.728,'b3b3a8')
    rail(m,(x-3.,-269.46),(x+3.,-269.46),6.41,1.137,'aeb9b4',True)
    from entrances import slim_stair
    slim_stair(m,(-292.01,-267.396),(x+3.,-267.396),3.776,.176,6.406,'c4bdb4','a5b2af')
    reserve(rect(x-3.54,-271.55,x+3.58,-177.55))
    paved(rect(-316.61,-272.,-286.,-263.71))

def practice(sc,m,court,fence,lights,trim):
    # The lawn immediately north of the oval is a separate fenced football pitch.
    cx=28.06;cy=153.68;w=30.25;h=48.18
    pitch=rect(cx-w,cy-h,cx+w,cy+h)
    field=pitch.buffer(3.42,join_style=2)
    m.poly(field,.174,'567163','concrete')
    for j in range(15):
        a,b=cy-h+2*h*j/15,cy-h+2*h*(j+1)/15
        m.poly(rect(cx-w,a,cx+w,b),.192,'627b67' if j%2 else '607963','grass',12)
    m.poly(frame(pitch,.139),.211,'dadaaf')
    m.stroke([(cx-w,cy),(cx+w,cy)],.216,.149,'dedbc7')
    m.arc(cx,cy,.219,8.86,.142,'dedbc7',n=68)
    for s in (-1,1):
        y=cy+h*s
        for a,b in [(17.84,14.89),(9.,5.34)]:
            m.stroke([(cx-a,y),(cx-a,y-b*s),(cx+a,y-b*s),(cx+a,y)],.216,.154,'dedbc7')
        m.arc(cx,y-10.97*s,.22,7.83,.138,'dedabe',-s*pi/2-1.,-s*pi/2+1.,32)
        for side in (-1,1):
            u=cx+side*3.58
            m.pole(u,y,.175,.071,2.46,'d7dbd8',8)
            m.rod((u,y,2.611),(u,y+s*1.96,.21),.041,'e3e5e1')
            lights(m,cx+side*33.91,y+s*3.,16.)
        m.box(cx,y,2.584,7.24,.153,.113,'eeede1')
        m.wall((cx-3.61,y+s*1.92),(cx+3.61,y+s*1.92),.192,2.34,'cfd3c2','net',4.,1.)
    fence(m,*field.bounds,4.65,gate=16.4)
    reserve(field.buffer(1.33))
    from basketball import paint_base
    paint_base(m,(-61.51,116.71,-6.423,212.55))
    for x in (-52.32,-34.01,-15.58):
        for y in (132.81,164.63,196.44):court(m,x,y,'basket',shared=True,trim=trim)
    fence(m,-61.51,116.71,-6.423,212.55,gate=-24.87)
    reserve(rect(-62.,116.,-5.84,212.56))
    sc.poi('湖西足球场',cx,cy,1.,139.,1.6,.6,'运动场','湖西 足球 练习场')
