"""Site surfaces, streets, bridges and planting masks."""
from architecture import *
from shapely.ops import substring,triangulate
from shapely import contains_xy
import layout as land
from west_six import CUT as shopping_court
def band(line,width):
    return line.buffer(width*.5,quad_segs=6)
def stripe_line(m,line,z,c,w=.14,dash=4,gap=6):
    if line.is_empty:return
    if line.geom_type!='LineString':
        for a in getattr(line,'geoms',[]):stripe_line(m,a,z,c,w,dash,gap)
        return
    pos=1.2
    while pos+dash<=line.length:
        a,b=[line.interpolate(d).coords[0] for d in (pos,pos+dash)]
        m.stroke([a,b],z,w,c)
        pos+=dash+gap
def zebra(m,x,y,cycle,vertical=True):
    for j in range(-4,5):
        xx=x+(.72*j if vertical else 0);yy=y+(0 if vertical else .72*j)
        sx,sy=(.185,1.825) if vertical else (1.825,.185)
        stripe=rect(xx-sx,yy-sy,xx+sx,yy+sy)
        m.poly(stripe-cycle,.065,'e9e6d9')
        m.poly(stripe&cycle,.083,'e9e6d9')
def viaduct(sc):
    """Separated road decks at the GDUT passage."""
    m=Mesh('08 道路桥梁','中环西路 · 广工通道')
    midline=LineString([(x,y)for x,y in mid.coords if -142<x<332])
    def elev(x):
        t=min(1,max(0,(144-abs(x-95.8))/113))
        return .085+5.82*(3*t*t-2*t*t*t)
    # Smooth longitudinal profile above the ground-level crossing.
    pts=[(mid.interpolate(d).coords[0],d) for d in seq(0,mid.length,round(mid.length/4))]
    for (a,u),(b,v) in zip(pts,pts[1:]):
        if b[0]<-48 or a[0]>240:continue
        n=perp(a,b)
        na=perp(mid.interpolate(max(0,u-3)).coords[0],mid.interpolate(min(mid.length,u+3)).coords[0])
        nb=perp(mid.interpolate(max(0,v-3)).coords[0],mid.interpolate(min(mid.length,v+3)).coords[0])
        aa=elev(a[0]);bb=elev(b[0])
        def point(p,q,d,h):return (*offset(p,q,d),h)
        def deck(w1,w2,dh,c):
            m.face([point(a,na,w2,aa+dh),point(b,nb,w2,bb+dh),point(b,nb,w1,bb+dh),point(a,na,w1,aa+dh)],c)
        deck(-15.9,15.9,0,'636a72')
        # Perforated fences on the elevated road flanking the passage.
        if 51<a[0]<141:
            a0=offset(a,na,-15.68);b0=offset(b,nb,-15.68)
            m.tile([(*a0,aa+.16),(*b0,bb+.16),(*b0,bb+1.86),(*a0,aa+1.86)],'c8ced1','net',1.45,1)
            for t in (.46,1.42,1.87):m.rod((*a0,aa+t),(*b0,bb+t),.053,'dadee0')
            m.pole(*a0,aa+.09,.062,1.834,'d2d6d4',8)
        deck(-1,1,.105,'92aa54')
        for i in [-1,1]:
            deck(*sorted([i*12.25,i*15.9]),.08,'c0c1b8')
            for w in [1.33,11.92,4.9,8.4]:
                if w in (4.9,8.4) and int(u/4)%3:continue
                deck(*sorted([i*w,i*(w+.15)]),.03,'f3f2e9')
            a0=offset(a,na,i*15.9);b0=offset(b,nb,i*15.9)
            bot1,bot2=(aa-.73,bb-.73) if 72<(a[0]+b[0])/2<120 else (-.08,-.08)
            m.face([(*a0,bot1),(*b0,bot2),(*b0,bb+.14),(*a0,aa+.14)],'bbb9b1','fabric')
            if max(aa,bb)>.25:
                for t in (.38,.78,1.15):
                    m.rod((*a0,aa+t),(*b0,bb+t),.059,'eae8dc')
                m.pole(*a0,aa,.09,1.19,ivory)
        if 72<(a[0]+b[0])/2<120:
            deck(-15.9,15.9,-.75,'b4b5ae')
            m.face([point(a,na,-15.85,aa-.72),point(b,nb,-15.85,bb-.72),point(b,nb,15.85,bb-.72),point(a,na,15.85,aa-.72)],'bfc6c2')
    for x in [77.7,87.1,104.5,113.8]:
        m.box(x,-213,.03,.88,32,5.24,'c6c2bb')
        m.box(x,-213,4.79,2.7,32,.6,'c6c2bb')
        for i in range(8):
            m.box(x,-227+i*4,2.11,1.03,3.7,1.27,'91a9b0')
    sc.finish(m)
    sc.poi('广工通道',95.8,-210,2.7,86,.09,.21,'道路','挑战路 中环西路 东区')
def streets(sc):
    m=Mesh('08 道路桥梁','校园道路与人行道')
    plot=base.buffer(-.12)
    from street_details import marking
    pieces=[];walks=[];side=[];ribbons=[];red=[];strips=[]
    bridgepatch=rect(-54,-260,245,-184)
    for name,w,l,k in roads:
        if k=='walk':walks.append(band(l,w));continue
        p=band(l,w)
        if l==mid:p=p-bridgepatch
        pieces.append(p)
        pad=3.2 if k in ('cycle','axis','ring') else (1.28 if k=='lane' else 2.1)
        side.append(p.buffer(pad,quad_segs=4))
        if k=='cycle' or name in ('环教北路','东苑二横路'):
            ribbons.append(p-band(l,w-4.8))
            if name.startswith('挑战'):red.append(p-band(l,w-4.8))
        if k in ('main','axis','cycle','ring','outer'):
            strips.append(band(l,w-.52)-band(l,w-.82))
    axis_band=band(LineString([(95.8,-195),(95.8,61)]),17.4)
    pieces.append(axis_band)
    side.append(axis_band.buffer(4.35))
    asphalt=clean((union(pieces)&plot).buffer(5.9,quad_segs=8).buffer(-5.9,quad_segs=8).simplify(.085))
    walk=clean((union(walks)&plot)-asphalt)
    cycle=clean((union(ribbons)&asphalt)-asphalt.buffer(-2.42))
    # Continuous coloured surfaces around the two main junctions.
    crossing=union([rect(53,-195,138,75),rect(62,38,126,75)])
    cycle=clean((cycle-crossing)|((asphalt-asphalt.buffer(-3.52))&crossing))
    spine=rect(87.09,-138.22,104.51,49.1)
    red=clean((spine&asphalt)-rect(91.52,-139,100.08,50)-rect(84,-22,88.87,-14))
    # The filmed front of Innovation A/B is asphalt right up to the yellow
    # edge lines. Retain the painted lanes beyond this surveyed section.
    cycle=clean((cycle|red)-rect(233.481,-156.,379.088,-140.18))
    for y in (-154.013,-142.783):
        right=354.119 if y>-145 else 378.95
        m.box((right+233.5)*.5,y,.094,right-233.5,.09,.009,'d7ac47')
    sidewalk=clean(union(side).intersection(plot).difference(asphalt).difference(walk).simplify(.16))
    land.roadway=asphalt
    land.footpaths=walk
    land.borders=sidewalk
    m.surface(asphalt,.061,'road')
    m.surface(walk,.088,'walk','ffede1')
    for a,b,d,v in edges(walk):
        if d>.048:m.wall(a,b,-.033,.121,'938f83')
    m.surface(sidewalk,.124,'walk')
    for a,b,d,v in edges(sidewalk):m.wall(a,b,-.035,.159,'aaa8a1')
    m.poly(cycle-red,.079,'269ed9','asphalt',4.5)
    m.poly(red,.079,'bf5746','asphalt',4.5)
    m.poly(union(strips)-asphalt.buffer(-.46),.093,'d8d7c8')
    skip_dashes=union([disk(95.8,y,12.3) for y in (67.1,-155.6)])
    for name,w,l,k in roads:
        route=l-skip_dashes
        if name=='西苑横路':route=route-rect(-592.,-415.,-466.,-399.)
        if k in ('main','axis','cycle','outer'):stripe_line(m,route,.069,'f2bf56',.166,4.3,4.6)
        if k=='ring':
            # Break both median and lane lines across the offset intersection.
            where=l.difference(bridgepatch).difference(rect(-519.71,-259,-466.06,-208)) if l==mid else l
            for part in getattr(where,'geoms',[where]):
                if part.length<5:continue
                m.poly(band(part,1.75),.106,'819856','grass')
                for t in [-8.4,-4.9,4.9,8.4]:stripe_line(m,part.offset_curve(t),.088,'efedda',.145,4.7,5.7)
    marking(m,asphalt)
    for x,y in [(359.6,67),(95.8,-406.5),(610,67),(-581.4,-406.5)]:
        for i in (-1,1):
            zebra(m,x,y+i*11,cycle,True)
            zebra(m,x+11*i,y,cycle,False)
    for x in [359.6]:
        for y in [96,189,225,340]:
            for j in range(-5,6):m.box(x+j*.81,y,.101,.69,2.3,.042,'eac256' if j%2 else '393c3f')
    for z in (95.8,359.6):
        for sy in seq(-123,34,2):
            for sign1 in [-1,1]:
                xx=z+2*sign1
                m.stroke([(xx,sy+3*sign1),(xx,sy-2*sign1)],.102,.18,white)
                m.stroke([(xx-.69,sy-.93*sign1),(xx,sy-2*sign1),(xx+.69,sy-.93*sign1)],.102,.18,white)
    reserve(union([asphalt,sidewalk,walk,mid.buffer(17)]))
    sc.finish(m)
    viaduct(sc)
    import junction
    junction.build(sc)
    # Water crossings retain their own decks and handrails.
    m=Mesh('08 道路桥梁','环教路与湖畔步桥')
    for name,w,l,k in roads:
        for q in getattr(l.intersection(water),'geoms',[l.intersection(water)]):
            if q.length<1.4:continue
            s=l.project(Point(q.coords[0]));t=l.project(Point(q.coords[-1]))
            arc=substring(l,max(0,s-3.8),min(l.length,t+3.8))
            p=path(list(arc.coords),w+2.55 if k!='walk' else w+.45)
            m.prism(p,-.57,.611,'9e9c8f','8e8e84',bottom=True)
            for shift in [-1,1]:
                curve=arc.offset_curve(shift*(w/2+(1.2 if k!='walk' else .16)))
                for a,b in zip(curve.coords,list(curve.coords)[1:]):rail(m,a,b,.15,1.05,'e5e3dc',True)
            if q.length>30:
                for u in [.25,.5,.75]:
                    pt=q.interpolate(u,normalized=True)
                    m.pole(pt.x,pt.y,-2,.77,1.57,'a1a297')
    from waterfront import bridges
    bridges(m)
    sc.finish(m)
    sc.poi('创新大道',359.6,244,3,110,.15,.23,'道路')
    sc.poi('知行大道',226,67.1,4,156,-1.22,.27,'道路')
    sc.poi('东门',828.08,65.48,2.95,55.,1.788,.192,'道路')
    sc.poi('西北门',-508.79,-200.02,2.1,37.,-2.997,.157,'道路','教学区西北门 板球场西北门 环教西路 大学城中环西路')
def terrain(sc):
    m=Mesh('00 地形水系','校区地块')
    # Bounded land surface with inset water and a slim, solid cut edge.
    m.prism(base,-12,10.7,'8a8679','738979',bottom=True)
    soil=clean(base-water-shopping_court)
    for a,b,d,v in edges(soil):m.wall(a,b,-1.31,1.31,'ffffff','wall',d/4,.35)
    m.surface(soil,0,'lawn','a5d79f')
    natural=clean(union(G)&soil)
    m.surface(natural,.021,'lawn')
    land.natural=natural
    sc.finish(m)
    m=Mesh('00 地形水系','团结湖 · 河涌水面')
    m.poly(water,-.74,'458882','water',44)
    rim=water.buffer(.55).difference(water)
    m.poly(rim,.052,'a8a084','concrete',4)
    for i in range(3):
        margin=water.buffer(-1.25*i).difference(water.buffer(-1.25*(i+1)))
        m.poly(margin,-.682-i*.016,['648e7c','598b7f','4e8883'][i],'water',19)
    sc.finish(m)
    # Reconstructed low mounds at the wooded west shore and island park.
    patches=[(126,342,53,77,7.8),(155,434,39,56,5.9),(31,477,58,56,4.7),(-851,-297,47,36,4.4),
             (-294,-551,68,86,5.3),(851,405,48,38,3.6),(234,81,26,8,1.2),(-42,29,73,26,3.1)]
    land.mounds=patches
    barriers=union([land.roadway.buffer(2.45),union(built).buffer(3),water.buffer(2.9),union(reserved).buffer(.5),union(plazas)])
    land.slopeMask=base.difference(barriers)
    def height(x,y):
        z=.0
        for a,b,u,v,h in patches:
            d=1-((x-a)/u)**2-((y-b)/v)**2
            if d>0:z+=d*d*h
        return z
    land.hillZ=height
    m=Mesh('00 地形水系','湖西与公园缓坡')
    for a,b,u,v,h in patches:
        r=affinity.scale(disk(a,b,1,29),u,v,origin=(a,b))
        p=r.intersection(land.slopeMask)
        if p.is_empty:continue
        pts=[(x,y)for x in np.arange(a-u,a+u,4)for y in np.arange(b-v,b+v,4)if p.contains(Point(x,y))]
        seed=union([segmentize(p.boundary,3.5),MultiPoint(pts)])
        for t in triangulate(seed):
            if not p.covers(t.centroid):continue
            coords=list(orient(t,1).exterior.coords)[:3]
            ps=[(x,y,height(x,y)*min(1,p.boundary.distance(Point(x,y))/6)+.019) for x,y in coords]
            m.face(ps,'a5e8b6','lawn',[(x/4.35,y/4.35)for x,y in coords])
    sc.finish(m)
def ground(sc):
    streets(sc)
    terrain(sc)
    from waterfront import promenade
    promenade(sc)
    m=Mesh('08 道路桥梁','楼前铺装与草坪')
    # Inset pedestrian aprons and courtyard walkways avoid z-fighting with streets.
    blocks=union(built)
    bedset=union(plantbeds)
    paving=clean(union([blocks.buffer(2.87,quad_segs=3),*plazas]).difference(water).difference(land.roadway).difference(bedset).difference(shopping_court))
    m.surface(paving,.146,'walk')
    m.poly(bedset,.156,'9bb956','grass',8)
    for p in plantbeds:
        m.poly(p.buffer(.16).difference(p),.166,'bdbdaf')
    land.paving=paving
    reserve(paving);reserve(bedset)
    sc.finish(m)
