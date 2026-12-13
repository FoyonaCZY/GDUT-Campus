"""Pink trumpet-tree walk near Teaching 6.

Two instanced trees, four procedurally drawn flower clusters and a slender,
mostly bare branch structure. This is the flowering-season appearance.
"""
from architecture import *
from textures import folder,materials
from PIL import Image,ImageDraw
from entrances import slim_stair

AXIS=168.21

def blossoms():
    key='trumpet'
    materials[key]={'name':'紫风铃花序','double':True,'cut':True,'tex':'pink_bells.png','rough':.83}
    side=368
    atlas=Image.new('RGBA',(side*2,side*2),(197,75,144,0))
    draw=ImageDraw.Draw(atlas)
    # Radiating long trumpet throats with pale, ruffled, five-part corollas.
    rng=random.Random(487207)
    for quadrant in range(4):
        x0=side*(quadrant%2+.5)
        y0=side*(quadrant//2+.5)
        bunch=[]
        for a in range(13):
            theta=2*pi*(a/13+.0025*quadrant)+rng.uniform(-.18,.18)
            length=rng.uniform(35.,91.)
            x=x0+cos(theta)*length;y=y0+sin(theta)*length
            draw.line((x0,y0,x,y),'#7a4f44',5)
            if rng.random()>.6:
                draw.polygon([(x,y),(x+14,y-17),(x+28*cos(theta),y+62*sin(theta)),(x-3,y+12)],'#98a443')
            for i in range(6):
                ang=theta+rng.uniform(-1.4,1.4)
                L=rng.uniform(21,54)
                u,v=cos(ang),sin(ang)
                w=rng.uniform(6,11)
                X=x+u*L;Y=y+v*L
                c=rng.choice(['#a63471','#ab4584','#c45093','#9c2e67'])
                draw.polygon([(x-v*3,y+u*3),(x+v*3,y-u*3),(X+v*w,Y-u*w),(X-v*w,Y+u*w)],fill=c)
                bunch.append((X,Y,w*1.56,ang))
        rng.shuffle(bunch)
        for x,y,r,a in bunch:
            val=rng.uniform(.79,1.2)
            for j in range(5):
                t=a+1.257*j
                w=rng.uniform(.52,.82)*r
                u=x+.72*r*cos(t);v=y+.72*r*sin(t)
                c=tuple(min(255,int(q*val*rng.uniform(.91,1.09))) for q in (251,128,193))+(255,)
                draw.ellipse((u-w,v-w,u+w,v+w),c)
                draw.line((x,y,u,v),'#d26199',2)
            draw.ellipse((x-4,y-4,x+4,y+4),rng.choice(['#ebc080','#98134d','#ffccd6']))
    atlas.save(folder/'pink_bells.png',optimize=True)
    return key

def specimen(sc,k):
    rng=random.Random(9923+k)
    m=Mesh('09 绿化','紫风铃木原型'+str(k))
    m.pole(0,0,-.046,.169,1.32,'ecebe3',12,.118)
    m.column(0.,0.,1.266,.123,1.59,'stem',.682,10)
    def bud(p,r):
        cell=rng.randrange(4)
        for j in range(3):
            a=j*pi/3+rng.uniform(-.157,.157)
            slope=rng.uniform(.18,.62) if j else rng.uniform(.8,1.38)
            def q(x,y):
                return (p[0]+r*(x*cos(a)-sin(a)*y*sin(slope)),p[1]+r*(x*sin(a)+cos(a)*y*sin(slope)),
                        p[2]+r*y*cos(slope))
            m.tile([q(-1,-1),q(1,-1),q(1,1),q(-1,1)],rng.choice(['ffe8ee','fff5fd','ffffff','ffdeef']),
                   'trumpet',.5,.5,(cell%2)*.5,(cell//2)*.5)
    for j in range(10):
        a=j*2.4+rng.uniform(-.31,.31)
        span=2.79-.163*j+rng.uniform(-.42,.412)
        z=4.71+.237*j+rng.uniform(-.29,.49)
        root=(0.,0.,1.868+j*.113)
        mid=(cos(a)*span*.53,sin(a)*span*.53,z*.687)
        tip=(cos(a+.13)*span,sin(a+.15)*span,z)
        m.rod(root,mid,.063,'625553',6,.042)
        m.rod(mid,tip,.043,'5d4e46',5,.024)
        for i in range(5):
            angle=a+(-1 if i%2 else 1)*rng.uniform(.47,1.56)
            start=at(mid,tip,(i+.27)/5.)
            d=rng.uniform(.716,1.396)
            end=(start[0]+d*cos(angle),start[1]+d*sin(angle),start[2]+rng.uniform(.18,1.204))
            m.rod(start,end,.027,'4e4043',5,.015)
            for b in (-1,0,1):
                ang=angle+b*1.063
                reach=rng.uniform(.248,.679)
                shoot=at(start,end,.67 if b else .943)
                head=(shoot[0]+reach*cos(ang),shoot[1]+reach*sin(ang),shoot[2]+rng.uniform(.08,.51))
                m.rod(shoot,head,.014,'554242',4,.008)
                if rng.random()>.11:bud(head,rng.uniform(.218,.439))
            bud(end,rng.uniform(.216,.387))
    return sc.finish(m,True)

def walk(sc):
    blossoms()
    models=[specimen(sc,k) for k in range(2)]
    m=Mesh('02 教学楼','教六旁 · 紫风铃花径')
    # The measured walkway width is estimated from five rows of square slabs.
    side=AXIS
    garden=rect(146.44,-61.395,187.83,-38.52)
    m.surface(garden,.17,'lawn','b2ec9c')
    m.surface(rect(side-1.358,-67.59,side+1.358,-34.73),.182,'walk','dddcd6')
    for u in (-1,1):
        m.box(side+1.369*u,-51.25,.167,.116,32.91,.047,'e5e3db')
    # Subtle grout lines stay aligned with the border.
    for sy in seq(-66.96,-35.64,58):
        m.box(side,sy,.185,2.643,.009,.003,'73747a')
    for k in (-1.5,-.5,.5,1.5):
        m.box(side+k*.536,-51.26,.185,.01,32.64,.005,'76767c')
    rng=random.Random(1306)
    for delta in (-8.38,-3.12,3.12,8.38):
        for j in range(4):
            x=side+delta+rng.uniform(-.23,.23)
            y=-41.24-5.96*j+rng.uniform(-.36,.36)
            size=rng.uniform(.887,1.064)
            m.poly(disk(x,y,rng.uniform(.41,.62),7),.183,'9c805f','concrete',3.41)
            sc.place(models[(j+int(delta>0))%2],'09 乔木','花木',x,y,.178,rng.uniform(0,2*pi),size,size*rng.uniform(.968,1.012))
            for i in range(24):
                sx=x+rng.uniform(-2.42,2.42);sy=y+rng.uniform(-2.6,2.6)
                if garden.contains(Point(sx,sy)):
                    m.box(sx,sy,.192,.038,.051,.012,rng.choice(['b86a82','e39dbd','de99be']),angle=rng.uniform(0.,3.14))
    # Sun deck, light columns and an open passage into the courtyard.
    m.prism(rect(146.02,-65.28,188.17,-62.19),3.793,.462,'9ca476','d9d4c5',bottom=True)
    for u in (146.54,153.16,159.61,164.75,171.66,178.78,187.77):
        m.box(u,-62.79,.152,.566,.591,3.692,'e8e4d3')
        m.box(u,-63.61,3.58,.448,3.297,.256,'dedccc')
    for v in (.247,.525,.79,1.046):m.box(167.1,-62.255,4.233+v,42.06,.067,.068,'688a75')
    for u in seq(146.14,188.05,18):m.box(u,-62.22,4.25,.073,.091,1.12,'656f5b')
    slim_stair(m,(149.5,-60.97),(160.03,-60.97),2.24,.172,4.245,'cac7bf','c2c6ba')
    m.prism(rect(159.95,-63.21,162.04,-59.84),3.85,.408,'c7c5af','d1cebc',bottom=True)
    for xx in [160.21,161.8]:m.box(xx,-60.32,.157,.422,.487,3.81,'d9d4c3')
    m.surface(rect(166.53,-85.06,169.91,-66.98),.178,'walk')
    reserve(garden.buffer(.82))
    sc.finish(m)
    sc.poi('教六紫风铃花径',side,-49.71,3.59,24,.044,.182,'教学区','紫花风铃木 紫风铃 教六 教六花径 花道')

def bicycles(sc,yellow):
    # Kept off the centre path.
    sc.place(yellow,'11 单车与停车','单车',AXIS-1.79,-47.86,.211,pi,.988)
    rng=random.Random(408)
    for sx,sy,count,rot in [(183.05,39.14,7,0),(236.59,39.03,15,0),
                             (279.3,116.72,11,pi/2),(279.32,130.05,8,pi/2),
                             (279.5,152.61,8,pi/2),(279.34,165.99,10,pi/2),
                             (147.69,-62.44,7,0),(186.89,-61.59,5,0)]:
        for i in range(count):
            x=sx+cos(rot)*i*.677+rng.uniform(-.086,.079)
            y=sy+sin(rot)*i*.677+rng.uniform(-.093,.097)
            sc.place(yellow,'11 单车与停车','单车',x,y,.217,rot+pi*.5+rng.uniform(-.227,.212),rng.uniform(.944,1.052))
