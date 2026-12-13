"""Near window profiles in metres. Horizontal scaling follows each CAD bay."""

SASH='788384'
GASKET='4a5659'
CAP='d7d3c5'

def sash(m,x,z,width,height,depth=.094):
    """Return lip and gasket inside a recessed frame."""
    for s in (-1,1):
        u=x+s*width*.5
        m.box(u,depth*.5,z,.051,depth,height,SASH)
        m.box(u-s*.036,depth*.683,z+.011,.017,depth*.371,height-.023,GASKET)
        h=z+height*(s+1)*.5
        m.box(x,depth*.5,h-.021,width+.03,depth,.05,SASH)
        m.box(x,depth*.914,h-.031,width-.01,.018,.017,'b8c0bb')

def dorm(m):
    # x positive is right when facing the balcony. Handedness is the
    # reverse of the wall parameter running along the building polygon.
    sash(m,1.259,.089,1.064,2.938)
    m.box(1.249,.077,1.697,1.053,.083,.045,SASH)
    m.box(.858,.132,1.491,.139,.073,.032,'c9c1ad')
    m.box(.821,.101,1.446,.04,.091,.136,GASKET)
    m.box(1.252,.196,.064,1.198,.429,.057,'aea99a')
    sash(m,-.367,1.09,2.022,1.872)
    m.box(-.369,.136,1.027,2.154,.346,.089,'c0baab')
    m.box(-.368,.271,1.106,2.172,.087,.027,'ded9c7')
    m.box(-.368,.299,1.02,2.154,.027,.017,'8e9086')
    for x in (-.695,-.027):m.box(x,.043,1.11,.038,.08,1.823,SASH)
    m.box(-.362,.069,2.019,2.061,.065,.043,SASH)
    for x in (-1.072,.267):m.box(x,.099,1.468,.022,.049,.204,'a9afac')
    m.box(-1.706,.071,.066,.098,.155,3.209,'a6a89e')
    for h in (.489,2.671):
        m.box(-1.701,.074,h,.154,.201,.043,'7d857f')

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
    m.box(.013,.163,.871,3.523,.385,.118,'c5bfae')
    m.box(.013,.343,.971,3.533,.079,.043,'e1dcc9')
    m.box(.016,.352,.858,3.52,.053,.019,'838680')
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
