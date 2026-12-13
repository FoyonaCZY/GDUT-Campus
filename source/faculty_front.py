"""Survey details along the paved forecourt of the faculty residences."""
from frontage import *
import shop_fittings as inventory
import pavement

def lobby(m,d):
    # The dark gap lies between the bakery and the phone/print shop.
    f=Front(m,d,-829.947,-386.113,NORTH,.147)
    for u in (-3.063,3.067):
        f.block(u,-1.374,.024,.275,3.167,3.162,'8a4937',True)
        f.poster(u,.167,.061,.261,2.907,'entry_plaster','a56241',.236)
    f.block(0,-3.049,.051,6.116,.219,3.126,'524d46',True)
    f.door(-.215,-2.774,.046,2.662,2.464,False,'394544')
    f.block(0,-1.269,3.044,6.39,3.821,.266,'625b51',True)
    f.glow(0,-1.219,2.96,.368,.23,.072,False)
    f.fixture(-1.139,-2.171,2.681)
    f.info(2.135,-2.804,.988,.667,.966,'466976')
    for j in range(3):
        f.rod((1.483,-1.824-j*.291,.086),(1.483,-1.824-j*.291,2.793),.021,'69675d')
    f.fit(pavement.compressor,-2.293,-.527,.063,scale=.816)
    f.block(-2.28,-.635,.078,.592,.361,1.272,'6e7271',True)
    # Brick lattice under the sheltered ground-level ribbon windows.
    for a,b in [(-902.43,-847.83),(-811.617,-757.63)]:
        for x in seq(a+2.792,b-2.792,max(2,round((b-a)/6.6))):
            v=Front(m,d,x,-386.19,NORTH,.16)
            v.block(0,.014,2.884,5.142,.61,.116,'d0cabe',True)
            for u in (-2.013,2.013):
                v.block(u,.035,.062,.216,.271,2.84,'b47e62')
                v.block(u,.172,.067,.253,.164,.287,'655d52')
            v.block(0,.163,1.827,3.639,.064,.038,'918777')
            v.block(0,.165,1.088,3.639,.062,.029,'7d7a6c')
            if int(x)%3==0:
                v.fit(pavement.compressor,2.479,.601,.049,scale=.658)
                v.block(2.482,.542,.083,.485,.187,.976,'8e887c',True)
    for x in (-778.17,-792.33,-814.751,-833.661,-846.511,-883.27):
        d.pole(x,-386.487,.187,.065,9.014,'928578',8)
        d.rod((x,-386.487,.254),(x,-386.671,.128),.073,'716e66',7)
        for z in (.344,2.176,3.36,6.57):d.pole(x,-386.477,z,.083,.048,'625e58',9)

def cafe(f):
    # Floor-to-ceiling windows, timber case returns, glass door and menu easels.
    for u in (-.899,.88):
        f.fit(inventory.door_pull,u,.123,.683)
        f.pane(u*.46,.072,.164,.821,2.081)
    for x in (-4.174,3.893):
        for j in range(2):
            f.block(x,-1.713,.172+j*.793,1.403,.437,.744,'b28952')
            f.block(x,-1.448,.548+j*.793,1.221,.044,.062,'e4d3bb')
        f.fit(inventory.brewer,x,-1.654,1.708,scale=.582)
    for k,x in enumerate((2.811,3.676)):
        f.block(x,.925,.095,.712,.439,.082,'534535')
        f.block(x,.887,.162,.697,.133,1.235,'845637')
        f.poster(x,.968,.241,.621,1.124,'display','f7dcab',.223,k*.48+.05)
    f.block(-1.718,-.062,1.779,.61,.093,.571,'b03a34')
    f.block(-1.713,-.005,1.973,.533,.023,.081,'deae63')
    f.glow(-.047,.514,2.252,11.572,.046,.032,True)
    for q in (-6.962,-3.382,.031,3.317,6.766):
        f.block(q,.423,2.156,.086,.071,.151,'5c5850')
        f.glow(q,.431,2.134,.074,.057,.022)

def forecourt(m,d):
    rng=random.Random(3619)
    # Yellow-black wheel stops and low trapezoids separating the cycle apron.
    m.poly(rect(-889.82,-395.45,-762.33,-386.77),.167,'dee1db','west_tile',5.403)
    for x in [-763.689,-772.18,-775.811,-784.739,-797.84,-812.18,-847.51,-875.44]:
        y=-396.28
        m.box(x,y,.165,1.327,.325,.426,'c09841','dabd67')
        for j in range(6):
            u=x-.612+.218*j
            d.face([(u,y-.166,.179),(u+.099,y-.166,.179),(u+.237,y-.166,.58),(u+.138,y-.166,.58)],
                   '363939','fabric')
        for s in (-1,1):d.box(x+.562*s,y,.586,.077,.124,.019,'60564a')
    for x in seq(-899.4,-758.25,35):
        d.box(x,-393.141,.17,.082,4.429,.006,'c6a34a')
    for x in [-830.418,-805.192,-879.83,-792.41]:
        d.fitting(pavement.cover,x,-389.25,.17,rng.uniform(.03,3.12))
        d.fitting(pavement.leaf_fall,x+.536,-388.713,.177,.156)
    for x in (-779.566,-823.293,-836.18,-860.43):
        f=Front(m,d,x,-386.812,NORTH,.179)
        f.fit(inventory.carton,.219,.297,.036,scale=.872)
        f.fit(inventory.carton,.298,.315,.298,rotation=.188,scale=.665)
