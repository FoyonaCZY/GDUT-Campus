"""Surveyed dining hall perimeter.

The emblem high over the north-west balcony and the glazed entrance near
Door 3 are on different corners. The eastern incline is a separate deck.
"""
from frontage import *
import pavement
import shop_fittings as gear
from PIL import Image, ImageDraw
from textures import folder,materials
import math

def textures():
    if 'brick_vents' in materials:return
    # A glazing sheet behind real return bricks. Tinted light is visible
    # between successive rows even under the deep perimeter balcony.
    materials['brick_vents']=dict(name='西三砖洞背光',rough=.364)
    # Groups of small warm lamps hanging from the outer ridge.
    rng=random.Random(71493)
    glow=Image.new('RGBA',(512,192),(255,221,169,0))
    p=ImageDraw.Draw(glow)
    for j in range(32):
        x=j*16+8
        h=rng.randint(48,180)
        p.line((x,0,x+1,h),(173,149,110,119),1)
        for y in range(rng.randrange(4,25),h,27):
            r=rng.choice((2,3,3,4))
            p.ellipse((x-r,y-r,x+r,y+r),fill=(255,rng.randint(192,228),rng.randint(122,169),255))
    glow.save(folder/'ramp-lights.png')
    materials['ramp_lights']=dict(name='绿棚串灯',rough=.48,cut=True,double=True,tex='ramp-lights.png')

def vents(f,u,v,z,w,h):
    # Individual pierced units rather than a full opaque wall with a decal.
    nx,ny=round(w/.98),round(h/.52)
    sw=w/(nx*.98);sh=h/(ny*.52)
    f.block(u,v-.222,z,w,.079,h,'84644d',True,mat='brick_vents')
    for j in range(ny):
        for i in range(nx):
            f.fit(pavement.bricks,u-w/2+(i+.5)*w/nx,v,z+j*h/ny,scale=sw,height=sh)
    f.block(u,v-.049,z-.093,w,.282,.112,'854c3a',True)
    f.block(u,v-.049,z+h,w,.282,.073,'965c46',True)

def icicle(m):
    """Short clusters of staggered white LEDs along the canopy, not point lights."""
    rng=random.Random(733)
    for i in range(19):
        x=(i-9)*.137
        length=rng.uniform(.187,.599)
        y=.021*cos(i*.789)
        m.box(x,y,-length,.005,.006,length,'928f7d')
        for j in range(max(1,int(length/.094))):
            z=-.064-j*.093+rng.uniform(-.018,.019)
            r=rng.uniform(.012,.022)
            # Crossed diffusers ensure the strings read along an oblique ramp.
            for dx,dy in ((r,0),(0,r)):
                p=[(x-dx,y-dy,z),(x,y,z-r*1.41),(x+dx,y+dy,z),(x,y,z+r)]
                c=rng.choice(('faf5e8','f8eadf','fff9f1','e8dee0'))
                m.face(p,c,'west_strip');m.face(p[::-1],c,'west_strip')

def ramp_return(m,d,p,span,half):
    # Deep plastered edge, sill, inset joints and a dark drip groove. The
    # walking line below remains outside the rising side of the slab.
    for i in range(15):
        a=span*i/15;b=span*(i+1)/15
        bottom=lambda v:max(-.694,.166-p(half,v)[2])
        ps=[p(half+.006,v,h) for v,h in ((a,bottom(a)),(b,bottom(b)),(b,-.037),(a,-.037))]
        d.tile(ps,'d6d6c9','west_stucco',.471,.487,.117*(i%7),.231)
        d.rod(p(half+.022,a,-.047),p(half+.022,b,-.047),.026,'807c6a',7)
        d.rod(p(half+.024,a,-.114),p(half+.024,b,-.114),.011,'68665c',6)
        for s in (-1,1):
            x,y,z=p(s*1.335,(a+b)*.5,2.499)
            d.fitting(icicle,x,y,z,pi*.5+.03)
        if i%3==0:
            d.rod(p(-1.391,a,2.51),p(1.391,a,2.51),.013,'878a81',6)
            d.fitting(icicle,*p(0,a,2.489),0.,.897,.749)
    for v in seq(0,span,30):
        d.rod(p(half-.118,v,.019),p(half+.047,v,.019),.025,'777f81',7)
        d.rod(p(half+.023,v,.017),p(half+.023,v,1.079),.021,'c4cac5',7)
    for j in range(9):
        v=j*.916
        a=p(half,v);b=p(half,v+.917)
        m.face([(a[0],a[1],.162),(b[0],b[1],.162),b,a],'969785')

def lower_wall(m,d):
    # Cool metal grille, service lines and compressors below the angled gallery.
    for i,(x,y) in enumerate(((-499.379,-341.51),(-499.351,-337.238),(-499.337,-335.381))):
        d.fitting(pavement.compressor,x,y,.189,-pi/2,.887)
        d.box(x+.334,y,.209,.051,.957,.052,'7a7772')
        d.pole(x+.121,y+.544,.16,.057,3.982,'8c948e',8)
        for dz in (1.014,2.518,3.85):
            d.pole(x+.121,y+.544,dz,.069,.041,'555e57',8)
        d.box(x+.054,y-.331,.197,.358,.139,.089,'565b58')
    # Recessed dark service strip and narrow coved threshold.
    for x1,y1,x2,y2 in [(-495.217,-342.4,-495.787,-332.224),
                          (-495.787,-332.224,-496.16,-328.392)]:
        d.beam((x1,y1),(x2,y2),.178,.104,.035,'59534c')
        d.beam((x1+.05,y1),(x2+.05,y2),.188,.018,.021,'bcb6af')
    for x in [-499.58,-497.68]:
        d.box(x,-330.201,4.381,.138,4.591,.064,'b0afa7')
    for y in (-380.743,-377.113,-372.772):
        d.stroke([(-493.81,y),(-492.046,y),(-492.046,y+1.588)],.164,.044,'d2af65')

def brick_reveals(f,num):
    # A full-width horizontal brick return, the narrow blue signs on piers,
    # a suspended closer over each leaf and a recessed stainless sill.
    for u in (-1.568,-.52,.52,1.568):
        f.block(u,.264,2.271,.275,.061,.045,'798582',mat='extrusion')
        f.rod((u-.063,.312,2.297),(u+.154,.362,2.403),.01,'777f79')
        f.block(u,.247,.091,.993,.046,.081,'536061',mat='extrusion')
        for h in (.351,1.789,2.218):
            f.block(u-.487,.262,h,.026,.023,.077,'90968c')
    for u in (-2.386,2.386):
        f.block(u,.419,1.181,.19,.016,.286,'415863')
        for k in range(3):f.block(u,.433,1.255+.061*k,.149,.009,.011,'dbd9cf')
    if num==3:
        f.block(-2.462,.442,.912,.119,.154,.113,'95866c',mat='extrusion')
        for u in (-4.17,4.181):f.block(u,.206,.072,.04,.068,4.11,'724335')
    for u in (-.956,.941):
        f.block(u,.443,.066,1.819,.131,.028,'858980',mat='extrusion')
        for t in range(4):f.block(u,.401+t*.024,.093,1.774,.008,.004,'494f50')

def door(f,num):
    brick_reveals(f,num)
    # Recessed double door, broad limestone reveal and alternating brick fins.
    width=5.24
    for u in (-3.424,3.424):
        vents(f,u,.221,.181,1.99,4.173)
    vents(f,0.,.221,3.561,5.011,.808)
    for u in (-2.327,2.327):
        f.block(u,.211,.021,.428,.38,3.567,'bcae9b',True)
    f.block(0,.208,3.068,width,.411,.571,'c2b79f',True)
    f.letters(('①号门','②号门','③号门')[num-1],0,.437,3.211,1.01,.291,'473f37')
    f.block(0,-.125,.063,4.329,.119,3.012,'5e5650',True)
    f.poster(0,-.056,.163,4.197,2.311,'west_canteen','d5b18d',.398)
    f.pane(0,.175,.142,4.227,2.287)
    for s in (-1,1):
        f.fit(gear.door_pull,s*.096,.222,.71)
        f.block(s*2.084,.215,.082,.052,.082,2.366,'292e32',mat='extrusion')
    for z in (.089,2.396):f.block(0,.206,z,4.221,.138,.057,'494e50',mat='extrusion')
    f.block(0,.378,3.59,5.447,.528,.087,'dad0b5')
    f.glow(0,.281,3.036,4.149,.026,.019,True)
    for j in range(2):f.block(0,.422,3.15+j*.385,4.902,.028,.016,'a39682')
    for i in range(5):
        u=(i-2)*1.044
        f.block(u,.206,.132,.064,.096,2.311,'3a3f42')
        if i in (1,3):
            f.block(u+.063,.302,.665,.034,.067,.591,'9c9986',mat='extrusion')
            f.block(u-.109,.291,1.101,.148,.012,.106,'847234')
    f.block(0,.226,1.123,4.137,.024,.078,'d7b85a')
    f.grille(0,.194,2.458,4.192,.587,'887e6e')
    for t in (-2.186,2.186):
        f.glow(t,.73,3.731,.522,.098,.044,False)
        f.fixture(t,.842,3.202,True)
    if num!=3:
        for i,(z,w) in enumerate([(-.274,2.962),(-.137,2.46)]):
            f.block(0,w*.5,z,8.961,w,.137,'a0988a',True)
            f.block(0,w-.012,z+.126,8.937,.076,.021,'d1c5ad')
        f.block(0,1.784,.003,3.721,1.071,.031,'514e49')
    for t in (-2.689,2.984):
        f.info(t,.373,1.068,.348,.512,'5587a2')
    if num==3:
        for u in (-3.576,3.396):
            f.fit(pavement.compressor,u,.691,.013)
            f.block(u,.619,.159,.903,.477,1.632,'91918b',True)
            for s in (-1,1):
                f.rod((u+s*.461,.389,1.361),(u+s*.461,.389,2.277),.022,'899089')
                f.rod((u+s*.461,.389,2.278),(u+s*.461,.184,2.278),.022,'919793')
        f.fit(pavement.furniture_bin,2.635,.887,.02)
        f.block(2.681,.799,.008,.193,.171,.406,'404545',True)
        f.block(0.,.672,.011,3.936,.718,.023,'594c42',True)
        f.fixture(0.,1.226,3.592,True)

def arches(f):
    from dining_corner import fit
    fit(f)
    # Small folding wet-floor sign beside the door.
    for side in (-1,1):
        f.d.face([f.point(x,1.018+side*v,z) for x,v,z in
                  [(-1.057,.176,.022),(-.721,.176,.022),(-.743,.022,.611),(-1.029,.022,.611)]],
                  'dba329','fabric')
        for x in (-1.042,-.74):
            f.rod((x,1.018+side*.179,.014),(x,1.018+side*.021,.638),.016,'e0b22f')
    f.block(-.891,1.019,.613,.287,.037,.039,'88622a')
    f.block(-.897,1.147,.297,.165,.024,.048,'97662b')

def ramp(m,d):
    # The canteen wall is not orthogonal to the street. Follow the return,
    # leaving the level path below the slope open towards the third doorway.
    # Level porch, stairs from the footpath, THEN the incline. Multi-view
    # geometry separates the three-step side entry from the long ramp.
    x0=-495.241;y0=-378.83;x1=-496.416;y1=-339.298
    height=.632
    half=1.219
    porch=rect(x0-half,-385.026,x0+half,y0+.052)
    m.prism(porch,.064,height-.075,'b9b8a9','d3d1c8',bottom=True)
    m.poly(porch,height,'eeeada','west_tile',3.988)
    # The short sloping lip is passable in addition to the lateral stair.
    for s in (-1.,1.):
        x=x0+s*half
        m.face([(x,-389.032,.149),(x,-385.026,.148),(x,-385.026,height)],'bfbba8','fabric')
        if s<0.:
            rail(m,(x,-385.),(x,-379.036),height,.973,'d1d3c4',True)
        for dz in (.274,.604,1.037):
            m.rod((x,-389.021,.157+dz),(x,-385.021,height+dz),.032,'bbc0b5',8)
        for y in (-389.031,-387.13,-385.038):
            m.pole(x,y,.123,.047,1.092+(y+389.031)*.111,'d5d6cc',9)
    m.tile([(x0-half,-389.032,.146),(x0+half,-389.032,.146),
            (x0+half,-385.024,height),(x0-half,-385.024,height)],'e3decd','west_tile',.614,1.024)
    for i in range(3):
        u=x0+half+.925-.352*i
        z=.152+(i+1)*.16
        m.box(u,-380.74,.067,.459,3.741,z-.067,'949892','c4bfb1')
        d.box(u+.185,-380.742,z+.004,.028,3.654,.014,'696d65')
    # End face of the landing must not rise across the walking line.
    for k in range(5):
        d.box(x0+half+.065,-384.765+.42*k,.172,.021,.393,.28,'a2a698')
    span=math.dist((x0,y0),(x1,y1))
    c=(x1-x0)/span;s=(y1-y0)/span
    def p(u,v,h=0.):
        return (x0+s*u+c*v,y0-c*u+s*v,height+(5.319-height)*v/span+h)
    ramp_return(m,d,p,span,half)
    for u in (-half,half):
        m.face([p(u,0,-.502),p(u,span,-.502),p(u,span),p(u,0)],'a7aa93','fabric')
        for z in (.27,.58,.849,1.123):
            m.rod(p(u,0,z),p(u,span,z),.039,'e4e4d8',7)
    surface=[p(-half,0),p(half,0),p(half,span),p(-half,span)]
    m.tile(surface,'d6d3c2','west_tile',.59,9.87)
    m.face([p(-half,0,-.502),p(-half,span,-.502),p(half,span,-.502),p(half,0,-.502)],'c4c1ae')
    # Pipe railings, curved green fabric and the soft strings along the edge.
    def arch(u,v):return p(u,v,2.486+.419*(1.-(u/1.465)**2))
    for v in seq(0,span,15):
        for u in (-half,half):
            m.rod(p(u,v),p(u,v,2.639),.047,'d5d6cb',7)
        for a,b in zip(seq(-1.459,1.459,12),seq(-1.459,1.459,12)[1:]):
            d.rod(arch(a,v),arch(b,v),.039,'d9e1d7',6)
    for u in (-1.463,1.463):d.rod(arch(u,0),arch(u,span),.051,'becabb')
    for a,b in zip(seq(-1.459,1.459,12),seq(-1.459,1.459,12)[1:]):
        m.face([arch(a,0),arch(b,0),arch(b,span),arch(a,span)],'489465','fabric')
    for v,w in zip(seq(0,span,15),seq(0,span,15)[1:]):
        for u in (-1.374,1.374):
            d.tile([p(u,v,1.857),p(u,w,1.857),p(u,w,2.564),p(u,v,2.564)],'fcf4ef','ramp_lights')
        if int(v)%2==0:
            x,y,z=p(.653,v,2.103)
            m.meta.setdefault('soffit',[]).append([round(x,3),round(z,3),round(y,3),'cool'])
    # Return above the entrance; the space below stays traversable.
    # The outer edge turns smoothly around the corner above the shop glazing.
    arc=[(-501.79+7.216*cos(t),-322.258+9.87*sin(t)) for t in seq(0,pi/2,14)]
    landing=Polygon([(-500.919,-339.51),(-494.574,-339.51),*arc,(-513.12,-312.388),(-513.12,-339.51)])
    # Subtract the overlapping hall, keeping a flat transition at the ramp.
    landing=clean(landing-dil(B[84],-.214))
    m.prism(landing,4.902,.42,'c7c5ae','d5d3bd',bottom=True)
    for x,y in [(-497.984,-335.547),(-496.464,-327.793),(-495.416,-320.56),
                (-498.44,-316.43),(-503.63,-313.98)]:
        m.pole(x,y,.138,.277,4.818,'d9d7c8',18)
        d.pole(x,y,.15,.298,.089,'978f80',18)
    for a,b,ds,n in edges(landing):
        # Keep the open transition to the incline. Guard the whole curved rim.
        if (n[0]>.4 and max(a[1],b[1])>-339.54) or (n[1]>.67 and min(a[1],b[1])>-318.):
            m.beam(a,b,4.841,.154,.572,'c3bda8')
            for z in (5.614,5.849,6.09,6.345):
                d.rod((*a,z),(*b,z),.036,'e4e4d6',7)
            for q in seq(0,1,max(1,round(ds/2.42)))[:-1]:
                xx,yy=at(a,b,q)
                m.pole(xx,yy,5.361,.042,1.014,'ccd3cd',7)
    for y in seq(-338.337,-320.944,7):
        d.box(-497.697,y,4.573,6.052,.264,.364,'dbd7cc')
        d.box(-497.727,y,4.568,2.276,.163,.036,'fff3dc',mat='west_amber')
        if round(y*2)%3==1:m.meta.setdefault('soffit',[]).append([-497.579,4.382,round(y,3),'warm'])
    for x in (-495.112,-498.117):
        d.box(x,-330.168,4.509,.296,18.271,.453,'d9d3c1')
    # Destination faces the upper terrace. The gallery remains open at both
    # sides, with a masonry door frame set back from the turn.
    upper=Front(m,d,-500.323,-334.965,EAST,5.322)
    for u in (-2.613,2.613):
        upper.block(u,.146,.062,.45,.614,3.876,'cbc6b9',True)
    upper.block(0,.146,3.216,5.223,.659,.721,'d8d1bf',True)
    upper.poster(0,.421,.093,4.78,3.153,'west_canteen','e4e3d5',.418)
    upper.door(0,.53,.039,2.653,2.706,False,'797b75')
    upper.glow(0,.752,3.208,4.783,.062,.056)
    upper.fixture(0,1.006,3.131,True)
    for j in (0,1):
        upper.block(-3.174-j*1.342,.148,.082,1.225,.497,.367,'8b7866',True)
        upper.block(-3.174-j*1.342,.148,.448,1.256,.549,.098,'ddceb4')
    for y in (-340.119,-345.898,-351.239,-356.764,-362.154,-368.31):
        x=x0+c*(y-y0)/s
        z=height+(5.319-height)*(y-y0)/(y1-y0)-.429
        for s in (-1,1):
            vx=x+s*.988
            m.pole(vx,y,.12,.149,z-.113,'c5c3b9',12)
        d.box(x,y,z-.166,3.033,.152,.142,'c5c2b3')
    for i in range(5):
        u,v,h=p(-.98,span*(i+.4)/5,-.017)
        d.box(u,v,h,.167,.136,.027,'afa998')
    reserve(rect(-505.8,-395.,-483.92,-310.1))

def side_apron(m,d):
    from layout import DINING_WALK
    # The photograph shows one long ceramic surface, with a narrow planted
    # edge against the vertical railings and an inset yellow line.
    pathline=LineString(DINING_WALK[6:10])
    # Edge points are from the walking camera reconstruction. Near Door 3
    # the eastern fence and the paving diverge around a planted verge.
    outside=[(-496.971,-314.795),(-494.619,-317.03),(-491.903,-321.46),
             (-490.664,-327.972),(-490.266,-334.945),(-489.413,-345.172),
             (-489.048,-353.24),(-488.774,-357.771),(-488.368,-366.012),
             (-487.494,-379.981),(-486.634,-385.024),(-486.511,-392.42)]
    apron=Polygon(outside+[(-496.207,-392.383),(-496.904,-378.734),
                           (-500.941,-341.45),(-501.513,-320.099)])
    # Follow the sidewalk under the eave, without any strips of grass
    # between the sloping slab and the separate ground-level route.
    m.poly(apron,.153,'e3e6e1','west_tile',4.24)
    edge=LineString([(-488.391,-389.21),(-489.043,-378.83),(-489.773,-365.79),
                     (-490.422,-350.594),(-490.74,-339.411)])
    d.stroke(list(edge.coords),.159,.089,'d7aa47')
    kerb=LineString(outside)
    for y in (-370.02,-364.61,-359.712,-354.308,-335.882):
        x=kerb.interpolate(kerb.project(Point(-480.,y))).x
        hedge(x+.693,y,.474,.131)
    for i,y in enumerate((-380.87,-373.543,-366.135,-352.46,-342.738,-331.345)):
        x=kerb.interpolate(kerb.project(Point(-480.,y))).x
        tree(x+.767,y,'broad',.812+.044*(i%3),.124)
    for i,y in enumerate(seq(-353.149,-324.086,23)):
        x=kerb.interpolate(kerb.project(Point(-480.,y))).x
        hedge(x+.73,y,.491+.091*cos(i*.621),.109)
    for y in seq(-362.031,-349.721,13):
        x=kerb.interpolate(kerb.project(Point(-480.,y))).x
        d.fitting(pavement.leaf_fall,x-.384,y,.162,y*.111,.869)
    for a,b in zip(kerb.coords,list(kerb.coords)[1:]):
        d.beam(a,b,.151,.152,.124,'c9bfad')
    # Articulate the ground level of the long wall in the shade of the ramp.
    first=(-495.912,-386.808);last=(-500.549,-348.04)
    n=perp(first,last)
    for i,q in enumerate(seq(.0,1.,19)):
        x,y=offset(at(first,last,q),n,.081)
        d.box(x,y,.149,.127,.147,4.731,'9da7a6',angle=.121)
        if i>0:
            a=offset(at(first,last,q-1/19),n,.011)
            b=offset(at(first,last,q),n,.011)
            d.wall(a,b,.147,4.743,'9da7a7','west_canteen',.169,1.,(i%6)*.169)
    for z in (.211,1.521,2.687,3.813,4.649):
        d.beam(offset(first,n,.127),offset(last,n,.127),z,.092,.078,'858e8b')
    strip=Polygon([(-501.036,-347.703),(-499.716,-361.772),(-495.119,-361.628),
                   (-495.18,-347.21),(-495.34,-335.329),(-496.504,-327.724),
                   (-501.826,-322.576)])
    m.poly(strip,.166,'a9aaa3','west_tile',4.71)
    for x,y in ((-497.16,-352.23),(-496.94,-357.84),(-499.65,-344.88),(-499.38,-340.19)):
        d.fitting(pavement.compressor,x,y,.155,-pi/2+.09,scale=.816)
        m.box(x,y,.183,.48,.782,1.283,'858e86')
    drain=LineString([(-495.193,-361.923),(-495.453,-335.493),(-496.701,-327.236),
                      (-495.32,-321.342),(-495.76,-317.549)])
    for i in range(round(drain.length)):
        if i+.86<drain.length:
            q=drain.interpolate(i+.48);r=drain.interpolate(i+.583)
            a=atan2(r.y-q.y,r.x-q.x)
            d.fitting(pavement.drain,q.x,q.y,.167,a-pi/2)
    rng=random.Random(5945)
    for k in (7.21,14.772,19.361,37.721,49.171,59.83):
        q=pathline.interpolate(k)
        d.fitting(pavement.cover,q.x+.425,q.y,.157,.181*k)
    for i in range(31):
        q=pathline.interpolate(rng.uniform(.55,pathline.length-1.))
        d.fitting(pavement.leaf_fall,q.x+rng.choice((1.524,1.018,-1.724)),q.y,.163,
                  rng.random()*pi,scale=rng.uniform(.676,1.119))
    # Steel cabinet, insulated water pipe, returns and pull handles at the toe.
    f=Front(m,d,-497.843,-389.581,NORTH,.171)
    f.block(0,.956,.033,1.243,.649,1.736,'a7ada7',True,mat='extrusion')
    for s in (-1,1):
        f.block(s*.299,1.299,.197,.579,.036,1.513,'adb6b5',mat='extrusion')
        f.block(s*.068,1.336,.769,.048,.04,.224,'565e5e')
    f.block(0,.939,1.75,1.345,.839,.071,'717777',mat='extrusion')
    f.rod((-1.738,1.458,.032),(-1.738,1.458,1.375),.028,'b49440')
    f.rod((-1.738,1.458,1.374),(1.009,1.458,1.374),.028,'b49440')
    for x in (-1.592,-.582):
        f.rod((x,1.603,.936),(x,4.618,.778),.038,'bdc4bd')
        f.rod((x,1.603,.677),(x,4.618,.516),.038,'bdc4bd')
        for v in (1.603,3.287,4.618):
            f.rod((x,v,.011),(x,v,.959-.051*(v-1.603)),.042,'c3c7bd')
    f=Front(m,d,-494.243,-366.416,EAST,.159)
    for u in (-.589,.538):
        f.block(u,.135,.044,.928,.169,1.877,'484846')
        f.poster(u,.231,.128,.864,1.705,'display','efe3d8',.243,.217 if u>0 else .003)
        f.block(u,.137,.018,.978,.464,.078,'555355')
    for i in range(10):
        x,y=at((-497.86,-337.9),(-496.55,-350.45),i*.094)
        d.fitting(pavement.leaf_fall,x+.87,y,.169,.398*i,scale=.936)

def create(sc):
    textures()
    m=Mesh('06 生活西区配套','西三 · 编号门、东侧坡道与转角店面')
    d=Mesh(TRIM_LAYER,'西三 · 灯帘、砖屏与窗格')
    for index,x in enumerate([-562.42,-505.67],1):
        door(Front(m,d,x,-390.086,NORTH,.469),index)
    door(Front(m,d,-500.193,-331.886,EAST,.176),3)
    # The actual entrance is around the southeast corner, not below the upper mark.
    arches(Front(m,d,-498.643,-322.447,EAST,.166))
    ramp(m,d)
    side_apron(m,d)
    lower_wall(m,d)
    # Squared beams on the deep roof of the first entrance.
    for v in [-393.33,-391.18,-389.17]:
        d.box(-560.67,v,9.78,24.405,.272,.457,'d7d3bb')
    for x in seq(-571.94,-549.22,9):d.box(x,-391.17,9.65,.302,4.511,.551,'d2ceb8')
    # White pipes and horizontal balcony at the second entrance.
    m.box(-505.88,-391.14,4.861,15.7,5.373,.637,'cac5a4')
    rail(m,(-513.72,-393.75),(-498.04,-393.75),5.496,1.024,'d3d3c6',True)
    for x in (-512.61,-500.51):
        m.pole(x,-393.36,.145,.321,10.26,'ddd8ca',15)
        d.box(x,-391.16,9.969,.372,4.853,.523,'dbd7bf')
    for xx in (-552.12,-534.28,-517.78):
        for j in range(2):d.box(xx,-391.01,1.5+j*.955,.937,.082,.803,'4f909c')
    sc.finish(m);sc.finish(d)
    for name,x,y,h,alias,arrival in [
       ('西三 · 麦当劳',-498.643,-322.447,2.158,'麦当劳 西三饭堂东南角 西三食堂三号门',
        [-493.979,-330.543,.153,-141.1,6.7]),
       ('西三食堂东侧坡道',-495.76,-360.41,3.18,'西三饭堂 坡道 绿棚 灯串',
        [-495.193,-389.217,.146,-178.298,7.3]),
       ('西三食堂二号门',-505.67,-390.12,1.93,'西三饭堂入口 ②号门',
        [-506.14,-398.81,.191,177.,6.1])]:
        sc.poi(name,x,y,h,25.,.3,.13,'生活西区',alias)
        sc.landmarks[-1]['arrival']=arrival
