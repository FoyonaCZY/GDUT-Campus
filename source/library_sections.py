"""Library perimeter built from continuous elevation cuts.

The grid follows footprint 134. In each local section s goes along an
elevation and d points outwards. A shared corner aperture is subtracted
from BOTH adjacent screens; the corner pier stays inside that opening.
"""
import math
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
from geometry import Mesh,parts,seq,tint
from sections import sweep,profile,band,tube,elbow_path
from library_steps import gallery,guard,IVORY,ALUMINIUM,SHOE

NAME='图书馆 · 校史馆 · 外廊与楼梯'
FACE=.59
ROOF=35.46
CORNER=((29.97,35.46,'9ab4bd'),(23.71,35.46,'719952'),
        (21.45,30.64,'72944a'),(26.25,35.46,'84adca'))
# Perimeter coordinate, floor, clear lintel elevation, band colour, opening width.
OPENINGS=[
 [(27.625,14.24,18.52,'e1ab56',6.76),(19.375,23.71,27.98,'8bb6c9',6.885),
  (-19.375,23.71,28.08,'da8d54',6.865),(-19.375,14.24,18.52,'749c50',6.79),
  (-27.625,9.48,13.744,'df9a51',6.94)],
 [(-19.375,16.65,20.79,'98baca',6.92),(-11.125,26.25,30.644,'dd9256',6.8),
  (0,16.65,25.821,'cf7150',10.99),(19.375,21.45,25.54,'a7ab69',6.834),
  (27.625,11.85,16.205,'b3bba3',6.731)],
 [(-27.625,11.85,16.222,'b47e54',6.82),(-19.375,26.25,30.68,'e1a14e',6.86),
  (0,16.65,25.93,'65954a',11.62),(19.375,21.45,25.92,'edad60',6.89),
  (27.625,16.65,20.98,'93a7bb',6.92),(11.125,31.05,35.46,'68a2b1',6.78)],
 [(-19.375,26.25,30.68,'a1b9b4',6.84),(-11.125,16.65,20.95,'d88f49',6.89),
  (0,11.85,16.25,'69966e',10.98),(19.375,21.45,25.87,'b0cccf',6.91),
  (27.625,11.85,16.25,'e3b470',6.75)]]
VENTS=[
 [(-29.,30.9),(-11.,30.9),(4.,30.9),(6.,30.9),(16.,30.9),(30.,18.1),(11.8,16.76),(-32.,21.2)],
 [(-27.,20.2),(-16.,31.4),(-11.,22.1),(10.,29.7),(13.,13.73),(21.,28.3)],
 [(-27.,22.9),(-18.,32.7),(-12.,21.6),(14.,16.13),(16.3,16.13),(28.5,32.1)],
 [(-25.,13.81),(-11.,29.),(-5.32,29.),(-3.73,29.),(11.2,23.7),(24.31,17.9)]]

class Axis:
    def __init__(self,origin,u,span):
        self.origin=origin;self.u=u;self.n=(u[1],-u[0]);self.half=span*.5
        self.centres=[-self.half+.677,-31.75,-23.5,-15.25,-7.,7.,15.25,23.5,31.75,self.half-.677]
    def p(self,s,d):
        return (self.origin[0]+self.u[0]*s+self.n[0]*d,
                self.origin[1]+self.u[1]*s+self.n[1]*d)
    def v(self,s,d,z):return (*self.p(s,d),z)
    def run(self,m,a,b,section,c,mat='base'):
        sweep(m,[self.v(a,d,z) for d,z in section],
              (self.u[0]*(b-a),self.u[1]*(b-a),0.),c,mat)
    def slab(self,m,path,z,thick,col,top='c3c0b6'):
        m.prism(Polygon([self.p(s,d) for s,d in path]),z-thick,thick,col,top,bottom=True)
    def wall(self,m,a,b,d,z,t,c,mat='base'):
        m.wall(self.p(a,d),self.p(b,d),z,t-z,c,mat,(b-a)/16.5,(t-z)/5.55,(a+41.25)/16.5,(ROOF-t)/5.55)


def axes(bounds):
    x,y,X,Y=bounds;cx=(x+X)*.5;cy=(y+Y)*.5
    return (Axis((X,cy),(0,1),Y-y),Axis((cx,Y),(-1,0),X-x),
            Axis((x,cy),(0,-1),Y-y),Axis((cx,y),(1,0),X-x))


def cut_plan(ax,i):
    e=ax.half+FACE
    base=(13.85,11.46,11.46,11.46)[i]
    outer=box(-e,base,e,ROOF)
    # The low band projects one more storey over the northern flank.
    if i==0:outer=outer.union(box(-e,9.025,-15.25,base))
    if i==3:outer=outer.union(box(31.75,9.025,e,base))
    if i==1:outer=outer-box(-e,base,-31.75,13.85)
    holes=[box(s-w*.5,z-.05,s+w*.5,t) for s,z,t,_,w in OPENINGS[i]]
    if i==0:holes.extend([box(-5.19,14.23,5.19,29.554)])
    for side,j in ((-1,i),(1,(i+1)%4)):
        z,t,_=CORNER[j]
        lo,hi=(-e-.25,-31.75) if side<0 else (31.75,e+.25)
        holes.append(box(lo,z-.16,hi,t))
    return outer-unary_union(holes)


def panels(m,ax,i,fine):
    skin=cut_plan(ax,i)
    if not skin.is_valid:raise ValueError('Invalid screen winding')
    edge=ax.half+FACE
    xset={-edge,edge};yset={ROOF}
    for pg in parts(skin):
        for ring in [pg.exterior,*pg.interiors]:
            for x,y in ring.coords:
                xset.add(x);yset.add(y)
    # Split into rectangular regions between jambs. A folded reveal around
    # each boundary closes the actual depth of the cladding.
    xx=sorted(xset);yy=sorted(yset)
    for pg in parts(skin):
        for ring in [pg.exterior,*pg.interiors]:
            points=list(ring.coords)
            for (a,z),(b,h) in zip(points,points[1:]):
                if abs(a-b)<.001 and abs(abs(a)-edge)<.02:continue
                if abs(a-b)<.001:
                    m.beam(ax.p(a,FACE-.074),ax.p(a,-.082),min(z,h),.067,abs(h-z),'364453')
                else:
                    ax.run(m,min(a,b),max(a,b),[(.49,z),(.565,z),(.565,z-.053),(-.061,z-.053),
                           (-.061,z+.026),(.49,z+.026)],'394852')
    # The visible panels are separate folded cassettes in the native mesh.
    # One shared wall strip suffices for a distant or mobile representation.
    vents=set()
    def range_cuts(a,b,step,start):
        if not fine:return [a,b]
        extra=[start+step*j for j in range(1,90)if a+.154<start+step*j<b-.154]
        return [a,*extra,b]
    for lo,hi in zip(xx,xx[1:]):
        if hi-lo<.007:continue
        for bottom,top in zip(yy,yy[1:]):
            if top-bottom<.007:continue
            from shapely.geometry import Point
            if not skin.contains(Point(.5*(lo+hi),.5*(bottom+top))):continue
            xs=range_cuts(lo,hi,1.375,-41.25)
            levels=range_cuts(bottom,top,.926,-.654)
            if fine:ax.wall(m,lo,hi,.417,bottom,top,'27323e')
            for start,end in zip(xs,xs[1:]):
                for z,t in zip(levels,levels[1:]):
                    vent=any(start<=x<end and z<=h<t for x,h in VENTS[i])
                    tone=('c4cbd2','c4ced4','c6cdd5','c3ccd7')[(round(start*3)+round(t*4))%4]
                    if not fine:
                        ax.wall(m,start,end,FACE,z,t,tone,'screen')
                        continue
                    a=start+.008;b=end-.008
                    z1=z+.009;t1=t-.008
                    if t1<=z1+.025 or b<=a+.025:continue
                    toe=.382 if vent else 0.
                    if vent:vents.add((a,z1))
                    # The lower edge of the top-hung panel stands proud of
                    # the grid. The quadrilateral itself inclines, including
                    # the four folded flanges, pivots and scissors below it.
                    def pane(rise,trim=0):
                        y=FACE+rise
                        return [ax.v(a+trim,y+toe,z1+trim),ax.v(b-trim,y+toe,z1+trim),
                                ax.v(b-trim,y,t1-trim),ax.v(a+trim,y,t1-trim)]
                    front=pane(0.,.007)
                    m.tile(front,tone,'screen',(b-a)/16.5,(t1-z1)/5.55,(a+41.25)/16.5,(ROOF-t1)/5.55)
                    band(m,front,pane(-.008),'647285')
                    band(m,pane(-.008),pane(-.167),'344253')
                    if vent:
                        for u in (a+.052,b-.052):
                            tube(m,[ax.v(u,.493,t1-.084),ax.v(u,.682,z1+.296),ax.v(u,.874,z1+.113)],.014,SHOE,n=6)
                        m.beam(ax.p(a,FACE+toe),ax.p(b,FACE+toe),z1-.033,.093,.048,'465568')
    if not fine:
        for s,z in VENTS[i]:
            if skin.contains(box(s-.67,z-.375,s+.67,z+.375)):
                m.face([ax.v(s-.67,.889,z-.375),ax.v(s+.67,.889,z-.375),ax.v(s+.67,.61,z+.375),ax.v(s-.67,.61,z+.375)],'536374','fabric')
    return len(vents)


def pillar(m,xy,fine):
    x,y=xy
    if not fine:
        m.prism(Polygon(profile(x,y,1.139,1.139,.047,1)),.115,35.42,IVORY)
        return
    # Taper through a faced plinth into a constant-section pier. The shadow
    # gaps of the casing are recessed into the shaft, even at the corners.
    rings=[(.102,1.25),(.238,1.25),(.264,1.227),(.299,1.146)]
    for j in range(1,13):
        z=.31+1.123*j
        rings.extend([(z-.011,1.146),(z-.005,1.126),(z+.006,1.126),(z+.013,1.146)])
    rings.extend([(35.24,1.146),(35.37,1.229),(35.56,1.229)])
    for j,(z,w)in enumerate(rings):
        ring=[(a,b,z)for a,b in profile(x,y,w,w,.042,3)]
        if j:band(m,prev,ring,'a29b8d' if w==1.126 else IVORY,reverse=True)
        prev=ring


def fin(m,ax,u,v,z,front,c,fine):
    # The lower granite lip continues under the painted metal valance.
    if fine:
        ax.run(m,u,v,[(front-.039,z+.295),(front+.063,z+.286),(front+.077,z+.269),
                       (front+.077,z-.436),(front+.065,z-.459),(front-.056,z-.459),
                       (front-.056,z-.383),(front-.039,z-.371)],c)
        ax.run(m,u+.015,v-.015,[(front-.067,z+.302),(front+.088,z+.3),(front+.091,z+.271),
                      (front+.055,z+.272),(front+.049,z+.285),(front-.073,z+.286)],ALUMINIUM,'extrusion')
        for t in (u+.298,u+.786,v-.786,v-.298):
            for d,h in ((front+.089,z-.253),(front+.089,z+.019)):
                tube(m,[ax.v(t,d-.024,h),ax.v(t,d+.018,h)],.021,SHOE,n=8)
    else:
        m.beam(ax.p(u,front),ax.p(v,front),z-.46,.152,.754,c)


def balcony(m,glass,ax,s,z,t,col,w,fine,central=False):
    # Side cheeks go all the way from the outer screen to the recessed
    # glazing. The front curb projects beyond BOTH jambs of the opening.
    left,right=s-w/2,s+w/2
    a,b=left-.929,right+.929
    reach=1.918
    if central:
        a,b=-6.806,6.806
        reach=1.626
    if central and z>15:
        rim=[(a,reach),(-3.961,reach),(-3.961,-1.531),(3.961,-1.531),(3.961,reach),(b,reach)]
    else:rim=[(a,reach),(b,reach)]
    path=[(a,-4.734),*rim,(b,-4.734)]
    ax.slab(m,path,z,.389,'cccac1')
    for (u,y),(v,y1)in zip(rim,rim[1:]):
        if v>u:fin(m,ax,u,v,z,y,col,fine)
        else:m.beam(ax.p(u,y),ax.p(v,y1),z-.436,.151,.708,col)
    turn=[(a,.432),*rim,(b,.432)]
    for (u,d),(v,e) in [(turn[0],turn[1]),(turn[-2],turn[-1])]:
        m.beam(ax.p(u,d),ax.p(v,e),z-.437,.152,.728,col)
    guard(m,[ax.p(u,d) for u,d in turn],z+.272,fine,'c5c9c3',.131,.939,2.128)
    # The stepped plinth, tapered webs and hanging gussets carry the balcony
    # below the tinted band. Stops are inside the realistic projection.
    for u in (a+.621,b-.621):
        ax.run(m,u-.138,u+.138,[(-.283,z-.386),(reach-.136,z-.386),
               (reach-.133,z-.53),(.812,z-.707),(-.275,z-.707)],'888786')
        if fine:
            for d in (u-.128,u+.128):
                tube(m,[ax.v(d,reach-.042,z-.452),ax.v(d,.458,z-.698)],.032,SHOE,n=10)
    if t is None:return
    ax.slab(m,[(left,-4.69),(right,-4.69),(right,.53),(left,.53)],t+.132,.165,'a3a18f')
    for x in (left,right):
        m.beam(ax.p(x,-4.62),ax.p(x,.526),z,.151,t-z,IVORY)
    depth=-3.941 if central else -2.979
    panes=max(4,round(w/1.39))
    for j in range(panes):
        u=left+w*j/panes;v=u+w/panes
        # The deep stack wall remains behind these independently framed leaves.
        glass.wall(ax.p(u+.031,depth),ax.p(v-.031,depth),z+.063,t-z-.118,'8ba3b0','shop_glass')
        m.beam(ax.p(u,depth-.062),ax.p(u,depth+.063),z,.067,t-z,FRAME)
        for dz in [1.084,2.354]:
            if z+dz<t-.1:m.beam(ax.p(u,depth),ax.p(v,depth),z+dz,.081,.05,FRAME)
        if fine:
            for dz in (.021,t-z-.091):
                m.beam(ax.p(u,depth+.021),ax.p(v,depth+.021),z+dz,.1,.061,FRAME)
            if j in (panes//2-1,panes//2):
                door=v-.17 if j<panes//2 else u+.17
                tube(m,elbow_path([(ax.v(door,depth, z+dz)) for dz in (.817,1.485)],.01),.021,STEEL,n=10)


FRAME='43505a'
STEEL='adb8bd'


def corner_bays(m,axes,fine):
    """L-shaped floor and continuous return rail around a free corner pier."""
    for j,(z,top,c)in enumerate(CORNER):
        ax=axes[j];back=axes[(j-1)%4]
        def q(u,v):return (-ax.half+u,-v)
        a=ax.half-31.75;b=back.half-31.75
        for height,edge,tone in [(z,-.456,c)]+([(z+4.803,2.24,'d68449')]if top-z>8 else []):
            points=[(a,edge),(.23+edge,edge),(edge,.23+edge),(edge,b)]
            outline=[*points,(4.783,b),(4.783,4.783),(a,4.783)]
            ax.slab(m,[q(u,v) for u,v in outline],height,.445,tone,'c4c0b2')
            guard(m,[ax.p(*q(u,v))for u,v in points],height,fine,'bec6bf' if edge>0 else c)
            for (u,v),(u1,v1) in zip(points,points[1:]):
                m.beam(ax.p(*q(u,v)),ax.p(*q(u1,v1)),height-.437,.107,.574,tone)
        outline=[(a,-.581),(-.581,-.581),(-.581,b),(4.671,b),(4.671,4.671),(a,4.671)]
        if top<ROOF-.05:ax.slab(m,[q(u,v)for u,v in outline],top+.083,.121,'aca28b')


def roofscreen(m,ax,fine):
    # Horizontal fins with folded tails. The mechanical pavilions and the
    # brightly coloured fin walls are behind, never a solid front panel.
    a=-ax.half-FACE;b=-a
    for j in range(15):
        z=35.482+.184*j
        if fine:
            sec=[(.419,z+.041),(.601,z+.015),(.62,z+.006),(.621,z-.027),(.608,z-.038),
                 (.413,z-.021),(.392,z-.01),(.393,z+.026)]
            ax.run(m,a,b,sec,'c4c6c3','extrusion')
        else:m.beam(ax.p(a,.515),ax.p(b,.515),z-.032,.215,.066,'c7c4bb')
    for i,u in enumerate(seq(a+.041,b-.041,round((b-a)/3.52))):
        m.beam(ax.p(u,.325),ax.p(u,.423),35.43,.094,2.738,'a5a59e')
        if fine:
            for z in [35.75,36.68,37.859]:
                ax.run(m,u-.059,u+.059,[(.376,z-.039),(.557,z-.047),(.602,z+.021),
                           (.372,z+.058)],'97988e','extrusion')


def structure(bounds,fine=False):
    m=Mesh('01 校园地标',NAME,cad=134)
    glass=Mesh('16 玻璃隔断',NAME+' · 透明扇')
    sides=axes(bounds)
    from library_entry import lower
    lower(m,glass,sides,fine)
    gallery(m,sides,bounds,fine)
    for i,ax in enumerate(sides):
        for u in ax.centres[:-1]:pillar(m,ax.p(u,-.677),fine)
        panels(m,ax,i,fine)
        roofscreen(m,ax,fine)
        # The main return on each side is a real underside, cut at the
        # inside square to retain the library reading hall and its void.
        for lo,hi,h in ([(-ax.half,-15.25,9.025),(-15.25,ax.half,13.85)] if i==0 else
                        [(-ax.half,31.75,11.46),(31.75,ax.half,9.025)] if i==3 else
                        [(-ax.half,-31.75,13.85),(-31.75,ax.half,11.46)] if i==1 else
                        [(-ax.half,ax.half,11.46)]):
            for u in ax.centres:
                if abs(u)>ax.half-1. or not lo+.16<u<hi-.16:continue
                m.beam(ax.p(u,-6.724),ax.p(u,.307),h-.229,.337,.256,'c7c1b7')
                if fine:
                    for a in (u-.211,u+.211):
                        ax.run(m,a-.032,a+.032,[(-6.712,h-.184),(.228,h-.184),(.228,h-.131),(-6.712,h-.131)],'a39e8d')
        for s,z,t,c,w in OPENINGS[i]:
            balcony(m,glass,ax,s,z,t,c,w,fine)
    # Partition the full L-shaped soffits at the actual elevation changes,
    # without double slabs or a floating outer lip at a corner.
    x,y,X,Y=bounds
    podium=box(x-.555,y-.555,X+.555,Y+.555)-box(x+6.45,y+6.45,X-6.45,Y-6.45)
    east_end=(x+X)*.5+31.75
    north=box(east_end,y-1,X+1,(y+Y)*.5-15.25)
    south=box(east_end,(y+Y)*.5-15.25,X+1,Y+1)
    for shape,h in [(podium&north,9.025),(podium&south,13.85),((podium-north-south)-box(x+4.55,y+4.55,X-4.55,Y-4.55),11.46)]:
        m.prism(shape,h,.316,'d8d3c9','d8d3c9',bottom=True)
    m.prism(box(x+4.55,y+4.55,X-4.55,Y-4.55)-box(x+6.45,y+6.45,X-6.45,Y-6.45),
            11.457,.393,'ded7ca','cdcabc',bottom=True)
    m.prism(box(x-.551,y-.551,X+.551,Y+.551)-box(x+4.55,y+4.55,X-4.55,Y-4.55),
            35.466,.393,'e0ddd4','c9c6ba',bottom=True)
    for z,t,c in ((14.24,None,'f2efe7'),(18.79,23.248,'d58252'),(23.71,29.554,'709652')):
        balcony(m,glass,sides[0],0.,z,t,c,10.38,fine,True)
    corner_bays(m,sides,fine)
    return m,glass
