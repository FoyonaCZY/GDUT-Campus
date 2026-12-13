"""The four west teaching blocks are rows of classrooms, not filled outlines.

The south elevation, west oblique pass and six-building identification shot
agree on two long wings per block. Narrow bridges join the ends and divide
some gardens. No enclosed classroom can be generated on the shared axis.
"""
from architecture import *
from entrances import teaching_steps,way_marker,slim_stair
from innovation_court import balustrade,deck

FLOOR=4.21
ROOF=FLOOR*4
SOUTH=((11.81,31.23),(-34.79,-15.37))
NORTH=((-84.30,-64.89),(-130.42,-111.49))
BAYS={3:(234.79,350.04,SOUTH),4:(234.79,350.04,NORTH),
      5:(130.42,203.72,SOUTH),6:(130.42,203.72,NORTH)}
TRIM='94a275'
GREEN='538374'
CREAM='dfd9c4'
LIGHT='e6dec8'
DEEP='496960'

def slab(m,g,z,upper=False):
    m.prism(g,z-.424,.424,'b6b093' if upper else TRIM,False,bottom=True)
    m.poly(g,z,'c8bcae' if upper else 'b9b9a8','roof' if upper else 'stone',6.69)
    if upper:
        m.prism(frame(g,.152),z,.294,'b6ad96','e1dbc6')

def gallery(m,a,b,z,c):
    """Painted fascia, dark lower drip and four visible rows of tubular rail."""
    d=math.dist(a,b)
    v=perp(a,b)
    m.beam(a,b,z-.446,.168,.474,c)
    m.beam(offset(a,v,.094),offset(b,v,.094),z-.431,.072,.075,tint(c,.674))
    if d>2.5:
        for i,h in enumerate((.28,.53,.797,1.073)):
            m.beam(a,b,z+h,.065,.069 if i==3 else .056,DEEP)
        for t in seq(0,1,round(d/2.89)):
            m.box(*at(a,b,t),z,.066,.066,1.119,DEEP)

def elevation(m,idx,row,x,y,X,Y):
    # Inset window bands, deeply shaded circulation galleries, pale vertical piers.
    g=rect(x,y,X,Y)
    register(g)
    paved(dil(g,1.74))
    # The inner gallery is continuous. Keep its circulation width clear
    # between the teaching end walls, the fusion centre and the coffee kiosk.
    edge_e=idx in (3,4) and x<239.
    edge_w=idx in (5,6) and X>199.
    inner=rect(x+(4.572 if edge_e else .92),y+2.36,
               X-(5.832 if edge_w and idx==6 and not row else 4.223 if edge_w else .92),Y-2.36)
    x0,a,x1,b=inner.bounds
    for j in range(4):
        z=j*FLOOR
        skin=inner
        if j==0:
            if idx==6 and row==0:skin=inner-rect(150.,-86.,180.02,-60.)
            if idx==5 and row==1:skin=inner-rect(163.62,-37.,172.76,-14.)
            if idx in (3,4):
                skin=inner-rect(277.41,y-.1,284.74,Y+.1)-rect(320.,y-.1,327.9,Y+.1)
        for p,q,d,v in edges(skin):
            if abs(v[1])>.73:
                u=max(.12,d/14.2)
                m.wall(p,q,z+.029,FLOOR-.03,'e5e3d9','office',u,1)
                for dh in (.78,3.63):
                    m.beam(offset(p,v,.153),offset(q,v,.153),z+dh,.36,.133,'b4b49c')
                for t in seq(0,1,round(d/7.11)):
                    m.box(*offset(at(p,q,t),v,.105),z,.172,.24,4.19,'dad5c6')
            else:
                m.wall(p,q,z,FLOOR,'dfd4b7','clad',d/5.4,1)
                for t in (.177,.499,.812):
                    center=offset(at(p,q,t),v,.032)
                    m.box(*center,z+1.62,.082,1.224,1.16,'384648')
                    m.box(*center,z+1.58,.228,1.426,.096,'afa890')
        if j>0:
            xA=x+4.07 if edge_e and j==1 else x
            xB=X-4.04 if edge_w and j==1 else X
            for edge in (rect(xA,y,xB,a+.044),rect(xA,b-.044,xB,Y)):
                slab(m,edge,z)
            for u in (xA+.445,xB-.445):m.box(u,(a+b)/2,z-.425,.96,b-a,.435,'a9af89','e0d5bd')
            for p,q,d,v in edges(g):
                # Leave gaps at gallery landings so the bridges are usable.
                if abs(v[1])<.5:
                    if j==1 and ((edge_e and p[0]<x+.05) or (edge_w and p[0]>X-.05)):continue
                    gallery(m,p,q,z,GREEN if idx in (3,5) else TRIM)
                    continue
                joints=[133.18,201.78,236.78,280.86,324.31,336.1]
                ends=[(u-1.49,u+1.49)for u in joints]
                if j==1:
                    if edge_e:ends.append((x-.1,x+4.12))
                    if edge_w:ends.append((X-4.12,X+.1))
                ends.extend((u+4.41,u+5.86)for u in (138.57,197.37,241.22,286.18,330.79))
                open_spans=LineString([p,q])-union([rect(u,y-1.,v,Y+1.)for u,v in ends])
                for line in getattr(open_spans,'geoms',[open_spans]):
                    if line.length>.34:gallery(m,line.coords[0],line.coords[-1],z,GREEN if idx in (3,5) else TRIM)
    roof=dil(g,.432)
    slab(m,roof,ROOF,True)
    for u in seq(x+.493,X-.493,round((X-x)/7.96)):
        if idx in (5,6) and abs(u-168.21)<1.57:continue
        for y0 in (y+.327,Y-.327):
            m.box(u,y0,.072,.497,.528,ROOF-.439,CREAM)
            m.box(u,y0,.166,.536,.566,.226,'ada894')
        for j in range(1,5):
            if j==1 and ((edge_e and u<x+4.17) or (edge_w and u>X-4.17)):continue
            m.box(u,(y+Y)*.5,j*FLOOR-.682,.407,Y-y,.274,'d1cdb6')
        m.box(u,(y+Y)*.5,ROOF+.014,.098,Y-y,.025,'878275')
    for sy in (y+1.068,(y+Y)/2,Y-1.068):
        m.box((x+X)/2,sy,ROOF+.011,X-x,.082,.024,'91897c')
    for sy in (y+1.56,Y-1.56):
        for u in seq(x+.714,X-.714,max(3,round((X-x)/19.4))):
            m.pole(u,sy,.11,.085,ROOF-.56,'909385',7)
    # The west gables have dark, small square openings within a cream wall.
    if idx in (5,6):
        for j in range(4):
            z=j*FLOOR
            m.wall((x-.213,Y-1.39),(x-.213,y+1.39),z,FLOOR,'e5dbbd','clad',3,1)
            for sy in seq(y+3.05,Y-3.05,3):
                m.box(x-.264,sy,z+1.61,.117,1.153,1.17,'333e3f')
                m.box(x-.333,sy,z+1.593,.203,1.31,.089,'c5b8a2')
                m.box(x-.326,sy,z+1.62,.043,.042,1.12,'616c6b')
        for sy in (y+.96,Y-.96):m.box(x-.05,sy,.15,.649,.614,ROOF-.24,'d2cebb')

def passage(m,x,y,Y,width=3.81,levels=(1,2,3,4)):
    # No glass, sealed prism or room wall may be added across a garden.
    g=rect(x-width*.5,y,x+width*.5,Y)
    reserve(g.buffer(.12))
    if 199.<x<239.:levels=tuple(level for level in levels if level!=1)
    for j in levels:
        z=j*FLOOR
        slab(m,g,z,j==4)
        if j<4:
            for dx in (-1,1):
                u=x+dx*(width*.5-.039)
                gallery(m,(u,y),(u,Y),z,TRIM)
    for sign1 in (-1,1):
        u=x+sign1*(width*.5-.383)
        for v in seq(y+.25,Y-.25,3):
            m.box(u,v,.107,.468,.502,max(levels)*FLOOR-.52,CREAM)
        for j in levels:m.box(u,(y+Y)*.5,j*FLOOR-.677,.346,Y-y,.304,'d5cdb7')

def roof_stair(m,x,y,w,d,number=None):
    # The stair roof is black waterproofing between short overhanging eaves.
    z=ROOF+1.71
    base=rect(x-w*.5,y-d*.5,x+w*.5,y+d*.5)
    m.prism(base,z-.378,.434,'a7a16b','4c524d',bottom=True)
    m.prism(frame(base,.189),z+.051,.162,'999782','c5c0a7')
    for i in (-1,1):
        for j in (-1,1):
            pier=x+i*(w/2-.371)
            if 235.1<pier<238.6 and -130.<y<31.:pier=235.112
            m.box(pier,y+j*(d/2-.385),.12,.566,.551,z-.474,CREAM)
    if number:
        m.box(x,y+d*.5,15.702,w,.099,1.387,'6f845f')
        sign(m,'wing'+str(number),'教 '+str(number),x,y+d*.5+.069,15.763,3.33,1.246,(-1,0),'f6d763')

def flight(m,x,y,facing,number=None):
    """A narrow switchback outside the band of classrooms."""
    sy=y+facing*2.392
    for j in range(4):
        z=FLOOR*j if j else .158
        t=FLOOR*(j+1)
        u=(z+t)*.5
        for flip in (-1,1):
            a=x-flip*4.22;b=x+flip*4.22
            v=sy+flip*1.064*facing
            h,H=(z,u) if flip<0 else (u,t)
            # Treads and a deep sloping parapet as seen in the courtyard.
            n=14
            for i in range(n):
                f=(i+.5)/n
                m.box(a+(b-a)*f,v,h+(H-h)*(i+1)/n-.19,abs(a-b)/n+.008,1.938,.19,'c8c5ad')
            for s in (-1,1):
                edge=v+s*.978
                m.face([(a,edge,h-.359),(b,edge,H-.359),(b,edge,H+.035),(a,edge,h+.035)],TRIM,'fabric')
                for dh in (.484,.782,1.08):m.rod((a,edge,h+dh),(b,edge,H+dh),.034,DEEP,5)
                for f in seq(0,1,4):
                    m.box(a+(b-a)*f,edge,h+(H-h)*f,.055,.058,1.093,DEEP)
            m.face([(a,v-.967,h-.356),(a,v+.967,h-.356),(b,v+.967,H-.356),(b,v-.967,H-.356)],'bdb893','fabric')
        for sx,z0 in [(x-5.11,u),(x+5.11,t)]:
            m.box(sx,sy,z0-.39,1.94,4.401,.394,TRIM,'c7c2ac')
            balustrade(m,(sx-.96,sy+2.18*facing),(sx+.96,sy+2.18*facing),z0)
    roof_stair(m,x,sy,12.543,4.863,number)
    reserve(rect(x-6.38,sy-2.68,x+6.38,sy+2.68))


def courtyard(m,x,X,y,Y,palms=False):
    # Continuous, open planted courts with a through-path. The links cast real shade.
    outer=rect(x+.26,y+.09,X-.26,Y-.09)
    reserve(outer)
    paved(outer)
    m.surface(outer,.163,'walk','dfd9ca')
    garden=dil(outer,-3.25)
    cx,cy=(x+X)/2,(y+Y)/2
    paths=rect(x,cy-1.105,X,cy+1.105)|rect(cx-1.483,y,cx+1.483,Y)
    m.surface(paths&outer,.171,'walk','fcf0d9')
    if palms and abs(cx-219.3)<.1 and -99.<cy< -97.:
        from frontage import prepare
        from garden_details import palm_court
        prepare()
        palm_court(m,x,X,y,Y)
        return
    for plot in parts(garden-paths.buffer(.068)):
        if plot.area<4.:continue
        m.prism(frame(plot,.172),.165,.162,'aba389','d5d5c9')
        m.surface(dil(plot,-.162),.191,'lawn','9bdf9d')
        a,b,c,d=plot.bounds
        n=max(1,round((c-a)/6.9))
        for k in range(n):
            sx=a+(k+.5)*(c-a)/n
            tree(sx,(b+d)*.5,'palm' if palms else 'broad',.864 if palms else .717+.065*cos(sx),.21)
        if c-a>5.:
            for q in (.175,.396,.714):hedge(a+q*(c-a),d-.62,.427,.21)
            m.box((a+c)/2,d+.32,.16,2.86,.462,.39,'b8ab91','d5c9b1')

def room_pair(sc,idx):
    x,X,rows=BAYS[idx]
    west=idx in (5,6)
    north=idx in (4,6)
    y=rows[1][0];Y=rows[0][1];low=rows[1][1];high=rows[0][0]
    name='教学'+'〇一二三四五六'[idx]+'号楼'
    m=Mesh('02 教学楼',name,cad=51 if north else 48,floors=4)
    for j,(a,b) in enumerate(rows):
        start=240.41 if idx==3 and j==0 else x
        end=198.09 if idx==5 and j==0 else X
        elevation(m,idx,j,start,a,end,b)
    if west:
        # The outer end of the west walk is a framed return with pocket windows.
        passage(m,133.18,low-.18,high+.18,5.53)
        passage(m,201.78,low-.18,high+.18,3.91)
        courtyard(m,136.,199.73,low,high)
        if idx==5:
            teaching_steps(m,128.87,-5.81,4)
            m.box(128.92,-5.81,16.83,4.21,12.82,.467,TRIM)
            for u in (126.97,130.86):
                for v in (-11.71,.3):m.box(u,v,.153,.273,.284,16.72,CREAM)
            # North stair head, open terrace and small roof service frame.
            m.box(134.01,-15.31,17.132,6.35,9.29,1.716,'d2d6ce','7e8786')
            for u in (131.23,134.54,136.66):
                for v in (-17.78,-12.61):
                    m.pole(u,v,18.78,.051,2.733,'b3b8b9',6)
            for v in [-17.53,-14.45,-11.16]:
                m.box(134.04,v,18.83,.38,.61,1.72,'e3e2dc')
            flight(m,138.57,Y,1,5)
        else:
            reserve(rect(125.,-177.,137.,-103.))
            reserve(rect(127.,-177.,157.,-165.))
            paved(rect(126.42,-177.5,158.3,-161.3))
            paved(rect(111.9,-148.35,204.,-129.3))
            paved(rect(108.,-138.,132.,-57.))
            flight(m,138.57,Y,1,6)
            flight(m,193.64,Y,1)
        flight(m,193.64,low,1)
        flight(m,138.57,high,-1)
    else:
        # Two distinct courtyards, separated only by a narrow open gallery.
        for u,w in [(236.784,3.985),(280.86,3.9),(324.31,3.52),(336.1,3.75)]:
            passage(m,u,low-.18,high+.18,w)
        for a,b in [(239.07,278.99),(283.14,322.64)]:courtyard(m,a,b,low,high)
        if idx==4:flight(m,245.7,Y,1,4)
        if idx==3:
            sign(m,'j3corner','教 3',238.06,37.557,15.723,3.47,1.009,(-1,0),'f6d570')
        for u in (286.18,330.79):flight(m,u,Y,1)
        flight(m,245.76,low,1)
        flight(m,330.64,high,-1)
        # The narrow side gallery is open to the elevated shared teaching platform.
        for v in [low,high]:column_grid(m,(336.69,v),(348.36,v),2,.14,ROOF-.56,.265,CREAM)
        m.prism(rect(336.19,low,338.64,high),ROOF-.532,.544,TRIM,'b8b3a5',bottom=True)
    if idx!=6:
        for u in ([197.6] if west else [241.3,286.4,330.7]):
            roof_stair(m,u,y+2.26,10.644,4.39)
    marker={3:(345.8,40.,1),4:(346.8,-51.1,1),5:(123.15,31.6,-1),6:(123.15,-72.5,-1)}
    way_marker(m,idx,*marker[idx])
    sc.finish(m)
    sc.poi(name,(x+X)/2,(y+Y)/2,7.36,round((X-x)*1.12+48),-.52,.48,'教学区',
           '教'+str(idx)+' 教'+'〇一二三四五六'[idx])

def axis_links(m):
    reserve(rect(200.,-137.1,238.8,-53.89))
    paved(rect(203.8,-129.1,234.71,-52.19))
    # Narrow decks carry circulation across the void. Leave the two ends
    # and all sides of each connection open, on every level.
    for center in (-120.4,-76.79):
        for level in (2,3,4):
            z=FLOOR*level
            if level==4 and center<-110.:
                outer=rect(203.73,center-9.89,234.78,center+8.99)
                slots=union([rect(u,center-8.47,u+6.97,center+7.48) for u in (204.76,215.61,226.71)])
                slab(m,outer-slots,z,True)
            else:
                a,b=center-3.259,center+3.259
                slab(m,rect(203.73,a,234.78,b),z,level==4)
                if level<4:
                    for yy in (a,b):gallery(m,(203.76,yy),(234.71,yy),z,TRIM)
        for xx in (204.09,211.57,226.68,234.46):
            for yy in (center-2.971,center+2.971):
                m.box(xx,yy,.111,.521,.567,16.35,CREAM)
            m.box(xx,center,16.15,.489,7.39,.348,'c4c4ad')
    # The central lawn belongs to the upper walk in teaching_route.
    # Thin portals to the north stair cores. The tree court beneath remains open.
    for x in (201.88,237.03):
        g=rect(x-2.21,-135.48,x+2.21,-130.43)
        for level in (2,3,4):
            z=level*FLOOR
            slab(m,g,z,level==4)
            if level!=2:balustrade(m,(x-2.21,-135.5),(x+2.21,-135.5),z)
        for sx in (x-2.,x+2.):m.box(sx,-135.06,.134,.436,.452,16.36,CREAM)
        span=rect(x-2.201,-170.54,x+2.201,-135.37)
        deck(m,span,8.42,TRIM)
        for sx in (x-2.079,x+2.079):
            balustrade(m,(sx,-170.56),(sx,-135.4),8.42)
            for v in (-135.64,-140.21,-162.83,-169.68):m.box(sx,v,.09,.432,.417,7.82,'d7d4c4')
        reserve(span)
    # The northern landing and return flight cannot be measured from the drone.
    land=rect(199.61,-174.26,245.51,-170.49)
    slab(m,land,8.42)
    balustrade(m,(199.61,-174.24),(245.36,-174.24),8.42)
    for p,q in [(204.15,234.77),(239.29,244.93)]:balustrade(m,(p,-170.46),(q,-170.46),8.42)
    for u in [200.14,211.32,224.51,238.91]:m.box(u,-173.64,.106,.503,.502,7.99,'d9d2bf')
    slim_stair(m,(176.03,-172.21),(199.64,-172.21),3.52,.152,8.42,'cabfa5',DEEP)
    paved(rect(171.8,-174.65,204.3,-169.35));reserve(land)

def create(sc):
    for idx in (3,4,5,6):room_pair(sc,idx)
    m=Mesh('02 教学楼','教学三至六号楼 · 露天庭院与楼间连廊')
    axis_links(m)
    for u in (201.98,236.69,280.82,324.31):
        passage(m,u,-65.01,-34.61,3.922,(1,2,4))
    for i,(a,b) in enumerate([(239.,278.72),(282.86,322.55)]):
        courtyard(m,a,b,-63.82,-35.79,True)
    sc.finish(m)
    sc.poi('教六天桥',131.5,-154.4,8.51,48.,.38,.37,'教学区','教六 天桥 广工通道南口')
    sc.poi('中轴白棚',219.25,-23.61,4.3,75,.012,.669,'教学区','教三四 教五六 工大创谷 连廊 白色拱棚')
    sc.poi('教学楼中央庭院',219.26,-95.9,5.11,64.,.51,.75,'教学区','教四教六 棕榈庭院 连廊')
    sc.landmarks[-1]['arrival']=[219.25,-88.11,3.32,0.,7.4]


def map_shapes():
    """Keep both floor plans consistent with the 3D breakup of the wings."""
    groups=[]
    for _,(x,X,rows) in BAYS.items():
        for a,b in rows:groups.append(rect(x,a,X,b))
    links=[rect(u-1.92,-130.3,u+1.92,31.18)for u in [133.16,201.78,236.784,280.86,324.31,336.1]]
    links.extend(rect(203.71,y-3.32,234.8,y+3.32)for y in [-120.4,-76.79,25.22])
    links.extend(rect(u-2.16,-172.5,u+2.16,-130.34)for u in (201.88,237.03,131.64))
    links.extend(rect(u-2.24,-54.3,u+2.24,12.44)for u in (214.297,224.21))
    return groups,links
