"""Section-driven dining halls. Drawing axes are east, south and up.
The two footprints retain their internal courts. Build the public sides
explicitly so a generic window band cannot close a landing or shop entrance.
"""
from architecture import *
from frontage import Front, EAST, NORTH

FRAME='414d51'
CREAM='e2dcca'
GREEN='375d51'
EAST_FLOOR=5.29
WEST_FLOOR=5.25
CX,CY=-66.775,-349.337
RADIUS=34.70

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

def concrete_flight(m,x,y,width,parts,z0,z1):
    # Each flight is a folded section over a thin sloped waist, not a
    # stack of blocks reaching down to the apron.
    rise=(z1-z0)/sum(n for n,_ in parts)
    z=z0
    for n,length in parts:
        end=x-length;high=z+rise*n
        run=length/max(n,1)
        count=max(n,1)
        for j in range(count):
            a,b=x-j*run,x-(j+1)*run
            low=z+j*rise if n else z
            h=low+rise if n else z
            left,right=y-width/2,y+width/2
            m.face([(a,left,h),(a,right,h),(b,right,h),(b,left,h)],'d5d2c8','plaza',
                   [(0,0),(width/2.4,0),(width/2.4,run/2.4),(0,run/2.4)])
            if n:
                m.wall((a,left),(a,right),low,rise,'a39c90')
                m.beam((a-.039,left),(a-.039,right),h+.001,.028,.003,'6c706c')
            for s in (-1,1):
                v=y+s*width/2
                base=high-.265 if not n else low-.265
                side=[(a,v,h),(b,v,h),(b,v,(h if n else z)-.265),(a,v,base)]
                m.face(side[::s],'c0bbae')
        m.face([(x,y-width/2,z-.265),(end,y-width/2,high-.265),
                (end,y+width/2,high-.265),(x,y+width/2,z-.265)],'b6b3a6')
        # Both parapets are closed and follow the treads and landings.
        for s in (-1,1):
            u=y+s*(width/2-.034);v=u+s*.152
            for yy,direction in [(u,-s),(v,s)]:
                side=[(x,yy,z-.245),(end,yy,high-.245),(end,yy,high+1.015),(x,yy,z+1.015)]
                m.face(side[::direction],'efa314')
            for dz in (-.245,1.015):
                m.face([(x,u,z+dz),(x,v,z+dz),(end,v,high+dz),(end,u,high+dz)][::s if dz>0 else -s],
                       '434444' if dz>0 else 'c4b9a2')
            m.rod((x,(u+v)/2,z+1.039),(end,(u+v)/2,high+1.039),.044,'434446',10)
            if x>-19.16 or end<-30.28:
                xx,level=(x,z) if x>-19.16 else (end,high)
                m.wall((xx,min(u,v)),(xx,max(u,v)),level-.245,1.26,'e9a01b')
        for t in seq(0,1,max(1,round(length/1.3)))[:-1]:
            m.pole(x-length*t,y,z+(high-z)*t,.029,1.03,'747b77',9)
        for dh in (.54,1.013):
            m.rod((x,y,z+dh),(end,y,high+dh),.033,'919b99',10)
        x,z=end,high
    return x

def east(m,g):
    register(g)
    under,roof=EAST_FLOOR-.48,10.64
    outline=east_plan(g,RADIUS-.59)
    upper=east_plan(g,RADIUS+2.01)
    cap=east_plan(g,RADIUS+2.78)
    assert outline.is_valid and upper.is_valid and cap.is_valid
    # The stairwell is a real cut through the overhang. The edge of the
    # landing can be crossed in both directions with no slab lip.
    y=-356.30
    cut=rect(-30.29,y-2.39,-15,y+2.39)
    upper=union([upper,rect(-35.69,y-2.64,-30.29,y+2.64)])-cut
    m.prism(upper,under,.48,CREAM,'d2ccbe',bottom=True)
    # A continuous reveal around the soffit, including the service core.
    band(m,arc_between(-353.714,-334.35,RADIUS+2.014),under+.063,.034,'b7af9b')
    band(m,arc_between(-374.045,-358.901,RADIUS+2.014),under+.063,.034,'b7af9b')
    m.prism(cap,roof,.54,'e5ded0','c1bfba',bottom=True)
    def arc(a,b):
        return min(a[0],b[0])>-43.37 and abs(a[1]-b[1])>.12 and min(a[1],b[1])>=-374.12 and max(a[1],b[1])<=-334.29
    secondary(m,outline,arc,EAST_FLOOR,roof)
    for start,end in [(-374.11,-350.29),(-340.79,-334.3)]:
        drawn_glass(m,arc_between(start,end,RADIUS-.59),.159,under)
    for start,end in [(-374.11,-358.38),(-354.22,-334.30)]:
        drawn_glass(m,arc_between(start,end,RADIUS-.59),EAST_FLOOR,roof,4)
    # Set the upper doors far enough back to leave a usable landing.
    for sy in [-358.38,-354.22]:
        m.beam((-36.36,sy),(circle_at(sy,RADIUS-.59),sy),EAST_FLOOR,.128,roof-EAST_FLOOR,'c6bfaa')
    m.wall((-36.36,-358.38),(-36.36,-354.22),EAST_FLOOR,roof-EAST_FLOOR,'8699a4','glazing',.26,.5)
    for yy in seq(-358.38,-354.22,4):m.pole(-36.31,yy,EAST_FLOOR,.045,roof-EAST_FLOOR,FRAME)
    # Separate the entry reveal from the window returns. Leave the central
    # double doors open, with a floor behind them instead of a painted wall.
    sy=-345.54
    m.prism(rect(-38.42,sy-4.89,-31.22,sy+4.89),.056,.566,'938d81','d2ccc3')
    for s in (-1,1):
        yy=sy+s*4.75
        m.beam((-38.45,yy),(circle_at(yy,RADIUS-.59),yy),.17,.162,under-.17,CREAM)
        m.beam((circle_at(yy,RADIUS-.59),yy),(-31.25,yy),.16,.121,under-.16,'938b7d')
        m.wall((-32.04,sy+min(s*1.63,s*4.75)),(-32.04,sy+max(s*1.63,s*4.75)),.622,2.88,'9caeb2','glazing',.21,.5)
        for delta in [1.63,2.92,4.64]:
            m.box(-32.005,sy+s*delta,.622,.126,.089,2.923,FRAME)
    m.wall((-38.42,sy-4.8),(-38.42,sy+4.8),.622,under-.622,'d5cbbb','clad',3,1)
    m.box(-31.772,sy,3.521,1.136,9.62,under-3.521,'5e4839')
    for i in range(3):
        m.box(-30.27-.38*i,sy,.102,.382,9.58,.208+.156*i,'949284','d1cbbf')
    for start,end in [(-374.11,y-2.58),(y+2.58,-334.30)]:
        guard(m,arc_between(start,end,RADIUS+1.95),EAST_FLOOR)
    guard(m,arc_between(-374.11,-334.3,RADIUS+2.71),roof+.54,'677577')
    for yy in [-358.84,-353.76]:
        x1=circle_at(yy,RADIUS+1.95)
        if x1< -30.29:guard(m,[(x1,yy),(-30.29,yy)],EAST_FLOOR)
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
    end=concrete_flight(m,-19.15,y,4.68,[(11,3.135),(0,1.01),(10,2.85),(0,1.01),(11,3.135)],.156,EAST_FLOOR)
    assert abs(end+30.29)<.0001
    for sy2 in [y-2.035,y+2.035]:
        m.box(-29.324,sy2,.13,.376,.377,4.298,'d1c5b5')
    m.beam((-29.324,y-2.219),(-29.324,y+2.219),4.339,.364,.411,'c8c3b9')
    fore=Polygon([(-45,-384),(-22,-384),(-19.6,-330),(-42,-327),(-54,-344)])
    fore=union([fore,rect(-28,-361.9,-17.71,-332.05)])
    paved(fore);reserve(fore)
    m.surface(rect(-21.4,-359.41,-17.78,-353.21),.156,'plaza','d5cdc0')
    m.surface(rect(-30.86,y-2.3,-19.06,y+2.3),.148,'plaza','cbc6bd')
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
