"""Section-driven dining halls. Drawing axes are east, south and up.
The two footprints retain their internal courts. Build the public sides
explicitly so a generic window band cannot close a landing or shop entrance.
"""
from architecture import *
import east_flight as flight

FRAME='414d51'
CREAM='e2dcca'
GREEN='375d51'
EAST_FLOOR=flight.TOP
WEST_FLOOR=5.25
CX,CY=flight.CX,flight.CY
RADIUS=flight.SPEC['wallRadius']

def circle_at(y,r):
    return CX+sqrt(r*r-(y-CY)**2)

def arc_between(a,b,r):
    return [(circle_at(y,r),y) for y in seq(a,b,max(2,round((b-a)/.68)))]

def east_plan(g,r):
    pts=list(g.exterior.coords)
    lo=next(j for j,(x,y) in enumerate(pts) if abs(y+334.3)<.04 and x>-39)
    hi=next(j for j,(x,y) in enumerate(pts) if abs(y+374.11)<.04 and x>-44)
    return Polygon(pts[:lo]+arc_between(-374.11,-334.3,r)[::-1]+pts[hi+1:],
                   [hole.coords for hole in g.interiors])

def band(m,pts,z,h,c):
    for a,b in zip(pts,pts[1:]):
        m.wall(a,b,z,h,c)

def guard(m,pts,z,c=GREEN,rows=(.23,.49,.75,1.035)):
    # Continuous swept rails follow the actual edge, with fewer posts than
    # curve samples. No translucent railing card across a doorway.
    path=LineString(pts)
    for a,b in zip(pts,pts[1:]):
        for h in rows:m.rod((*a,z+h),(*b,z+h),.037 if h<1. else .047,c,8)
    for t in seq(0,path.length,max(1,round(path.length/1.96))):
        x,y=path.interpolate(t).coords[0]
        m.pole(x,y,z,.036,1.047,c,8)
        m.pole(x,y,z,.072,.044,'727b74',10)

def drawn_glass(m,pts,z,top,divisions=3):
    # Keep the glass module at a physical scale through each turn.
    along=0
    for a,b in zip(pts,pts[1:]):
        d=math.dist(a,b)
        m.wall(a,b,z,top-z,'c2ced3','glazing',d/15.,.5,along/15.,0.)
        along+=d
    curve=LineString(pts)
    for t in seq(0,curve.length,max(1,round(curve.length/1.39))):
        x,y=curve.interpolate(t).coords[0]
        m.pole(x,y,z,.044,top-z,FRAME,8)
    for i in range(1,divisions):
        for a,b in zip(pts,pts[1:]):
            m.beam(a,b,z+(top-z)*i/divisions,.084,.052,FRAME,.004)

def secondary(m,outline,omit,upper,roof):
    # Use one structural perimeter, including the open inner light well.
    for a,b,length,normal in edges(outline):
        if omit(a,b):continue
        face='glazing' if length>4.1 else 'clad'
        for low,high in [(.11,upper-.38),(upper,roof)]:
            m.wall(a,b,low,high-low,'e2e3da',face,length/14,.5 if face=='glazing' else 1.)
        if length>3:
            for t in seq(0,1,max(1,round(length/5.52)))[:-1]:
                x,y=at(a,b,t)
                m.pole(x,y,.077,.161,roof-.077,CREAM,16)
            for h in [upper-.54,upper+.08,roof-.23]:
                m.beam(a,b,h,.16,.103,'ccc4b5')
        if length>6:
            rail(m,a,b,roof+.54,.96,'727d78')

def curved_flight(m):
    """Radial risers, folded concrete waist and two continuous cheek walls."""
    point=flight.xy
    half=flight.HALF
    yellow='efa314'
    trim='414448'
    def quad(a,b,c,d,col):
        m.face([a,b,c,d],col)
    def at(s,w,z):
        return (*point(s,w),z)
    # Each interval has a constant slope on the structural underside. Slice
    # platforms too, so neither a parapet nor a tread cuts across a bend.
    for start,end,low,high in flight.steps():
        rise=high-low
        n=max(1,math.ceil((end-start)/.32))
        if rise>0:
            m.wall(point(start,half),point(start,-half),low,rise,'a39c90')
            m.beam(point(start+.04,-half),point(start+.04,half),high+.001,.028,.003,'6c706c')
        for i in range(n):
            a=start+(end-start)*i/n
            b=start+(end-start)*(i+1)/n
            za=low+rise*i/n
            zb=low+rise*(i+1)/n
            tread=[at(a,-half,high),at(b,-half,high),at(b,half,high),at(a,half,high)]
            m.face(tread,'d5d2c8','plaza',[(a/2.4,0),(b/2.4,0),(b/2.4,half/1.2),(a/2.4,half/1.2)])
            quad(at(a,-half,za-.265),at(a,half,za-.265),at(b,half,zb-.265),at(b,-half,zb-.265),'b6b3a6')
            for side in (-1,1):
                w=side*half
                inside=side*(half-.034)
                outside=side*(half+.118)
                m.face([at(a,w,high),at(b,w,high),at(b,w,zb-.265),at(a,w,za-.265)][::side],'c0bbae')
                for offset,orientation in [(inside,side),(outside,-side)]:
                    m.face([at(a,offset,za-.245),at(b,offset,zb-.245),
                            at(b,offset,zb+1.015),at(a,offset,za+1.015)][::orientation],yellow)
                for dz in (-.245,1.015):
                    m.face([at(a,inside,za+dz),at(b,inside,zb+dz),at(b,outside,zb+dz),
                            at(a,outside,za+dz)][::side if dz>0 else -side],trim if dz>0 else 'c4b9a2')
                cap=(inside+outside)/2
                m.rod(at(a,cap,za+1.039),at(b,cap,zb+1.039),.044,trim,10)
                for s,h in ((a,za),(b,zb)):
                    if abs(s)<.00001 or abs(s-flight.TOTAL)<.00001:
                        u,v=sorted([inside,outside])
                        posts=[point(s,u),point(s,v)]
                        m.wall(*posts[::-1 if s<1 else 1],h-.245,1.26,yellow)
            for dh in (.54,1.013):
                m.rod(at(a,0,za+dh),at(b,0,zb+dh),.033,'919b99',10)
    # Centre posts follow the nosings and terminate at the last riser.
    for i,(a,b,lo,hi) in enumerate(flight.steps()):
        if i%4==0 or hi==lo:
            m.pole(*point(a),lo,.029,1.037,'747b77',10)
    m.pole(*point(flight.TOTAL),flight.TOP,.029,1.037,'747b77',10)
    # A radial bent supports the top landing without filling the underpass.
    s=flight.TOTAL+.44
    for side in (-1,1):
        m.column(*point(s,side*1.92),.14,.225,EAST_FLOOR-.62,'stucco',1.,20)
    m.beam(point(s,-2.29),point(s,2.29),EAST_FLOOR-.796,.455,.317,'c8c3b9')

def stair_sector(a,b,inside,outside):
    return Polygon(flight.arc(a,b,inside)+flight.arc(b,a,outside))


def east(m,g):
    from frontage import prepare
    prepare()
    register(g)
    under,roof=EAST_FLOOR-.48,10.64
    outline=east_plan(g,RADIUS-.59)
    upper=east_plan(g,RADIUS+2.01)
    cap=east_plan(g,RADIUS+2.78)
    assert outline.is_valid and upper.is_valid and cap.is_valid
    # A fan-shaped arrival connects the two walking lanes to the gallery.
    # The board edge is outside the inner rail until the last riser.
    foot,tip=flight.TOTAL,flight.END
    edge=RADIUS+1.95-flight.R
    outer=flight.HALF+.112
    upper=union([upper,stair_sector(foot,tip,edge-.51,outer)])
    m.prism(upper,under,.48,CREAM,'d2ccbe',bottom=True)
    ya=flight.xy(tip,edge)[1]
    yb=flight.xy(foot,edge)[1]
    for a,b in [(-374.11,ya),(yb,-334.30)]:
        guard(m,arc_between(a,b,RADIUS+1.95),EAST_FLOOR)
        band(m,arc_between(a,b,RADIUS+2.014),under+.063,.034,'b7af9b')
    guard(m,flight.arc(foot,tip,outer-.046)+[flight.xy(tip,edge)],EAST_FLOOR)
    m.prism(cap,roof,.54,'e5ded0','c1bfba',bottom=True)
    def arc(a,b):
        return min(a[0],b[0])>-43.37 and abs(a[1]-b[1])>.12 and min(a[1],b[1])>=-374.12 and max(a[1],b[1])<=-334.29
    secondary(m,outline,arc,EAST_FLOOR,roof)
    for start,end in [(-374.11,-350.29),(-340.79,-334.3)]:
        drawn_glass(m,arc_between(start,end,RADIUS-.59),.159,under)
    # The upper vestibule is recessed into the same sector as the landing.
    wall=RADIUS-.59-flight.R
    left,right=flight.TOTAL-.71,flight.END+.71
    for start,end in [(-374.11,flight.xy(right,wall)[1]),(flight.xy(left,wall)[1],-334.30)]:
        drawn_glass(m,arc_between(start,end,RADIUS-.59),EAST_FLOOR,roof,4)
    for s in [left,right]:
        m.beam(flight.xy(s,wall-2.42),flight.xy(s,wall),EAST_FLOOR,.128,roof-EAST_FLOOR,'c6bfaa')
    drawn_glass(m,flight.arc(right,left,wall-2.42),EAST_FLOOR,roof,3)
    # Separate the entry reveal from the window returns. Leave the central
    # double doors open, with a floor behind them instead of a painted wall.
    sy=-345.54
    from dining_room import envelope
    from street_surfaces import prepare as prepare_floor
    prepare_floor()
    envelope(m,sy)
    for s in (-1,1):
        yy=sy+s*4.75
        m.beam((-38.45,yy),(circle_at(yy,RADIUS-.59),yy),.17,.162,under-.17,CREAM)
        m.beam((circle_at(yy,RADIUS-.59),yy),(-31.25,yy),.16,.121,under-.16,'938b7d')
        m.wall((-32.04,sy+min(s*1.63,s*4.75)),(-32.04,sy+max(s*1.63,s*4.75)),.622,2.88,'a2b7b8','shop_glass')
        for delta in [1.63,2.92,4.64]:
            m.box(-32.005,sy+s*delta,.622,.126,.089,2.923,FRAME)
    m.box(-31.772,sy,3.521,1.136,9.62,under-3.521,'5e4839')
    for i in range(3):
        m.box(-30.27-.38*i,sy,.102,.382,9.58,.208+.156*i,'949284','d1cbbf')
    guard(m,arc_between(-374.11,-334.3,RADIUS+2.71),roof+.54,'677577')
    for yy in [-367.5,-359.14,-353.49,-350.66,-340.32,-335.17]:
        xx=circle_at(yy,RADIUS+.27)
        m.column(xx,yy,.10,.315,under-.10,'stucco',.968,24)
        m.pole(xx,yy,under-.31,.328,.31,CREAM,24,.452)
    # Carry the overhang back to the floor framing. Stop the edge at
    # the arc: the old long tie beams projected beyond the roof.
    for yy in (-372.8,-368.,-363.2,-358.85,-353.76,-350.44,-345.51,-340.38,-336.21):
        a=(circle_at(yy,RADIUS-.59),yy)
        outer=(circle_at(yy,RADIUS+2.73),yy)
        m.beam(a,outer,roof-.214,.224,.222,'ccc8bd')
    curved_flight(m)
    fore=Polygon([(-45,-384),(-22,-384),(-19.6,-330),(-42,-327),(-54,-344)])
    fore=union([fore,rect(-28,-361.9,-17.71,-332.05)])
    paved(fore);reserve(fore)
    m.surface(stair_sector(-2.,flight.END, -flight.HALF-.045,flight.HALF+.17),
              .149,'plaza','cbc6bd')
    headhouse(m,outline,roof+.54,CREAM)
    return roof+.54

def west(m,g):
    register(g)
    # The north gallery turns IN at the corner pier. Its drip edge never
    # runs in front of the upper café. The roof is continuous over both.
    shell=union([g,rect(-972.98,-394.01,-936.08,-384.12)])
    core=shell-rect(-976.,-402.,-934.,-389.65)
    cafe=rect(-941.56,-394.90,-935.956,-388.77)
    second=union([shell,cafe,rect(-974.36,-394.46,-941.56,-389.62)])
    upper=union([second,rect(-974.36,-396.12,-941.56,-391.33)])
    # Inner courts must remain open through all occupied levels.
    for hole in g.interiors:
        upper=upper-Polygon(hole)
    roof=union([dil(second,1.16),rect(-975.,-396.685,-934.61,-388.03)])
    m.prism(upper,WEST_FLOOR-.411,.411,'e7e2d5','d3cfc3',bottom=True)
    m.prism(roof,10.55,.526,'eeeadd','cecbc3',bottom=True)
    def omit(a,b):
        return (max(a[1],b[1])<-389.55 and min(a[0],b[0])>-976.) or (
          abs(a[0]+936.08)<.04 and abs(b[0]+936.08)<.04 and min(a[1],b[1])<-389.5)
    # Only walls behind the returns continue vertically. Do not carry a
    # repeated band across the shop or insert columns through the steps.
    for a,b,d,n in edges(core):
        if omit(a,b):continue
        for bottom,top in [(.11,WEST_FLOOR-.411),(WEST_FLOOR,10.55)]:
            m.wall(a,b,bottom,top-bottom,'dfded3','glazing' if d>4 else 'clad',d/14.,.5)
        if d>4.:
            for t in seq(0,1,max(1,round(d/6.4)))[:-1]:
                x,y=at(a,b,t)
                if y> -389.61:m.pole(x,y,.11,.178,10.44,CREAM,16)
    # East cheek and west closure below the upper floor.
    m.wall((-936.08,-390.17),(-936.08,-389.6),1.228,3.628,CREAM)
    m.wall((-974.36,-389.65),(-974.36,-394.46),.139,4.729,CREAM)
    m.wall((-936.06,-389.667),(-974.35,-389.667),.164,4.69,'adaba1','clad',8,1)
    m.box(-941.601,-391.976,1.21,.153,5.862,3.631,'c7c0b3')
    # The stair and the shop extend past the CAD main wall. Support both
    # parts of the nearly 10 m high eave with one round corner pier.
    m.column(-935.952,-394.965,1.23,.382,9.335,'stucco',1,36)
    m.pole(-935.952,-394.965,1.225,.402,.135,'bdb5a8',36)
    for x in [-972.66,-965.51,-958.36,-951.21,-944.06]:
        m.box(x,-394.27,1.23,.448,.527,3.615,'e6e2d6')
    # Above the return, the shopfront and the recessed canteen meet at
    # right angles. The dark coffee fascia sits *in* the glass grid.
    drawn_glass(m,[(-941.56,-394.90),(-935.956,-394.90)],5.87,10.55)
    drawn_glass(m,[(-935.956,-394.90),(-935.956,-389.65)],5.87,10.55)
    for a,b in [((-941.56,-394.90),(-935.956,-394.90)),((-935.956,-394.90),(-935.956,-389.65))]:
        m.beam(a,b,4.805,.165,1.076,'f3f1ec')
    drawn_glass(m,[(-974.36,-394.46),(-941.56,-394.46)],5.253,10.55)
    drawn_glass(m,[(-941.56,-394.46),(-941.56,-394.90)],5.253,10.55)
    m.wall((-974.36,-394.46),(-974.36,-388.9),5.247,5.319,'d3d1c8')
    m.box(-938.811,-394.982,9.449,5.239,.139,.751,'172134')
    guard(m,[(-974.36,-394.45),(-974.36,-396.056),(-941.62,-396.056),(-941.62,-394.923)],WEST_FLOOR)
    guard(m,[(-974.96,-396.618),(-934.676,-396.618),(-934.676,-388.07)],11.073,'536b70')
    for a,b,d,n in edges(roof):
        if d>4. and min(a[1],b[1])>-388.04:rail(m,a,b,11.074,.986,'586e70')
    headhouse(m,dil(g,-2.45),11.076,CREAM)
    return 11.076
