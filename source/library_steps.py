"""Freestanding library stair flights and the wraparound landing.

Drawing footprint 134 fixes the four axes. Widths, setbacks and rises are
visual estimates from the front and oblique views, not construction data.
"""
import math
from shapely.geometry import box,Polygon
from geometry import seq,edges,tint,dil
from sections import sweep,tube,elbow_path,profile,band

IVORY='e3dfd3'
ALUMINIUM='c7cac6'
SHOE='838c8d'
TREAD='bfb5a4'
DECK=5.55
FOOT=.18
OUT=15.54
IN=1.164
LANDING=1.912
SIDE=19.375
CENTRE=12.30


def places(index):
    if index==0:return [(-SIDE,8.124),(0.,CENTRE),(SIDE,8.124)]
    if index==2:return [(-27.625,8.16),(0.,CENTRE),(27.625,8.16)]
    return [(-SIDE,7.471),(0.,CENTRE)]


def rake(m,axis,s,width,fine,split):
    """A continuous sawtooth with a raking soffit and turned end noses."""
    count=34
    rise=(DECK-FOOT)/count
    rest=LANDING if split else 1.114
    run=(OUT-IN-rest)/count
    side=width*.5
    strips=[];waist=.397
    mid=FOOT+17*rise
    path=[(OUT,FOOT+rise)]
    def distance(i):return OUT-run*i-(rest if i>17 else 0)
    def pt(x,d,z):return (*axis.p(s+x,d),z)
    ux,uy=axis.u
    # A regular local tessellation avoids near-collinear diagonal fans
    # across 34 nosings. Only the outer perimeter has side faces.
    def span(a,h1,b,h2):
        m.face([pt(-side,a,h1),pt(side,a,h1),pt(side,b,h2),pt(-side,b,h2)],TREAD)
    def cell(a,b,z0,z1,b0,b1):
        if z1!=z0:span(a,z0,a,z1)
        span(a,z1,b,z1)
        span(b,b1,a,b0)
        # Stitch to the preceding riser at the same physical height.
        outline=[(a,z1),(b,z1),(b,b1),(a,b0)]
        if z0!=z1:outline.append((a,z0))
        for k in (-1,1):
            verts=[pt(k*side,d,h)for d,h in outline]
            for j in range(2,len(verts)):
                ids=[1,j,(j+1)%len(verts)]
                m.face([verts[q]for q in (ids if k<0 else ids[::-1])],TREAD)
    for j in range(count):
        d=distance(j)-(rest if j==17 else 0.)
        h=FOOT+rise*(j+1)
        strips.append((d,h))
        cell(d,d-run,h-rise,h,max(FOOT-.018,h-rise-waist),max(FOOT-.018,h-waist))
        if j==16:
            cell(d-run,d-run-rest,h,h,h-waist,h-waist)
            path.extend(((d-run+.5*run,h),(d-run-rest+.5*run,h)))
    span(OUT,FOOT-.018,OUT,FOOT)
    span(IN,DECK,IN,DECK-waist)
    path.append((IN,DECK))
    # Nosing underside, grooved brass slip edge and separate stone joints.
    for j,(d,h) in enumerate(strips):
        if fine:
            lip=[(-.131,.003),(.012,.003),(.027,-.003),(.03,-.009),
                 (.03,-.027),(.022,-.034),(-.004,-.034),(-.004,-.006),(-.131,-.006)]
            sweep(m,[pt(-side-.006,d+y,h+z) for y,z in lip],
                  (ux*(width+.012),uy*(width+.012),0.),'dad3c4')
            for k in (0,1,2):
                dd=d-.04-.015*k
                m.beam(axis.p(s-side,dd),axis.p(s+side,dd),h+.003,.007,.002,'817f77')
            n=round(width/1.222)
            for x in seq(-side,side,n)[1:-1]:
                m.beam(axis.p(s+x,d-run+.005),axis.p(s+x,d-.131),h,.003,.002,'988f83')
        else:
            m.beam(axis.p(s-side,d),axis.p(s+side,d),h-.016,.048,.02,'d7cebd')
    # Stringer edge follows the profile rather than hiding it in a slab.
    for sign in [-1,1]:
        x=sign*(side+.009)
        for i,((a,z),(b,h))in enumerate(zip(path,path[1:])):
            za,zb=z-.289,h-.289
            if not i:za=FOOT-.016
            pts=[pt(x,a,za),pt(x,b,zb),pt(x,b,zb-.167),pt(x,a,za-.167)]
            sweep(m,pts,(ux*sign*.072,uy*sign*.072,0),'b4ab9a')
    # Clearspan supports are confined to the two ends of the flat landing.
    for x in (side-.632,-side+.632):
        m.box(*axis.p(s+x,distance(17)-rest*.5),.138,.431,.431,mid-waist-.127,'ccc7b9')
    # Paired infill rails outside. The inner handrails return into the first
    # and last uprights. The continuous top rails have true tangent bends.
    rr=[-side+.076,0,side-.076] if split else [-side+.075,-width/6,width/6,side-.075]
    for k,x in enumerate(rr):
        rim=k==0 or k==len(rr)-1
        for i,(d,h) in enumerate(strips):
            if i not in (0,4,8,12,16,17,21,25,29,33):continue
            p=axis.p(s+x,d-run*.51)
            station=d-run*.51
            for (d0,h0),(d1,h1) in zip(path,path[1:]):
                if d1<=station<=d0:
                    rail_h=h0+(h1-h0)*(station-d0)/(d1-d0)
                    break
            m.pole(*p,h-.012,.031 if rim else .024,rail_h-h+1.133,ALUMINIUM,10 if fine else 5)
            if fine:
                m.pole(*p,h,.063,.013,SHOE,16)
                m.pole(*p,h+.012,.051,.036,ALUMINIUM,16,.034)
        for height in ((.241,.46,.677,.898,1.098)if rim else (1.098,)):
            r=.038 if height>1 else .018
            pts=[pt(x,d,z+height)for d,z in path]
            if height>1:
                pts=[pt(x,OUT-run*.51,FOOT+.862),pt(x,OUT+.141,FOOT+.862),
                     pt(x,OUT+.141,FOOT+rise+height)]+pts+[
                    pt(x,IN-.149,DECK+height),pt(x,IN-.149,DECK+.783),pt(x,IN+run*.49,DECK+.783)]
            if fine:tube(m,elbow_path(pts,.092,5),r,ALUMINIUM,n=12 if height>1 else 7)
            else:
                for p,q in zip(pts,pts[1:]):m.rod(p,q,r,ALUMINIUM,6)


def guard(m,pts,z,fine,tone=ALUMINIUM,low=.183,top=1.082,spacing=1.97):
    """Tubular guard. A rounded return runs through all corner stations."""
    h=top-low
    for row in range(4):
        height=z+low+h*row/3
        path=[(*p,height)for p in pts]
        r=.043 if row==3 else .025
        if fine:tube(m,elbow_path(path,.069,4),r,tone,n=11 if row==3 else 7)
        else:
            for a,b in zip(path,path[1:]):m.rod(a,b,r,tone,5)
    stations=[pts[0]]
    for a,b in zip(pts,pts[1:]):
        d=math.dist(a,b)
        if d<.12:continue
        for u in seq(0,1,max(1,round(d/spacing)))[1:]:
            stations.append((a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1])))
    for x,y in stations:
        m.pole(x,y,z-.027,.032,top+.046,tone,9 if fine else 5)
        if fine:m.pole(x,y,z-.003,.061,.035,tint(tone,.68),10,.052)


def gallery(m,axes,bounds,fine):
    x,y,X,Y=bounds
    plan=box(x-IN+.416,y-IN+.416,X+IN-.416,Y+IN-.416).buffer(.416,quad_segs=6)
    # Match the glass returns and the existing deck at the internal foyer.
    plan=plan-box(x+7.24,y+7.24,X-7.24,Y-7.24)
    m.prism(plan,DECK-.511,.511,'cfc8b9','d1cfc3',bottom=True)
    for i,axis in enumerate(axes):
        def guardpoint(s):return axis.p(s,IN-.093)
        last=-axis.half-.75
        for s,w in places(i):
            guard(m,[guardpoint(last),guardpoint(s-.5*w+.048)],DECK,fine)
            last=s+.5*w-.048
            rake(m,axis,s,w,fine,w<10)
        guard(m,[guardpoint(last),guardpoint(axis.half+.75)],DECK,fine)
        # A mitred cap and underside drip across the perimeter landing.
        if fine:
            front=[(IN-.03,DECK-.525),(IN+.035,DECK-.525),(IN+.052,DECK-.515),
                   (IN+.058,DECK-.453),(IN+.031,DECK-.441),(IN-.03,DECK-.441)]
            axis.run(m,-axis.half-.744,axis.half+.744,front,'918e83')
            for s in axis.centres[1:-1]:
                m.beam(axis.p(s,-7.18),axis.p(s,.649),DECK-.846,.485,.351,'c4bfb1')
        corner=axes[(i+1)%4]
        for h in [.183,.483,.781,1.082]:
            bend=axis.p(axis.half+IN-.093,IN-.093)
            pts=[guardpoint(axis.half+.75),bend,corner.p(-corner.half-.75,IN-.093)]
            tube(m,elbow_path([(*p,DECK+h)for p in pts],.222,5),.043 if h>1 else .025,ALUMINIUM,n=9 if fine else 5)
