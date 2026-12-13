"""West dining district ground floors.

Start with a wall on the real perimeter. Recess individual shops and
residence thresholds. An upper gallery never implies open ground below.
"""
from frontage import *

# Around Dining 3 (West 1, 5, 6 and 7) and across from Dining 4 (West 13).
# The court at West 2/3 retains its photographed open bicycle gallery.
ENCLOSED=frozenset((1,5,6,7,13))

def cavity(f,u,w,depth):
    return Polygon([f.p(x,y)for x,y in [(u-w*.5,-depth),(u+w*.5,-depth),
            (u+w*.5,1.76),(u-w*.5,1.76)]])

def ground_shape(m,d,idx,footprint):
    from residence_entry import choose
    from shops import BAYS
    # Shopfront, store depth and back wall have one geometric boundary.
    shell=dil(footprint,-.171)
    u,v,direction,w=choose('西区',idx,footprint)
    entry=Front(m,d,u,v,direction,.147)
    clearance=Polygon([entry.p(t,q)for t,q in [(-w*.51,-.641),(w*.51,-.641),(w*.51,6.4),(-w*.51,6.4)]])
    shell=shell-clearance
    if idx==1:
        for a,b,_,_ in BAYS:
            shell=shell-rect(a,-421.584,b,-417.85)
    if idx==6:
        for a,b,_,_ in SIX:
            shell=shell-rect(a,-394.96,b,-390.28)
    if idx==7:
        shell=shell-rect(-707.04,-435.99,-702.52,-425.28)
    return clean(shell,.014),clearance

def window(f,u,w,index):
    # Dark aluminium reveals, transoms, porcelain sill and retracted louvres.
    shade=['61716d','485957','49626b','77827d','586d6d'][index%5]
    f.block(u,.056,.728,w,.129,1.487,'3d4948')
    f.poster(u,.139,.786,w-.144,1.339,'glazing',shade,.141,.173*(index%4))
    for k in (-1,0,1):
        f.block(u+k*(w-.076)/2,.17,.767,.055,.061,1.442,'667068')
    f.block(u,.177,1.78,w-.063,.073,.048,'505c58')
    f.block(u,.118,.686,w+.172,.389,.094,'aba394')
    f.block(u,.142,2.226,w+.167,.342,.081,'c3c2b8')
    if index%3==1:
        for v in range(5):f.block(u,.202,.814+.19*v,w,.032,.028,'849391')
    if index%7==2:
        f.grille(u,.222,1.26,w-.144,.929,'95a094')

def occupied(sc,m,idx,footprint):
    prepare()
    trim=Mesh(TRIM_LAYER,'西'+str(idx)+'栋 · 临街窗台与门框')
    shell,entry=ground_shape(m,trim,idx,footprint)
    m.prism(shell,.025,3.085,'e8ded0' if idx in (6,7) else 'edece3','c4beb1',
            mat='entry_plaster',scale=2.73)
    # Build details only on true outside faces. Keep the shelf openings visible.
    for a,b,length,n in edges(shell):
        if length<2.467:continue
        centre=at(a,b,.5)
        if footprint.boundary.distance(Point(centre))>.32:continue
        right=((a[0]-b[0])/length,(a[1]-b[1])/length)
        f=Front(m,trim,*centre,right,.124)
        f.block(0,.033,.013,length,.138,.259,'908b7d',True)
        f.block(0,.029,.258,length,.097,.066,'b4aea2')
        f.block(0,.047,2.498,length,.219,.175,'c5baa4',True)
        count=max(1,round(length/3.91))
        for j in range(count):
            u=length*((j+.5)/count-.5)
            if Point(f.p(u,.026)).distance(entry)<1.15:continue
            shade=idx*5+j
            if j%8==3 and length>21:
                f.grille(u,.064,.091,1.915,2.11,'81928f')
                f.block(u,.167,.183,.073,.075,1.992,'53615f')
                f.block(u,.254,.836,.061,.051,.305,'b6b3a9')
            elif j%9 in (2,7) and length>9.:
                f.grille(u,.052,1.057,1.62,1.175,'9ca89e')
            else:window(f,u,min(2.421,length/count-.433),shade)
        if length>4.6:
            for t in seq(-length*.5+.093,length*.5-.093,count):
                f.block(t,.037,.146,.179,.174,2.496,'d6cfbd')
    if idx==6:west_six(m,trim)
    sc.finish(trim)

# The service units in West 6 open onto the cross street. Bay widths and
# running order are estimates pending a walk along the full shopfront.
SIX=[(-689.71,-679.02,'服务窗','desk'),(-660.83,-649.65,'西六打印店','print'),
     (-643.38,-620.01,'阿里之门','market'),(-616.61,-605.79,'','service')]

def west_six(m,d):
    from shops import shell,print_room,grocery,service
    rng=random.Random(3077)
    for x,X,title,kind in SIX:
        if not title:
            # A short dark-glass bay, without a speculative brand name.
            f=Front(m,d,(x+X)*.5,-393.216,NORTH,.156)
            f.block(0,-2.7,.027,X-x,.223,2.72,INK,True)
            f.block(0,-.113,.083,X-x,.167,2.68,'586666',True)
            f.poster(0.,.016,.124,X-x,2.23,'glazing','979f94',.848)
            f.block(0,.19,2.359,X-x,.411,.493,'4a504e',True)
            for sx in seq(-(X-x)/2,(X-x)/2,7):f.block(sx,.082,.099,.087,.116,2.34,'3c4644')
            continue
        w=X-x
        f=Front(m,d,(x+X)*.5,-393.216,NORTH,.156)
        shell(f,w,title,'963935' if kind=='market' else '475c65',kind=='market')
        # Use the actual strip under the ceiling to light the counter.
        # The outside canopy fixtures alone leave the printer in deep shade.
        for u in (-w*.243,w*.243):
            f.fixture(u,-1.38,2.291,kind=='market')
        if kind=='print':print_room(f,w)
        elif kind=='market':
            grocery(f,w,rng)
            for t in (-1,1):
                f.glow(t*6.96,.748,2.537,5.572,.051,.069)
                f.info(t*7.661,.218,1.121,.616,.772,'b44534')
        else:service(f,w,kind,rng)
    promenade=rect(-700.62,-399.48,-595.81,-393.384)
    m.surface(promenade,.153,'walk','d9c6ad')
    for xx in seq(-697.4,-598.,11):
        m.box(xx,-397.938,.156,.082,3.064,.016,'817e78')
    paved(promenade);reserve(promenade)
