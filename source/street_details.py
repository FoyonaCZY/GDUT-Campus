"""Pavement detail and roadside furniture. Road markings follow GDUT's 2026
aerial photos, rather than presenting the engineering drawings as a survey."""
from architecture import *
import layout as land
from shapely import prepare
import random

def cycle_symbol(m,x,y,ang,z=.112):
    white='edf3e7'
    def pt(a,b):return (x+cos(ang)*a-sin(ang)*b,y+sin(ang)*a+cos(ang)*b)
    for sign1 in (-1,1):
        m.arc(*pt(sign1*.54,0),z,.288,.064,white,n=22)
    for coords in [[(-.54,0),(-.26,-.43),(-.02,0),(-.54,0)],
                   [(-.02,0),(.372,-.437),(-.26,-.43)],
                   [(.54,0),(.322,-.64),(.48,-.64)],[(-.44,-.49),(-.15,-.49)]]:
        m.stroke([pt(*q)for q in coords],z+.001,.062,white)

def crossing(m,x,y,scale=1):
    gold='f4c450';pale='f3f1df'
    # Four dashed paths around the turn mouths.
    for i in [-1,1]:
        for j in [-1,1]:
            cx=x+10.5*i;cy=y+10.5*j
            for t in range(4):
                ts=seq(.15+t*.33,.32+t*.33,5)
                m.stroke([(cx-i*10.12*cos(q),cy-j*10.12*sin(q)) for q in ts],.111,.147,gold)
            for k in [15.7,22]:
                sx=x+(.98+k*.03)*i;sy=y+k*j
                m.arc(sx,sy,.122,.374,.079,gold if i>0 else '9ac4c9',n=22)
            for k in [24,48]:
                sx=x+i*3.45;sy=y+j*k
                m.box(sx,sy,.103,.62,.91,.017,'838c8c')
                for t in range(7):
                    m.box(sx,sy-.35+t*.112,.121,.47,.063,.012,'343b40')
    for i in [-1,1]:
        for j in [-1,1]:
            sx=x+4.48*i
            sy=y+11.28*j
            m.stroke([(sx,sy),(sx,y+16.5*j)],.107,.134,pale)
        for n in range(13):
            sx=x+(n-6)*.672
            m.box(sx,y+13*i,.098,.369,3.86,.017,pale)
            m.box(x+13*i,y+(n-6)*.648,.098,3.64,.357,.017,pale)
        for n in range(10):
            d=(n-4.5)*.79
            m.box(x+d,y+17.6*i,.099,.786,1.99,.054,'efbe3f' if n%2 else '38383b')
            m.box(x+17.6*i,y+d,.099,1.99,.786,.054,'efbe3f' if n%2 else '38383b')
        m.stroke([(x-4.1,y+15.19*i),(x+4.1,y+15.19*i)],.121,.222,pale)
        m.stroke([(x+15.19*i,y-3.93),(x+15.19*i,y+3.93)],.121,.222,pale)
        for j in (-1,1):
            a=atan2(-i,0) if j==1 else atan2(0,-i)
            if j>0:
                cycle_symbol(m,x+i*6.16,y-23,a)
                cycle_symbol(m,x+i*6.16,y+23,a)
            else:
                cycle_symbol(m,x-25,y+i*5.1,a)
                cycle_symbol(m,x+25,y+i*5.1,a)

def marking(m,g):
    crossing(m,95.8,67.1)
    for yy in (-126,-69,-27,9,46):
        for side in (-1,1):cycle_symbol(m,95.8+side*6.25,yy,-pi/2*side)
    for x in (148,195,240,286,327,395,477,553,674,729):
        for s in [-1,1]:cycle_symbol(m,x,67.1+6.23*s,0 if s>0 else pi)
    for y in (-131,-100,-59,-14,27):
        m.stroke([(91.65,y-9),(91.65,y+9)],.114,.104,'fff7df')
        m.stroke([(99.95,y-9),(99.95,y+9)],.114,.104,'fff7df')
    for name,w,line,k in roads:
        if k not in ('main','cycle','axis'):continue
        for t in np.arange(26,line.length-6,48):
            p=line.interpolate(t).coords[0];q=line.interpolate(t+1).coords[0]
            u=offset(p,perp(p,q),1.61)
            if abs(u[0]-96)<18 and (abs(u[1]-67)<20 or abs(u[1]+156)<20):continue
            if u[1]>545 and u[0]>280:continue
            m.poly(disk(*u,.373,9),.107,'606666')
            m.arc(*u,.114,.344,.055,'96b2bd',n=30)
            for i in range(4):m.stroke([(u[0]-.165,u[1]-.122+i*.082),(u[0]+.165,u[1]-.122+i*.082)],.116,.03,'434a50')

def planted_medians(sc):
    m=Mesh('08 道路桥梁','挑战路 · 棕榈带和路缘石')
    prepared=land.roadway.buffer(.09)
    prepare(prepared)
    def curb(p):
        if p.is_empty:return
        m.prism(p,.02,.24,'a9a79e','92948a')
        m.poly(dil(p,-.15),.275,'739345','hedge',3)
        reserve(p)
    for s in (-1,1):
        for sy in [-125,-103,-81,-60,-39,-4,17,38]:
            tx=95.8+s*9.62
            p=rect(tx-.785,sy-8,tx+.785,sy+8)
            if prepared.intersects(p):continue
            curb(p)
            for j in [-4.1,4.1]:tree(tx,sy+j,'palm',.94,.21)
            for j in [-3,-1.2,1.2,3]:hedge(tx,sy+j,.49,.27)
        for y in [-132]:
            x=95.8+s*15.27
            for i in range(3):
                u=x+s*1.31*i
                bed0=rect(u-.44,y-6.6+i*1.3,u+.44,y+6.5-i*1.3)
                if not prepared.intersects(bed0):curb(bed0)
    from challenge import avenues
    avenues(m)
    # Projecting curb reflects the pale stone edging of the main road.
    for sx in (86.7,104.9):
        for a,b in [(-132,-35),(-2,44)]:
            for y in np.arange(a,b-1.32,1.33):
                if land.footpaths.distance(Point(sx,y))>.7 and not prepared.contains(Point(sx,y)):
                    m.box(sx,y+.65,.068,.18,1.304,.112,'bab9b1','cbcabe')
    sc.finish(m)

def wayfinding(sc):
    m=Mesh('08 道路桥梁','路口 · 街名牌与候车座')
    # Street-name blades. Each is on its own pole, beside the pavement.
    for i,(x,y,text,ang) in enumerate([
        (260.3,55.9,'知行大道',0.),(79.3,-143.1,'挑战路',pi/2),
        (373.4,54.3,'创新大道',pi/2),(344.3,80.8,'知行大道',0.),
        (375,330,'创新大道',pi/2),(-597,-398,'西苑横路',pi),
        (-588.7,-417.1,'西苑一路',-pi/2),(141.17,-398.35,'东苑二横路',pi),
        (113,-396,'挑战路',pi/2),(-495,-48,'环教路',-.5*pi),
        (-995.2,-398.34,'西苑横路',pi),(-590.48,-569.3,'西苑一路',pi/2),
        (-153.1,-398.36,'东苑二横路',pi),(249.41,-495.75,'东苑三横路',pi),
        (750,77,'知行大道',0),(624,80,'明德路',pi/2)]):
        if land.roadway.intersects(Point(x,y)):continue
        m.pole(x,y,.078,.083,3.28,'7a8689',9,.07)
        m.pole(x,y,.064,.137,.34,'5c6260')
        m.box(x,y,2.62,2.39,.15,.584,'e4e6e0',angle=ang)
        m.box(x,y,2.68,2.28,.18,.47,'206d68',angle=ang)
        for s in [-1,1]:
            axis=(s*cos(ang),s*sin(ang))
            v=(axis[1],-axis[0])
            sign(m,'street'+str(i),text,*offset((x,y),v,.1),2.704,1.76,.42,axis,'f4f1de')
        reserve(disk(x,y,.26))
    sc.finish(m)

def bay(m,center,angle,span=7.6):
    # Slim steel bike stands with a ribbed sunshade.
    u=cos(angle),sin(angle);v=perp((0,0),u)
    def p(x,y):return offset(offset(center,u,x),v,y)
    for d in [-span*.5,0,span*.5]:
        m.pole(*p(d,-.77),.11,.061,2.38,'798583',8)
        m.rod((*p(d,-.77),1.7),(*p(d,.53),2.38),.056,'798583')
        m.rod((*p(d,-1.1),2.34),(*p(d,1.46),2.58),.059,'889a9b')
    for i in range(14):
        x=-span*.5+i*span/14.
        m.face([(*p(x,-1.1),2.39),(*p(x,1.46),2.62),(*p(x+span/14,1.46),2.62),(*p(x+span/14,-1.1),2.39)],'a8c4c5' if i%2==0 else 'adc7c6','fabric')
        m.rod((*p(x,-1.1),2.4),(*p(x,1.46),2.63),.023,'71888c')
    for y,z in [(-1.1,2.39),(1.45,2.62)]:m.beam(p(-span/2,y),p(span/2,y),z-.074,.087,.107,'7e9297')
    for x in seq(-span*.5+.28,span*.5-.28,9):
        for k in [-.17,.17]:m.pole(*p(x+k,-.6),.14,.023,.63,'99a0a0',6)
        m.rod((*p(x-.17,-.6),.76),(*p(x+.17,-.6),.76),.029,'96a4a4',6)
def cycle_parking(sc):
    m=Mesh('08 道路桥梁','单车架与棚')
    for x,y,w,d in [(288,46,16,0),(191,-270,9,0),(-662,-415,19,0),
                    (-825,-415,10,0),(537,379,11,0),(675,380,11,0),(-336,-183,26,0)]:
        safe=rect(x-w*.5-.3,y-1.54,x+w*.5+.3,y+1.54)
        if land.hard.intersects(safe) or land.roadway.intersects(safe):continue
        m.prism(safe,-.022,.228,'98998f','a0a39e')
        n=max(1,round(w/7.6))
        for j in range(n):bay(m,(x+(j+.5)*w/n-w*.5,y),d,w/n-.11)
        reserve(safe)
    sc.finish(m)
