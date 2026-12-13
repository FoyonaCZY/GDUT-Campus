"""The glass return on the south-east corner of Dining 3.
The entrance centre is below the curved yellow sign. Ribs, glass, lit
ceiling, counter, projecting screens and queue posts have separate depths.
"""
from frontage import *
import shop_fittings as gear

def arch_letter(f):
    # Extruded ribbon with a changing width and a narrow brass return.
    for centre in (-.316,.316):
        def node(t,side,v):
            rho=.324+side*.061
            return f.point(centre-rho*cos(t),v,3.076+(1.069+.059*side)*sin(t))
        for a,b in zip(seq(0,pi,24),seq(0,pi,24)[1:]):
            def face(p,t):f.d.face(p,'ffc13e',t)
            for sign in (-1,1):
                face([node(a,sign,.049),node(b,sign,.049),node(b,sign,.173),node(a,sign,.173)],'metal')
            face([node(a,-1,.174),node(a,1,.174),node(b,1,.174),node(b,-1,.174)],'西三金色标志')
            face([node(a,-1,.174),node(b,-1,.174),node(b,1,.174),node(a,1,.174)],'西三金色标志')
        for t in (0,pi):
            face([node(t,1,.05),node(t,1,.174),node(t,-1,.174),node(t,-1,.05)],'metal')

def counter(f):
    # A broad, dark worktop seen through the right-hand ribbon of glass.
    f.block(2.826,-.815,.377,3.396,.689,.63,'514743',True)
    f.block(2.826,-.814,1.012,3.57,.741,.061,'ebe0cd',mat='ceramic')
    f.block(2.826,-.438,.398,3.481,.034,.575,'363b37')
    f.block(2.826,-.409,.946,3.481,.022,.039,'888274',mat='extrusion')
    for x in (1.358,2.769,4.306):
        f.block(x,-.834,.107,.091,.372,.356,'d2d0c0',mat='extrusion')
    for x in (1.69,3.261):
        f.fit(gear.payment,x,-.718,1.073)
        f.fit(gear.paper_stack,x+.353,-.853,1.078,height=1.248)
        f.fit(gear.tea,x+.563,-.658,1.078)
    for i in range(5):
        u=.816+i*.839
        f.block(u,-1.821,1.646,.794,.134,.631,'41484c')
        f.poster(u,-1.744,1.678,.746,.574,'display','fceaca',.237,i*.25)
    for u in (1.066,2.921,4.299):
        f.block(u,-1.767,.135,.964,.269,1.132,'dab291')
        f.block(u,-1.618,.932,.935,.037,.061,'856553')
    f.block(.326,-1.851,.107,.714,.368,2.47,'aaba77',mat='展馆板墙')
    for u in (.119,.53):f.block(u,-1.636,.121,.026,.071,2.432,'9c9f7a')
    f.block(.331,-1.629,1.93,.493,.049,.267,'c96245')

def fit(f):
    # Compact radius, divided into six individual bent bay sections.
    def q(t):return (-.996-2.695*cos(t),-2.695+2.695*sin(t))
    curve=[q(t) for t in seq(0.,pi*.5,18)]
    run=curve+[(-.774,.0),(.0,.0),(.827,.0),(1.974,.0),(3.112,.0),(4.24,.0),(4.953,.0)]
    front=[f.p(*uv) for uv in run]
    radius=Polygon([*front,f.p(4.953,-2.243),f.p(-.536,-2.243),
                    f.p(-.96,-3.89),f.p(-3.691,-3.89)]).buffer(0)
    h=f.h
    f.m.prism(radius,h+.009,.091,'827a6c','d2c5ae')
    f.m.poly(radius,h+.103,'f4e8d7','west_tile',3.6)
    f.m.prism(radius,h+2.794,.124,'e0cca4','c5b491',bottom=True)
    f.block(2.062,-2.043,.103,5.757,.192,2.738,'d1ab8e',True,mat='吧台暖墙')
    f.block(-2.287,-3.724,.129,2.907,.318,2.723,'be967e',True,mat='吧台暖墙')
    f.block(4.845,-1.058,.103,.209,2.169,4.299,'74594b',True)
    # Shallow aluminium trim, door rails and clerestory below the return.
    for i,(a,b) in enumerate(zip(front,front[1:])):
        f.m.beam(a,b,h+2.873,.144,1.499,'353430',.007)
        f.m.wall(a,b,h+.127,2.691,'b8d5d3','shop_glass')
        for z,w,s,color in [(.116,.113,.078,'81827a'),(2.221,.102,.059,'9da39c'),
                            (2.809,.113,.086,'959a92'),(4.303,.169,.052,'484a46')]:
            f.d.beam(a,b,h+z,w,s,color,.014)
        # A continuous luminous return under the ceiling, like the filmed cove.
        v=perp(a,b)
        start=offset(a,v,.281)
        end=offset(b,v,.281)
        for d0,ww,zz,c,mat in ((.0,.121,2.702,'fff4df','west_strip'),(.144,.189,2.732,'c3c6b9','base')):
            u1=offset(start,v,d0);u2=offset(end,v,d0)
            mid=at(u1,u2,.5)
            f.d.box(*mid,h+zz,math.dist(u1,u2)+.045,ww,.069,c,
                    angle=atan2(u2[1]-u1[1],u2[0]-u1[0]),mat=mat)
        if i<18 or i>20:
            for z in (.881,1.569):f.d.beam(a,b,h+z,.088,.037,'969a94',.004)
        if i<18 and i%3:continue
        if i in (18,):continue
        angle=atan2(b[1]-a[1],b[0]-a[0])
        f.block(*run[i],.117,.051,.119,2.701,'a5aaa5',mat='extrusion',rotation=angle-f.angle)
        f.d.box(*a,h+2.882,.018,.153,1.419,'282923',angle=angle)
        f.d.box(*a,h+.139,.017,.122,2.672,'646b69',angle=angle)
    for s in (-1,1):
        u=s*.397
        f.block(u,.051,.128,.756,.066,.054,'838177',mat='extrusion')
        f.block(u,.079,.973,.747,.042,.062,'edcf90')
        f.poster(u,.094,.451,.639,.491,'display','ffe5c9',.24,.505 if s>0 else .261)
        f.fit(gear.door_pull,s*.073,.069,.742,scale=.826)
        f.block(s*.806,.048,.113,.048,.107,2.145,'858781',mat='extrusion')
    f.block(.019,.053,2.182,1.658,.11,.089,'888882',mat='extrusion')
    f.block(0,.056,2.39,.241,.014,.108,'409f76')
    arch_letter(f)
    # The poster on a free-standing frame is outside the glass.
    for x in (-1.579,-1.064):f.rod((x,.329,.026),(x,.329,1.899),.022,'343d3d')
    f.block(-1.321,.319,.031,.681,.432,.059,'464e4d')
    f.block(-1.321,.329,.847,.618,.112,1.163,'524b42')
    f.poster(-1.321,.391,.879,.559,1.087,'display','faf4de',.247)
    f.block(-2.268,-2.637,.119,1.683,.698,.769,'7f5445')
    f.block(-2.268,-2.637,.884,1.749,.735,.081,'d3ad81')
    for i in range(3):f.fit(gear.tea,-2.535+.231*i,-2.539,.97)
    for u,v in [(-2.16,-1.816),(.24,-1.294),(2.221,-.964),(4.157,-.734)]:
        f.glow(u,v,2.734,.415,.259,.067,False)
        f.fixture(u,v,2.377,u<.5)
    counter(f)
    for u,v in ((.91,1.206),(.91,2.241),(3.742,2.241),(3.742,1.206)):
        f.m.pole(*f.p(u,v),h+.007,.167,.034,'555857',16)
        f.d.pole(*f.p(u,v),h+.041,.099,.054,'999d97',12,.032)
        f.m.pole(*f.p(u,v),h+.073,.022,.858,'363c3f',9)
        f.d.pole(*f.p(u,v),h+.889,.052,.099,'393e42',11)
    f.block(2.326,2.248,.876,2.828,.027,.091,'a9363a')
    for u in (.911,3.743):f.block(u,1.723,.876,.029,1.027,.092,'a53638')
    f.block(2.611,2.279,.735,.338,.018,.213,'d5cfc0',rotation=.146)
    f.block(2.625,2.299,.836,.183,.019,.022,'997a6a',rotation=.146)
