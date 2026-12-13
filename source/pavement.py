"""Repeatable outdoor details, keyed to the eaves and paving in the walks."""
from geometry import sin,cos,pi,tint,seq
import random

def compressor(m):
    """Roofed condenser, double bank of fans and a welded grille."""
    for x in (-.393,.393):
        m.box(x,0,0,.121,.762,.087,'646968')
        m.box(x,0,.084,.102,.68,.124,'85887f')
    m.box(0,0,.183,1.019,.682,1.654,'c1c3bc')
    m.box(0,.338,.291,.905,.026,1.421,'485456')
    for z in (.631,1.366):
        m.rod((0,.346,z),(0,.364,z),.345,'323b3d',18)
        for i in range(5):
            a=i*2*pi/5
            def p(da,r):return (r*cos(a+da),.368,z+r*sin(a+da))
            m.face([p(.1,.044),p(.51,.064),p(.821,.297),p(.175,.324)],'636f6b','fabric')
        m.rod((0,.361,z),(0,.388,z),.088,'8f9692',9)
    for x in seq(-.446,.446,15):m.box(x,.397,.291,.012,.018,1.419,'89928f')
    for z in seq(.296,1.69,17):m.box(0,.4,z,.918,.021,.012,'949998')
    m.box(0,.41,1.031,.93,.026,.03,'c2c8c5')
    m.box(0,0,1.803,1.071,.748,.086,'9a9d98')
    m.box(0,0,1.884,1.001,.689,.051,'d4d7cf')
    m.box(.246,.35,1.766,.25,.015,.069,'67869c')
    for x in (-.518,.518):
        for z in (1.619,1.574,1.529,1.484):m.box(x,0,z,.021,.453,.021,'7f827c')

def bricks(m):
    # One 0.98 × 0.52 m repeat. Alternate courses overlap a quarter brick.
    rng=random.Random(176)
    for j in range(4):
        for i in range(3):
            w=.213
            colour=rng.choice(['9c4f38','a35a44','b06d53','97503c','a25843','854b3c'])
            x=-.41+i*.3267+.087*(j%2)
            m.box(x,-.072,.13*j,w,.153,.122,colour,tint(colour,1.19))
            m.box(x,-.083,.13*j+.121,w-.012,.118,.009,'6b5143')

def leaf_fall(m):
    """Small clusters of curled fallen leaves. Z=0 is a dry paving joint."""
    rng=random.Random(612)
    for j in range(23):
        x=rng.uniform(-.916,.892);y=rng.uniform(-.631,.71)
        a=rng.random()*pi*2
        l=rng.uniform(.037,.081);w=l*rng.uniform(.31,.56)
        def p(u,v,h):
            return (x+l*u*cos(a)-w*v*sin(a),y+l*u*sin(a)+w*v*cos(a),.002+h)
        c=rng.choice(['8b643c','73503b','977441','a7804c','a88d42','727442','584833'])
        tip=p(1,0,rng.uniform(.004,.022));base=p(-1.05,0,.005);fold=p(.04,0,.004)
        for s in (-1,1):
            side=p(-.183,s,rng.uniform(.008,.023))
            m.face([base,side,fold],c,'fabric')
            m.face([fold,side,tip],tint(c,1.18),'fabric')
        m.face([p(-1.37,-.046,.004),p(-.181,.024,.007),p(-.112,-.04,.006)],'72523c','fabric')

def cover(m):
    m.pole(0,0,0,.351,.007,'6c6b63',24)
    m.pole(0,0,.006,.331,.005,'383e3b',24)
    for i in range(13):
        q=.043*(i-6);d=(.3**2-q*q)**.5
        for s in (-1,1):
            m.box(q,d*.51*s,.012,.023,d*.93,.009,'5c6059')
    for rad in (.309,.249,.061):m.arc(0,0,.022,rad,.011,'797a6c',n=24)
    m.pole(0,0,.016,.064,.009,'62685f',12)

def rail_section(m):
    # One metre, flat black steel uprights with paired rails at the top.
    for x in seq(-.455,.455,7):
        m.box(x,0,0,.025,.028,1.697,'354042')
        m.pole(x,0,1.697,.023,.056,'333b3d',4,.004)
    for z in (.094,1.394,1.542):m.box(0,0,z,1.0,.047,.031,'364043')

def furniture_bin(m):
    m.pole(0,0,0,.196,.487,'42494b',12,.234)
    m.pole(0,0,.48,.254,.061,'333738',12)
    m.pole(0,0,.539,.204,.012,'202525',12)

def drain(m):
    m.box(0,0,0,.143,1.,.011,'67695f')
    for y in seq(-.48,.48,16):m.box(0,y,.011,.113,.03,.005,'383c39')
    for x in (-.069,.069):m.box(x,0,.011,.01,1.,.007,'878579')

def planter_tile(m):
    """Shorter tufts at the top of the kerb, taller blades inside the bed."""
    rng=random.Random(451)
    for j in range(68):
        x=rng.uniform(-.476,.481);y=rng.uniform(-.46,.46)
        c=rng.choice(['62803a','73923f','587439','728842','445e30'])
        for i in range(3):
            a=rng.random()*pi*2
            w=.009
            r=rng.uniform(.021,.098);h=rng.uniform(.041,.134)
            m.face([(x-w*cos(a),y-w*sin(a),0),(x+w*cos(a),y+w*sin(a),0),
                    (x+r*sin(a),y-r*cos(a),h)],c,'leaves')
