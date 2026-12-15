"""East Dining 2. The exterior and arrival follow the supplied door photo.

The seating layout past the doors is an interpretation constrained by the
drawing footprint. Use the same fixtures and clear routes in both clients.
All dimensions are metres from the centre of the entrance, facing west.
"""
from math import cos, sin, pi
from shapely.geometry import box
from geometry import tint
from menu_boards import lettering

SEATS = ((2.62,3.25), (2.62,5.96), (2.62,8.67), (2.62,11.38),
         (2.62,14.09), (5.86,8.67), (5.86,11.38), (5.86,14.09))
DEPTH=21.1
SUPPORTS=(7.14,12.71,16.92)
WING=8.66
SOFFIT=3.61

def round_rect(x,y,w,d,r):
    return box(x-w*.5+r,y-d*.5+r,x+w*.5-r,y+d*.5-r).buffer(r,quad_segs=5)

def _shell(m,x,y,side,c):
    # The seat and the back are a single bent, dished shell. Soften the lip,
    # taper the lower spine, and wrap the wings around the sitter.
    contour=[(-.19,.407,.182),(-.212,.423,.198),(-.203,.444,.204),
             (-.128,.451,.209),(.057,.426,.206),(.133,.431,.198),
             (.176,.461,.177),(.197,.524,.16),(.22,.583,.161),
             (.24,.704,.183),(.258,.778,.193),(.259,.804,.177),
             (.27,.811,.169),(.284,.802,.17),(.278,.776,.189),
             (.257,.697,.181),(.238,.578,.156),(.216,.51,.157),
             (.197,.443,.18),(.154,.415,.193),(.065,.404,.199),(-.102,.418,.201)]
    def point(i,k):
        v,h,w=contour[i%len(contour)]
        t=(k/4-1)*side
        wrap=max(0,min(1,(h-.45)/.136))
        return x+w*t,side*(y+v-.066*t*t*wrap),h+.021*t*t*(1-wrap)-.008*t**4*wrap
    for i in range(len(contour)):
        col=c if i<12 else tint(c,.83)
        for k in range(8):
            m.face([point(i,k),point(i,k+1),point(i+1,k+1),point(i+1,k)],col)
    # Close the radiused edges by bridging the outer and inner moulds.
    for k in (0,8):
        for i in range(11):
            ring=[point(i,k),point(i+1,k),point(22-i,k),point(23-i,k)]
            m.face(ring if k else ring[::-1],c)
    for a in (-1,1):
        for b in (-1,1):
            u=x+a*.181;v=side*(y+b*.174)
            m.rod((u,v,.025),(x+a*.126,side*(y+b*.104),.422),.014,'625e54',8,.019)
            m.pole(u,v,.002,.017,.04,'323837',8)
        m.rod((x+a*.131,side*(y-.134),.391),(x+a*.131,side*(y+.14),.391),.022,'625e54',8)

def dining_set(m):
    # Four moulded chairs, a radiused laminated top and two cast T-feet.
    m.prism(round_rect(0,0,1.464,.805,.079),.704,.036,'a27142','d9ae78',bottom=True)
    m.prism(round_rect(0,0,1.453,.793,.076),.74,.005,'f1d6a6','e5d0ae')
    for s in (-1,1):
        x=s*.482
        m.prism(round_rect(x,0,.145,.663,.069),.016,.036,'464c4c','696966')
        m.pole(x,0,.041,.057,.624,'525857',12,.047)
        m.pole(x,0,.053,.072,.025,'959792',12,.059)
        m.pole(x,0,.64,.046,.061,'525857',16,.129)
        for a in (-1,1):
            _shell(m,s*.362,.546+.031*s*a,a,'b56035' if a==s else 'c28a51')
    m.box(0.,0.,.633,1.27,.08,.074,'575753')
    # Table marker and stainless tissue holder.
    m.prism(round_rect(.456,.012,.188,.127,.023),.746,.112,'8b6b4c','f6e9d5')
    m.box(.456,.012,.858,.114,.024,.004,'393633')
    m.face([(.426,.014,.862),(.494,.014,.862),(.489,-.002,.906),(.41,-.004,.897)],'fcf7ec')
    m.face([(.41,-.004,.897),(.489,-.002,.906),(.494,.014,.862),(.426,.014,.862)],'fcf7ec')

def meal(m):
    # Individual dishes and chopsticks in a recessed tray. Position is in
    # table coordinates so the underside touches the worktop.
    m.prism(round_rect(0,0,.397,.284,.031),.002,.016,'60483b','9b6849')
    m.prism(round_rect(0,0,.38,.27,.026),.017,.002,'764632','754731')
    for u,v,r,shade in [(-.064,0,.104,'c48949'),(.1,.033,.059,'e2cead'),(.087,-.071,.041,'749349')]:
        m.pole(u,v,.019,r*.56,.052,'c5cfcb',16,r)
        m.pole(u,v,.068,r+.004,.006,'f1eae2',16)
        m.pole(u,v,.074,r*.88,.003,shade,16)
    for v in (.113,.124):
        m.rod((-.117,v,.025),(.129,v,.025),.003,'d4a66b',6,.005)

def envelope(m,sy):
    # Continue the vestibule slab out to two dining wings. The floor is
    # a single surface, avoiding a physical seam under the door leaves.
    from shapely.ops import unary_union
    lobby=box(-39.01,sy-4.89,-31.22,sy+4.89)
    hall=box(-32.04-DEPTH,sy-WING,-38.47,sy+WING)
    floor=unary_union([lobby,hall])
    m.prism(floor,.056,.566,'938d81',False)
    m.poly(floor,.622,'f0e4cd','salt_granite',4.806)
    for s in (-1,1):
        edge=sy+s*WING
        m.beam((-38.45,sy+s*4.75),(-38.45,edge),.616,.16,4.195,'ddc9af')
        m.beam((-38.45,edge),(-32.04-DEPTH,edge),.616,.16,4.195,'e8dfca')
    m.beam((-32.04-DEPTH,sy-WING),(-32.04-DEPTH,sy+WING),.616,.16,4.195,'c7bca5')

def _ceiling(p):
    # An oval light well over the queue and a continuous centre cove.
    for v,d,w in [(-3.19,6.47,9.42),(-13.72,14.66,17.28)]:
        for s in (-1,1):
            width=w*.5-1.594
            x=(1.594+width*.5)*s
            p.block(x,v,SOFFIT,width,d,.236,'e4dac8')
            p.block(1.598*s,v,SOFFIT-.041,.116,d,.137,'9b7145')
            p.glow(s*1.529,v,SOFFIT+.027,.042,d,.09)
            p.block(1.409*s,v,3.89,.212,d,.03,'af8a5c')
        p.block(0,v,3.927,3.24,d,.072,'f7e8cf')
    for i in range(73):
        v=-.33-.277*i
        span=1.21 if v>-6.5 else 2.93
        for s in (-1,1):
            p.block((1.714+span*.5)*s,v,3.501,span,.054,.12,
                    ('b37d47','bd8b59','c09161','b88758')[i%4])
    for v in (1.01,4.18,7.39,10.6,13.81,17.02):
        p.block(0,-v,3.852,2.82,.139,.078,'514e4b')
        p.glow(0,-v,3.847,2.721,.087,.014,False)
    for v in (3.25,5.96,8.67,11.38,14.09):
        for s in (-1,1):
            for u in ((2.62,5.86) if v>7 else (2.62,)):
                # Bell shades, white diffusers and braided drops.
                x,y=p.p(u*s,-v)
                p.d.pole(x,y,p.h+2.686,.008,.957,'423a33',6)
                for z,r,r2,h,col in [(2.642,.092,.027,.092,'6e5033'),(2.536,.21,.093,.108,'c68545'),
                                       (2.511,.214,.211,.025,'8b5629')]:
                    p.d.pole(x,y,p.h+z,r,h,col,20,r2)
                p.glow(u*s,-v,2.506,.262,.24,.009)

def _counter(p):
    # Return the end panels around the serving line, leaving the service
    # opening clear between a dark kick plate and a projecting stone lip.
    for j,(u,item,title,col) in enumerate([(-5.41,6,'广式烧味','96372b'),(0,7,'汤粉面档','234d46'),(5.41,8,'风味小炒','96532c')]):
        p.block(u,-19.006,.003,5.206,1.131,.902,'956539',True)
        p.block(u,-18.429,.054,5.188,.047,.107,'524938')
        p.block(u,-18.953,.916,5.367,1.426,.081,'d9d0bb',mat='ceramic')
        p.block(u,-18.313,1.018,5.303,.081,.073,'aaa9a3',mat='extrusion')
        for k in range(57):
            p.block(u-2.52+k*.09,-18.418,.163,.049,.069,.749,'c29664')
        p.block(u,-19.153,2.116,5.366,1.906,1.496,'b97d48')
        p.block(u,-18.185,2.188,5.302,.071,1.322,col)
        lettering(p,title,u,-18.138,2.638,1.86,.448,'fff0cd')
        lettering(p,'0'+str(j+1),u-2.197,-18.136,2.683,.391,.312,'edc896')
        p.glow(u,-18.238,2.112,5.172,.187,.034)
        p.glow(u,-18.138,3.46,5.169,.039,.03)
        # Different service bays, menu strips, metal hot wells, glass guards.
        p.menu(u+1.863,-18.114,2.261,1.132,1.164,item,caption=False,border=True)
        for t in (-1,1):
            p.block(u+t*2.51,-18.33,.994,.076,.162,1.198,'888581',mat='extrusion')
            p.rod((u+t*2.452,-18.69,1.381),(u+t*2.452,-18.31,1.781),.019,'acb1af')
        p.pane(u,-18.48,1.52,4.979,.572,False)
        p.block(u,-18.442,1.511,4.972,.057,.039,'b9bdb8',mat='extrusion')
        for i in range(9):
            x=u-2.097+i*.514
            p.block(x,-18.73,1.002,.454,.385,.061,'797d76',mat='extrusion')
            p.block(x,-18.73,1.061,.418,.344,.005,('be7c38','8a9248','e6d1a2','bd6b38')[(i+j)%4])
        for a in (-1.778,1.778):
            p.block(u+a,-18.325,1.019,.239,.176,.033,'323434')
            p.rod((u+a,-18.351,1.03),(u+a,-18.33,1.304),.027,'505057',10)
            p.block(u+a,-18.332,1.226,.239,.044,.178,'393938')
            p.block(u+a,-18.308,1.241,.215,.009,.148,'184355')
            p.glow(u+a,-18.301,1.362,.178,.006,.009,False)
        for i in range(3):
            x=u-1.497+i*1.495
            if i==1:
                p.menu(x,-20.88,1.147,1.381,.719,item,border=True)
            else:
                p.block(x,-20.89,1.059,1.437,.051,.896,'655f57')
                for row in range(4):
                    p.block(x,-20.77,1.075+.211*row,1.423,.289,.031,'b1afaa',mat='extrusion')
                    for q in range(3+(i==2)):
                        a=x-.391+.303*q
                        xx,yy=p.p(a,-20.73)
                        for b in range(2+(j+q+row)%5):
                            p.d.pole(xx,yy,p.h+1.107+.211*row+.021*b,.076,.028,'ded8c9',9,.093)
            p.block(x,-20.563,.017,1.242,.63,.898,'83817b')
    for s in (-1,1):
        p.block(8.423*s,-19.349,.01,.555,2.875,3.644,'a77a51',True)

def fit(p):
    _ceiling(p)
    _counter(p)
    for s in (-1,1):
        # Tile joints die into the oak skirting at the wing walls.
        for u,v,d in [(4.631,-3.21,6.32),(8.534,-12.389,11.913)]:
            p.block(u*s,v,.006,.071,d,.116,'665244')
            p.block(u*s,v,.123,.057,d,1.034,'bc9367')
            p.block(u*s,v,1.159,.086,d,.048,'77553b')
            for j in range(round(d/.371)):
                p.block((u-.032)*s,v-d*.5+j*.371,.132,.009,.01,1.023,'98704c')
        for depth in SUPPORTS:
            x,y=p.p(4.328*s,-depth)
            p.m.column(x,y,p.h,.236,4.183,'stucco',1.,24)
            p.d.pole(x,y,p.h+.006,.25,.149,'66615a',24)
            p.d.pole(x,y,p.h+1.15,.253,.036,'926945',24)
            for i in range(21):
                t=i*pi*2/21
                p.d.pole(x+.235*cos(t),y+.235*sin(t),p.h+.135,.027,1.017,'be925d',6)
        for i,(x,depth) in enumerate(SEATS):
            p.fit(dining_set,x*s,-depth,0)
            # Structural seat and trestle remain physical in both tiers.
            p.block(x*s,-depth,.664,1.412,.772,.04,'816748',True)
            for t in (-1,1):
                for a in (-1,1):
                    p.block(x*s+a*.362,-depth+.541*t,.386,.344,.289,.03,'774c36',True)
                p.block(x*s+.482*t,-depth,.041,.064,.064,.634,'50524e',True)
            if (i*5+s)%4==1:
                p.fit(meal,x*s-.302,-depth+.159,.745,.061*s)
    # Recessed acoustic panels and upper fan coils on the two long walls.
    # The bronze tracks and ribbed pilasters follow the actual wall returns.
    from frontage import Front,NORTH,SOUTH
    for side in (-1,1):
        for u,v,n in ((4.623,-3.21,2),(8.523,-12.42,4)):
            end=Front(p.m,p.d,*p.p(side*u,v),SOUTH if side>0 else NORTH,p.h)
            for i in range(n):
                x=(i-(n-1)*.5)*2.832
                end.block(x,.016,1.382,2.518,.085,1.782,'ad8151')
                end.block(x,.062,1.428,2.423,.047,1.683,'696352')
                end.block(x,.087,1.441,2.402,.012,1.652,'e0cfae')
                if (i+side+n)%3==1:
                    end.menu(x,.101,1.541,2.199,1.415,(i+side)%3+6,caption=False)
                else:
                    for j in range(17):
                        end.block(x-1.101+j*.137,.101,1.449,.078,.054,1.628,'b89367')
                if i%2==0:
                    end.block(x,.198,3.127,1.663,.41,.373,'dfd9cc')
                    end.block(x,.409,3.173,1.538,.047,.108,'474c4b')
                    for j in range(3):
                        end.block(x,.445,3.178+j*.035,1.513,.032,.01,'b5b4ac')
    for j in range(-10,11):
        v=-12.409 if abs(j)>=6 else -9.207
        p.block(.801*j,v,.0003,.004,11.9 if abs(j)>=6 else 18.33,.0011,'b5ac9e')
    for j in range(1,23):
        p.block(0,-j*.801,.0003,9.3 if j<=8 else 17.141,.005,.001,'b2a898')
    p.slab(0.,-.881,.014,2.55,1.243,'777a75',.012)
