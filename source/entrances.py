"""Street level entrances, canopies and stair landings. References 018, 022,
050–052, 079–082. Offsets are estimates based on the corresponding bays."""
from architecture import *
from canopy import sprays,paint as leaf_material

def doorway(m,key,title,origin,tangent,w,z,cream,letter='c4c4b9',n=6):
    """Glazed lobby with a transom, contrasting handles and a flush lintel."""
    leaf_material()
    normal=perp((0.,0.),tangent)
    def p(u,d):return offset(offset(origin,tangent,u),normal,d)
    def line(lo,hi,d,h,thick,high,c):m.beam(p(lo,d),p(hi,d),z+h,thick,high,c)
    half=w*.5
    line(-half-.7,half+.7,0.,0,.37,4.32,cream)
    line(-half,half,.24,.02,.18,3.30,'28424a')
    for i in range(n):
        l=-half+i*w/n;r=l+w/n
        m.wall(p(l,.348),p(r,.348),z+.105,2.5,'9eacb1','glazing',.085,.36,i*.085,0.)
        line(l+.052,r-.052,.35,2.66,.054,.59,'3f575e')
        line(l-.037,l+.037,.374,.01,.084,3.28,'3c4649')
        line(l,r,.379,.99,.018,.082,'a63e36')
        line(l,r,.391,2.59,.068,.071,'687374')
        if i in (n//2-1,n//2):
            u=.113 if i==n//2 else -.113
            m.pole(*p(u,.479),z+.54,.028,1.52,'d8d2b9',8)
            for h in (.72,1.91):
                m.rod((*p(u,.351),z+h),(*p(u,.47),z+h),.021,'c8c2ae')
        if i in (0,n-1):
            c=(l+r)*.5
            line(c-.246,c+.246,.398,1.24,.013,.74,'63abc1')
            for d in range(4):line(c-.188,c+.15,.41,1.49+d*.1,.011,.018,white)
    line(half-.035,half+.035,.374,.01,.084,3.28,'3c4649')
    line(-half-.12,half+.12,.32,3.31,.25,.90,cream)
    sign(m,key,title,*p(0.,.46),z+3.415,min(w*.82,len(title)*.71),.72,tangent,letter)
    line(-half-.8,half+.8,.64,4.25,1.78,.195,'ece7da')
    for s in (-1,1):
        m.pole(*p(s*(half+.65),.94),z,.297,.54,'987352',12,.36)
        sprays(m,(*p(s*(half+.65),.94),z+1.09),(.50,.51,.78),'517440',random.Random(767+s),9)
        m.pole(*p(s*w*.27,.93),z+4.22,.159,.045,'fcf6d7',12)

def slim_stair(m,a,b,width,z0,z1,col='c7c6b8',hand='848987'):
    """Individual visible risers with an inclined soffit, rather than a solid wedge."""
    n=round((z1-z0)/.155);d=math.dist(a,b)
    normal=perp(a,b)
    for i in range(n):
        start=at(a,b,i/n);end=at(a,b,(i+1)/n)
        h=z0+(z1-z0)*(i+1)/n
        m.beam(start,end,h-.237,width,.237,col,.004)
        m.beam(offset(start,normal,-width/2),offset(start,normal,width/2),h-.032,.059,.044,'938c80')
    endpoints=[offset(a,normal,-width/2),offset(b,normal,-width/2),
               offset(b,normal,width/2),offset(a,normal,width/2)]
    for i in range(4):
        p=endpoints[i];q=endpoints[(i+1)%4]
        t=z0 if i in (0,3)else z1
        u=z0 if (i+1)%4 in (0,3)else z1
        m.face([(*q,u-.53),(*p,t-.53),(*p,t-.15),(*q,u-.15)],col)
    m.face([(*endpoints[i],(z0 if i in (0,3)else z1)-.53)for i in range(4)],'b7b5ac')
    for sign1 in (-1,1):
        e=offset(a,normal,sign1*width/2);f=offset(b,normal,sign1*width/2)
        for j in seq(0,1,max(2,round(d/1.82))):
            m.pole(*at(e,f,j),z0+j*(z1-z0)-.03,.043,1.17,hand,6)
        for dh in (.36,.7,.96,1.12):
            m.rod((*e,z0+dh),(*f,z1+dh),.042 if dh>1 else .025,hand)
    reserve(Polygon(endpoints).buffer(.24))

def teaching_steps(m,sx,sy,n):
    for j in range(n-1):
        z=.15+j*4.21
        a,b=sy-4.3,sy+4.3
        for direction in (1,-1):
            x=sx+direction*.877
            start,end=(a,b) if direction==1 else (b,a)
            height=z if direction==1 else z+2.105
            slim_stair(m,(x,start),(x,end),1.59,height,height+2.105,'c0bcab','78a596')
        for yy,h,sgn in [(b,z+2.105,1),(a,z+4.21,-1)]:
            m.box(sx,yy+sgn*.99,h-.33,3.76,2.02,.33,'95a887','cecbb9')
            rail(m,(sx-1.86,yy+sgn*1.97),(sx+1.86,yy+sgn*1.97),h,1.06,'8aa799',True)
    for xx in (sx-1.8,sx+1.8):
        for yy in (sy-6.2,sy+6.2):
            m.box(xx,yy,.075,.28,.31,n*4.21,'e1dece')
    paved(rect(sx-2.1,sy-7,sx+2.1,sy+7))

def east_one(m,g):
    # Clear the corner of the enclosed volume. Its double-height portico is
    # carried by two independent column rows around a translucent roof grid.
    corner=rect(155.18,-536.4,177.3,-516.34)
    core=g-corner
    block(m,core,2,'glazing','f0eee2','e4e0ce',5.1)
    register(corner);reserve(corner.buffer(1.4))
    cream='ece3d0'
    m.prism(dil(g,1.02),10.82,.53,cream,'c4c5be',bottom=True)
    for a,b,d,n in edges(dil(g,1.02).simplify(.45)):
        if d>4.6:rail(m,a,b,11.35,1.14,'6d777a',True)
    for xx in (156.96,166.48,175.70):
        for yy in (-517.84,-526.35,-535.16):
            if xx==166.48 and yy==-526.35:continue
            m.pole(xx,yy,.12,.61,10.82,'e6e0d2',18)
            m.pole(xx,yy,.13,.63,.65,'bcbeb1',18)
            m.pole(xx,yy,10.41,.84,.38,'d3cdbc',12)
    for x in seq(155.7,177.24,9):
        m.box(x,-526.45,10.37,.195,20.4,.43,'c6c1b5')
    for y in seq(-536.2,-516.63,8):
        m.box(166.24,y,10.39,21.63,.146,.418,'c2b8ac')
    for xx in (156.,177.):
        m.box(xx,-526.77,10.43,.86,21.23,.62,cream)
    for yy in (-516.94,-536.):
        m.box(166.37,yy,10.4,21.75,.83,.74,cream)
    porch=union([rect(155,-536.88,178.5,-532.84),rect(173.8,-534.45,178.3,-515.95)])
    m.prism(porch,4.86,.49,cream,'c2c6bd',bottom=True)
    for sx in [161.25,167.95]:
        # The rail terminates at the west edge of the flight, leaving the landing open.
        rail(m,(sx-2.89,-532.77),(min(169.253,sx+2.89),-532.77),5.35,1.15,'6b7374',True)
    rail(m,(173.84,-530.64),(173.84,-516.08),5.35,1.15,'686f70',True)
    slim_stair(m,(171.16,-517.29),(171.16,-532.91),3.7,.15,5.35,'c1bdae','717779')
    doorway(m,'food62','东一食堂',(164.12,-536.21),(-1,0),10.45,.145,'c8bda7','eeeee1')
    m.box(164.12,-535.89,6.76,12.7,.16,1.39,'8e3526')
    sign(m,'eastone2','东一食堂',164.12,-535.76,6.84,6.7,1.24,(-1,0),'f2d092')
    from east_dining import entrance
    entrance(m)
    for a,b,d,n in edges(g.simplify(1.)):
        if d>43 and n[1]>.88:continue
        if d<12 or b[0]<=156 or a[0]<=156:continue
        m.beam(offset(a,n,.43),offset(b,n,.43),4.85,1.29,.54,cream)
        rail(m,offset(a,n,.97),offset(b,n,.97),5.39,1.1,'657273')
        column_grid(m,offset(a,n,.33),offset(b,n,.33),round(d/8.8),.15,10.74,.415,cream)
    for sx in [160.74]:
        m.box(sx,-515.78,.18,7.9,1.73,.64,'bdb7a8','798453')
        for xx in seq(sx-3.4,sx+3.4,7):hedge(xx,-515.8,.85,.79)
    # Parking sign close to the edge of the canopy in 079.
    m.pole(157.22,-512.58,.13,.059,3.15,'788681',9)
    m.box(157.22,-512.58,2.15,.888,.088,1.12,'f2eee4')
    m.box(157.22,-512.52,2.18,.823,.087,1.065,'1c5d9f')
    sign(m,'e1p','P',157.22,-512.452,2.27,.64,.95,(-1,0),'fafbf8')
    paved((g.buffer(5)|rect(154.9,-538,221,-508)))
    return 11.35

def west_three(m):
    tx=-569.58
    # Flat overhanging eaves, inset window ribbons and shade hedges.
    for level,width,reach in ((4.96,.43,1.62),(10.46,.74,3.79)):
        m.box(tx-reach/2,-355.5,level,reach,60.9,width,'dedbd3','c1c1b6')
        rail(m,(tx-reach,-385.8),(tx-reach,-325.2),level+width,1.08,'a4acab',True)
    for y in seq(-384.9,-326.6,7):
        if abs(y+363.52)<4.38:continue
        m.pole(tx-2.79,y,.08,.26,10.47,'d6d4c9')
    for z in (.37,1.31,2.53,3.46,5.73,7.01,8.22,9.44):
        m.box(tx-.054,-355.68,z,.087,59.45,.073,'8c9b9c')
    for sy in seq(-385,-326,32):
        m.box(tx-.113,sy,.13,.156,.102,10.23,'929fa0')
    for y in (-376,-345,-330):
        m.box(tx-4.4,y,.12,1.31,8.94,.2,'aaa890','899563')
        for v in seq(y-4.08,y+4.08,8):hedge(tx-4.36,v,.89,.26)
    doorway(m,'food84','西三食堂',(tx-.24,-363.52),(0,-1),9.34,.147,'7e847c','f0dfbd')
    paved(rect(-576.11,-389.31,-566.45,-300))
    for y in (-375,-347):
        tree(-574.41,y,'broad',.52,.3)

def west_four(m):
    g=rect(-951.34,-342.85,-935.34,-338.92)
    # Photo 082 confirms the wording and the brass handles on the dark doors.
    m.prism(g,4.67,.46,'ede2c9','c3c5b8',bottom=True)
    for x in (-950.4,-947.4,-939.1,-936.2):m.box(x,-340.11,.135,.67,.71,4.6,'ede4cf')
    doorway(m,'food118','廣工西四食堂',(-943.25,-342.11),(-1,0),5.87,.145,'e9dfc6','674f38')
    for x in [-949.67,-936.93]:
        m.box(x,-341.8,.147,2.82,.31,4.21,'618183')
        for z in seq(.38,4.1,6):m.box(x,-341.53,z,2.82,.12,.082,'edece2')
    paved(rect(-953,-345,-934,-329));reserve(rect(-953,-345,-934,-330))



def civil_link(m):
    """Rounded lower court edge and white pipe rails against the water (022–023)."""
    rock='d3cabb';top='d8d8cb'
    gallery=union([rect(305.76,447.65,340.85,489.6),disk(307.,458.92,10.81,13),
                   disk(307.,477.5,10.94,13)])
    # Bring the upper walking surface level with the adjacent platform.
    m.prism(gallery,4.29,.92,rock,top,bottom=True)
    m.surface(gallery,5.218,'plaza','ded8c5')
    for a,b,d,v in edges(gallery):
        if a[0]>311.3:continue
        m.beam(a,b,5.214,.158,.095,'eee9dc')
        for h in (.31,.61,.93,1.13):
            m.beam(a,b,5.22+h,.062,.067,'efeee6',.035)
        if d>.47:m.pole(*a,5.215,.038,1.179,'d2d4c9',6)
    for s in (-1,1):
        for sx in [305.45,309.6]:
            m.pole(sx,468.17+14*s,-2.13,.44,6.49,'bcb7a8',12)
        for k in range(3):
            m.pole(299.33+1.46*k,468.17+s*(7.4+3.08*k),-2.1,.50,6.45,'b3b1a8',12)
    # Timber slats sit under the corridor. Long glass doors are recessed.
    for sy in [456.,465.4,474.8,483.2]:
        for sx in [309.,327.]:
            m.pole(sx,sy,5.2,.35,4.04,'e0ddd0',12)
            m.box(sx,sy,9.04,1.6,1.21,.29,'d8d3c6')
        m.box(318.38,sy,9.11,18.82,.48,.5,'dcd7ca')
    for j in range(30):m.box(308.1+j*.315,468.45,9.32,.155,39.,.17,'906b51')
    m.box(320.,468.4,9.52,26.24,39.37,.6,rock,'dbd9d2')
    for edge in (307.1,333.):
        for j in range(3):m.box(edge,468.37,10.38+.32*j,.072,39.42,.082,'ecece5')
        for sy in seq(449.2,487.5,18):m.pole(edge,sy,10.1,.044,1.05,'dfddd3',6)
    for yy in seq(451,486,17):
        m.box(317.24,yy,5.23,.26,2.04,3.64,'45616b')
        m.box(317.04,yy-1.01,5.2,.121,.12,3.86,'aaaead')
    m.box(316.96,468.52,8.53,.25,36.96,.36,'cdc9c2')
    # A dark edge on each lift of the concrete slab shows its depth.
    for sy in (449.48,487.67):m.box(326.,sy,5.27,31.,.69,3.95,'bdbbb4')

def civil_facade(m,g,bid):
    x,y,X,Y=g.bounds
    if bid==22:
        # Blue building name, positioned on a solid band beside the planted balcony.
        center=(x+X)*.5
        m.box(center,Y+1.82,13.22,12.5,.33,1.34,'e3ddd0')
        sign(m,'administration','行政楼',center,Y+2.025,13.18,5.34,1.61,(-1.,0.),'396585')
        for sx in (289.12,298.44,326.3,335.6):
            m.pole(sx,Y-.75,-1.7,.48,6.1,'c6c2b7')
        m.box(313.,Y+1.79,5.12,63.9,3.17,.39,'c6c1b6','d3d2c7')
        for t in (282.6,291.2,299.7,308.4,317.,325.4,333.8,342.2):
            m.pole(t,Y+2.6,-1.69,.36,6.96,'b9b5a7',10)
    # Service cores and lateral horizontal windows at water level.
    for sy in (y+5.3,Y-6.4):
        m.box(x+4.7,sy,-1.34,2.64,4.5,6.07,'c5c3b7')
        m.box(x+3.18,sy,.84,.57,4.56,.32,'979286')
    # Visible ribs under the upper bridge and shadow detail at slab edges.
    for sx in seq(x+4.52,X-4.3,10):
        m.box(sx,(y+Y)*.5,28.98,.45,Y-y+2.43,.75,'e3e2d8')
    for yy in [y-.86,Y+.86]:
        for k in (27.46,27.86,28.3,28.76):
            m.beam((x-1.13,yy),(X+1.13,yy),k,.12,.085,'b9c2c2')
    for j in range(6):
        for sx in (x+.32,X-.32):
            m.box(sx,(y+Y)/2,4.55*j+4.43,.32,Y-y+.71,.135,'c5bfad')

def courtyard(m,shell,idx):
    """Recessed interior gallery and paired shade trees instead of bare squares."""
    from shapely.geometry import Polygon
    for g in parts(shell):
        for hole in g.interiors:
            p=Polygon(hole)
            if p.area<376:continue
            floor=dil(p,-.17)
            tread=frame(floor,1.79)
            m.surface(tread,.181,'walk','dddace')
            room=dil(floor,-2.1)
            x,y,X,Y=room.bounds
            if min(X-x,Y-y)<6:continue
            if X-x>Y-y:
                mid=(x+X)/2
                cross=rect(mid-1.44,y-2.75,mid+1.44,Y+2.76)
                line=rect(x-2.33,(y+Y)*.5-1.42,X+2.33,(y+Y)*.5+1.42)
            else:
                cross=rect((x+X)/2-1.,y-2.2,(x+X)/2+1.,Y+2.2)
                line=rect(x-2.46,(y+Y)/2-1.07,X+2.46,(y+Y)/2+1.07)
            m.surface((line|cross)&floor,.194,'walk','deceb5')
            for garden in parts(room-(line|cross).buffer(.46)):
                if garden.area<21:continue
                m.prism(frame(garden,.23),.117,.21,'afa89e','d2cec4')
                m.poly(dil(garden,-.20),.189,'95b378','grass')
                pos=garden.representative_point()
                tree(pos.x,pos.y,'flower' if idx in (3,5) else 'broad',.56,.185)
                for a,b,d,n in edges(garden.simplify(.38)):
                    if d<3.32:continue
                    if d>8 and abs(n[1])>.6:
                        for t in (.27,.52,.77):hedge(*offset(at(a,b,t),n,-.69),.62,.21)
                    elif d>4.7:
                        m.beam(offset(at(a,b,.28),n,-.1),offset(at(a,b,.72),n,-.1),.286,.48,.23,'c1bdb1')
            reserve(floor)

def way_marker(m,idx,px,py,normal=-1):
    # Tall dark blue identification plates, with vertical Chinese names (050).
    nums='〇一二三四五六'
    direction=(0,normal)
    col='364853'
    m.box(px,py,.09,.32,1.22,3.82,col)
    m.box(px,py,.1,.36,1.26,.22,'687379')
    m.box(px,py,3.92,.36,1.24,.075,'8c989d')
    sign(m,'teaching_marker'+str(idx),'教学'+nums[idx]+'号楼',px+.174*normal,py,.91,.58,2.73,direction,'ecf0ed',vertical=True)
    m.box(px,py,.535,.341,1.22,.035,'c7d1d4')
    for i in range(4):m.box(px,py-.4+i*.25,.33,.331,.092,.17,'a7b9be')
    reserve(disk(px,py,.95))
