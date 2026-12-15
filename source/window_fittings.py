"""Near window profiles in metres. Horizontal scaling follows each CAD bay."""

from functools import lru_cache
from math import sin, cos, pi

SASH='788384'
GASKET='4a5659'
CAP='d7d3c5'

def sash(m,x,z,width,height,depth=.094):
    """Sweep one stepped section around four mitred corners of a window."""
    # Rings run in the x/z plane, +y out of the building. Recess the pane
    # stop and its seal behind the rounded nose of the outer extrusion.
    section=[(-.032,.002,SASH),(-.032,depth-.007,SASH),
             (-.029,depth-.002,'97a19e'),(-.024,depth,'aeb6b2'),
             (.008,depth,SASH),(.014,depth-.004,'636f72'),
             (.014,depth-.021,GASKET),(.026,depth-.021,SASH),
             (.026,depth-.037,GASKET),(.037,depth-.041,GASKET),
             (.037,.003,SASH)]
    def ring(inset,y):
        radius=width*.5-inset
        return [(x-radius,y,z+inset),(x+radius,y,z+inset),
                (x+radius,y,z+height-inset),(x-radius,y,z+height-inset)]
    for (i,y,c),(ii,yy,_) in zip(section,section[1:]+section[:1]):
        a=ring(i,y);b=ring(ii,yy)
        for j in range(4):
            m.face([a[j-1],b[j-1],b[j],a[j]],c)

def sill(m,x,z,width,reach):
    """Stone stool with sloped top, folded edge, undercut and drip groove."""
    r=reach
    profile=[(.004,.03),(r-.017,.012),(r-.005,.009),(r,.002),(r,-.026),
             (r-.008,-.034),(r-.029,-.034),(r-.035,-.022),(r-.042,-.034),
             (.004,-.034)]
    for (a,b),(c,d) in zip(profile,profile[1:]+profile[:1]):
        points=[(x+width*s*.5,y,z+v) for s,y,v in [(-1,a,b),(-1,c,d),(1,c,d),(1,a,b)]]
        m.face(points,'716f67' if b==-.022 else CAP if b>=0 else 'a09a8f')
    for side in (-1,1):
        # The end grain returns around the lip without extending into the sash.
        m.box(x+side*(width/2-.007),r*.5,z-.034,.015,r,.048,'bbb5aa')
    for offset in (-.33,.33):
        m.box(x+width*offset,r-.001,z-.019,.055,.004,.009,'565a59')


def dorm(m):
    # x positive is right when facing the balcony. Handedness is the
    # reverse of the wall parameter running along the building polygon.
    sash(m,1.259,.089,1.064,2.938)
    m.box(1.249,.077,1.697,1.053,.083,.045,SASH)
    m.box(.858,.132,1.491,.139,.073,.032,'c9c1ad')
    m.box(.821,.101,1.446,.04,.091,.136,GASKET)
    m.box(1.252,.196,.064,1.198,.429,.057,'aea99a')
    sash(m,-.367,1.09,2.022,1.872)
    sill(m,-.367,1.057,2.154,.305)
    for x in (-.695,-.027):m.box(x,.043,1.11,.038,.08,1.823,SASH)
    m.box(-.362,.069,2.019,2.061,.065,.043,SASH)
    for x in (-1.072,.267):m.box(x,.099,1.468,.022,.049,.204,'a9afac')
    m.pole(-1.706,.092,.066,.064,3.209,'a6a89e',12)
    for h in (.489,2.671):
        m.pole(-1.706,.092,h,.079,.044,'7d857f',12)
        m.box(-1.706,.038,h+.005,.204,.061,.033,'6d7672')

def condenser_rack(m):
    # Thin return, support brackets, copper and condensate pipes and cage.
    for x in (-.341,.341):
        m.box(x,-.219,-.06,.06,.534,.059,'757e7e')
        m.box(x,-.442,-.204,.052,.061,.407,'7d8787')
        m.rod((x,-.43,-.188),(x,.013,-.056),.021,'747d77',5)
    m.box(0,.006,.636,1.017,.049,.032,'efeee2')
    for y in (.043,.065):
        m.rod((-.441,-.109,y),(-.813,-.118,y),.016,'b4bbb3',5)
        m.rod((-.813,-.118,y),(-.876,-.236,-.143),.015,'a0a8a2',5)
    # Grille protrudes in front of the baked motor image.
    for z in (.179,.329,.486):m.box(.143,.012,z,.538,.016,.008,'acafa6')
    for i in range(9):
        x=(i-4)*.057
        m.box(.143+x,.015,.329,.009,.019,2*(.252**2-x*x)**.5,'bdc3bd')
    m.rod((.142,.013,.327),(.142,.035,.327),.046,'bac2ba',8)
    for h in (.128,.171,.214):m.box(-.308,.014,h,.178,.013,.017,'818886')

def classroom(m):
    sash(m,.013,.978,3.371,2.748)
    for x in (-.866,-.014,.838):
        m.box(x,.055,.976,.045,.11,2.748,SASH)
    for z in (1.873,2.806):
        m.box(.013,.067,z,3.354,.097,.043,SASH)
        m.box(.013,.113,z+.003,3.337,.028,.018,'b3c0be')
    sill(m,.013,.908,3.524,.385)
    for x in (-1.463,.747):
        m.box(x,.099,1.317,.026,.054,.217,'bbc1be')
    m.box(1.688,.085,.053,.157,.225,3.962,'c3c0b7')

def fanlight(m):
    # A top-hung projecting pane, with a sloped chamfered lower edge.
    for s in (-1,1):
        a=(s*.399,.092,3.689);b=(s*.399,.437,2.918)
        m.rod(a,b,.026,'748182',6)
        m.rod((s*.397,.087,3.06),(s*.397,.382,3.071),.013,'9da5a0',5)
    m.box(0,.442,2.894,.834,.052,.049,'a5acab')
    m.face([(.396,.431,2.931),(-.396,.431,2.931),(-.396,.095,3.677),(.396,.095,3.677)],'54717d','fabric')

def drain_head(m):
    m.rod((0,0,.204),(0,0,1.424),.069,'939991',7)
    m.rod((0,0,1.416),(0,-.242,1.57),.069,'a5a99f',7)
    for z in (.211,1.326):
        m.pole(0,0,z,.089,.043,'717b77',8)
        m.box(0,-.097,z,.187,.199,.044,'838b82')
    m.rod((0,0,.22),(0,.081,.114),.069,'969c92',7)
    m.rod((0,.079,.117),(0,.231,.072),.069,'a9aca4',7)
    m.rod((0,.23,.072),(0,.24,.069),.052,'3f4c48',7)


# A shared prototype per dyed fabric. The softened edge closes under the rod
# and both suspension straps connect to the new underside of the slab.
@lru_cache
def linen(colour):
    def build(m):
        for x in (-.408,.408):
            m.pole(x,0.,2.389,.009,.561,'7d8585',7)
            m.pole(x,0.,2.90,.037,.044,'848985',10)
        m.rod((-.436,0.,2.411),(.436,0.,2.411),.016,'9b9a96',10)
        for x in (-.271,.256):
            m.rod((x,-.02,2.372),(x,.031,2.469),.009,'9e8660',7)
        def point(i,j):
            t=i/27
            f=j/12
            d=abs(2*f-1)
            x=(t-.5)*(.671+.027*d)
            y=.024*cos(f*pi)+d*(.029*sin(25*t+f)+.012*sin(45*t))
            z=2.438-d*((.832 if f<.5 else .604)+.027*sin(6*t)+.014*cos(15*t))
            return (x,y,z)
        for i in range(27):
            for j in range(12):
                face=[point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)]
                m.face(face,colour if j not in (0,11) else 'd0cebf','fabric')
    build.__name__='linen_'+colour
    return build
