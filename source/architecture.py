"""Shared architectural detail, academic buildings and the two residential areas."""
from layout import *
from textures import signtext
import random,math
from details import articulate
ivory='e4ddce';white='f4f1e9';steel='89999a';dark='43515a';slate='859295';glass='536a75'
def rail(m,a,b,z,h=1.05,c='a7b1af',detail=False):
    d=math.dist(a,b)
    if d<.25:return
    m.wall(a,b,z,h,c,'balcony',max(1,round(d/5.5)),1)
    if detail:
        m.beam(a,b,z+h-.045,.07,.08,c)
        for t in seq(0,1,max(1,round(d/2.6))):
            x,y=at(a,b,t)
            m.box(x,y,z,.07,.07,h,c)
def stairs(m,start,end,width,z0,z1,rails=2,col='c2c2bc',n=None):
    """Rise from start to end. The ends are horizontal centrelines."""
    length=math.dist(start,end)
    n=n or max(1,round((z1-z0)/.16))
    angle=atan2(end[1]-start[1],end[0]-start[0])
    normal=perp(start,end)
    for j in range(n):
        x,y=at(start,end,(j+.5)/n)
        top=z0+(z1-z0)*(j+1)/n
        m.box(x,y,z0-.1,length/n+.003,width,top-z0+.1,tint(col,.72),roof=col,angle=angle)
        a=offset(at(start,end,j/n),normal,-width/2); b=offset(at(start,end,j/n),normal,width/2)
        aa=offset(at(start,end,(j+1)/n),normal,-width/2);bb=offset(at(start,end,(j+1)/n),normal,width/2)
        m.surface(Polygon([a,b,bb,aa]),top+.009,'plaza')
        m.beam(a,b,top+.008,.046,.006,'acaa9a')
    for i in range(rails):
        u=width*(-.5+i/max(1,rails-1)) if rails>1 else 0
        a=offset(start,normal,u);b=offset(end,normal,u)
        for t in seq(0,1,max(1,round(length/2.15))):
            x,y=at(a,b,t)
            m.pole(x,y,z0+(z1-z0)*t-.06,.055,1.12,'ced3d2')
        for h in [.48,.78,1.05]:
            m.rod((*a,z0+h),(*b,z1+h),.05,'d7dcda',6)
    reserve(Polygon([offset(p,normal,r*width/2) for p,r in [(start,-1),(start,1),(end,1),(end,-1)]]))
def sign(m,key,txt,x,y,z,w,h,direction=(1,0),col='ffe5a2',bg=None,kai=False,vertical=False):
    tex=signtext(key,txt,vertical,kai,'white',bg)
    m.wall(offset((x,y),direction,-w/2),offset((x,y),direction,w/2),z,h,col,tex,-1,1,1,0)
def column_grid(m,a,b,count,z,h,r,c=ivory,roundcol=True):
    for t in seq(0,1,count):
        x,y=at(a,b,t)
        if roundcol and h>9 and r>.41:m.column(x,y,z,r,h,'stucco',1,14)
        elif roundcol:m.pole(x,y,z,r,h,c,10)
        else:m.box(x,y,z,2*r,2*r,h,c)
def edge_columns(m,shell,z,h,stride,r,c,roundcol=False,omit=None):
    seen=set()
    for a,b,d,n in edges(shell):
        if d<3:continue
        for t in seq(0,1,max(1,round(d/stride))):
            x,y=at(a,b,t)
            tag=(round(x),round(y))
            if tag in seen:continue
            if omit is not None and omit.covers(Point(x,y)):continue
            seen.add(tag)
            if roundcol:m.pole(x,y,z,r,h,c,10)
            else:m.box(x,y,z,2*r,2*r,h,c)
def walkway(m,g,height=5.1,cover=False,omit=None):
    g=clean(g)
    if g.is_empty:return
    m.prism(g,height-.67,.67,'c1bfb4','d7d6ce',bottom=True)
    edge_columns(m,dil(g,-.75),0,height-.6,11,.44,ivory,True,omit)
    for a,b,d,n in edges(g):
        if d>5:
            rail(m,a,b,height)
            # A continuous edge beam, dark drip and separate coping course.
            # The underside stays above the clear height of the street.
            if d>8. and height>4.86:
                m.beam(offset(a,n,-.273),offset(b,n,-.273),height-.814,.394,.193,'b2af9e')
                m.beam(offset(a,n,.021),offset(b,n,.021),height-.647,.041,.056,'928e81')
                m.beam(offset(a,n,-.063),offset(b,n,-.063),height-.071,.174,.092,'dedac9')
                if d>12.:
                    for t in seq(.025,.975,max(1,round(d/7.865))):
                        x,y=at(a,b,t)
                        m.box(x,y,height-.612,.033,.036,.517,'a3a297')
    if cover:
        edge_columns(m,dil(g,-.55),height,4.4,10,.2,'9a9f9d')
        m.prism(g,height+4.4,.28,'c8d1cb','e7ebe6',bottom=True)
    reserve(g)
def headhouse(m,g,h,tone,dom=False):
    for p in parts(g):
        if p.area<255:continue
        x,y,X,Y=p.bounds
        for cx in ([x+10,(x+X)/2,X-10] if X-x>66 else [(x+X)/2]):
            room=rect(cx-4.5,y+2,cx+4.5,min(y+7,Y-1)).intersection(p.buffer(-.55))
            if room.area<16:continue
            m.prism(room,h,2.45,tone,'c8cacc')
            m.prism(dil(room,.4),h+2.45,.29,slate,'f2f1eb')
            if dom:
                for a,b,d,n in edges(room):
                    if d>3:rail(m,a,b,h+2.74,.85)
            else:
                for i in range(3):
                    m.box(cx-2.8+i*2.8,y+4.6,h+2.74,1.8,1.8,.67,'a3aaaa','e0e4e3')
def block(m,g,n,style='office',tone='e4dfd2',trim='d3cbbb',fh=4.15,lift=0,top=True,openfloor=False,record=True):
    """Typical open-gallery facade, pilotis, parapet and inset window walls."""
    g=clean(g.simplify(.32))
    if record:register(g)
    west_three=m.meta.get('cad')==115
    if west_three:from west_stairs import court_side
    dom=style=='dorm';lab=style=='lab';modern=style=='glazing'
    inset=1.37 if dom else (1.95 if lab else (.42 if modern else 1.38))
    inner=clean(dil(g,-inset))
    if inner.is_empty:inner=g
    h=lift+n*fh
    ground_level=openfloor or m.meta.get('shop_front',False)
    bottom=lift+fh if ground_level else lift
    if openfloor or lift>.1:
        from frontage import shop_clearance
        omit=shop_clearance(m.meta.get('cad'))
        if dom and m.layer.startswith('05 '):
            from residence_entry import choose
            u,v,side,d=choose(m.name[:2],int(m.name[2:-1]),g)
            clear=rect(u-d/2-.17,v-1.19,u+d/2+.17,v+4.5) if side[0]>0 else rect(u-d/2-.17,v-4.5,u+d/2+.17,v+1.19)
            omit=clear if omit is None else omit|clear
        edge_columns(m,dil(g,-1.38),0,bottom,7.8,.34 if dom else .46,ivory,not dom,omit)
        # Enclose lift/stair cores while freeing the ground-level galleries.
        corepieces=[]
        for p in parts(g):
            x,y,X,Y=p.bounds
            if X-x<20 or Y-y<10:continue
            for cx in seq(x+10,X-10,max(1,round((X-x)/58))):
                corepieces.append(rect(cx-3.4,y+2,cx+3.4,min(y+13,Y-2)))
        if corepieces:
            cores=union(corepieces).intersection(inner)
            if omit is not None:cores=cores-omit
            m.prism(cores,.02,bottom-.03,tint(tone,.86),'b2b3ad')
            for a,b,d,norm in edges(cores):
                if d>4 and abs(norm[1])>.8:
                    p=offset(at(a,b,.5),norm,.03)
                    m.wall((p[0]-1.4,p[1]),(p[0]+1.4,p[1]),.05,2.9,'bed1d3','glazing',.25,.36) if norm[1]<0 else m.wall((p[0]+1.4,p[1]),(p[0]-1.4,p[1]),.05,2.9,'bed1d3','glazing',.25,.36)
    for a,b,d,norm in edges(inner):
        if west_three and court_side(a,b):
            m.wall(a,b,bottom,h-bottom,'e6e2d8','stucco',d/3.6,(h-bottom)/3.6)
            continue
        if d>4.3 and (abs(norm[1])>.53 or not dom or d>20):
            tex='dorm' if dom else 'glazing' if modern else 'office'
            count=max(1,round(d/(3.85 if dom else 3.55)))
            # Change the room grouping on successive floors, preserving the
            # exact physical bay grid, so the lighting doesn't repeat in columns.
            first=int(ground_level)
            seed=round(abs(a[0]*97+b[1]*53))
            for k in range(n-first):
                shift=((seed+3*k+k//2)%4)*.25
                v=.5 if modern else 1.
                hue=['fffefa','f6f7fc','f1f0e9','f7f6f1'][(seed+k)%4] if modern else tone
                m.wall(a,b,bottom+k*fh,fh,hue,tex,count*.25,v,shift,(k%2)*.5 if modern else 0.)
        else:m.wall(a,b,bottom,h-bottom,tone,'clad',max(1,d/6),n)
    if n>=2:
        articulate(m,g,inner,n,bottom,fh,style,random.Random(int(abs(g.centroid.x)*412)))
    # The same footprint, including every hole, carries the load-bearing
    # plate and its soffit. A balcony must close on the underside even on
    # intermediate storeys viewed from a street, not only at the pilotis.
    from frontage import prepare as prepare_facade
    prepare_facade()
    outer=list(edges(g))
    slab=.32 if dom else .46
    for j in range(int(ground_level),n):
        z=lift+fh*j
        for a,b,d,norm in outer:
            if west_three and court_side(a,b):
                # The open edge at the west end leads to a real half landing.
                # Do not place a cut-out balcony or a beam across its entrance.
                if abs(a[0]+518.12)<.06 and abs(b[0]+518.12)<.06:
                    rail(m,a,b,z+.08,1.05,'607766')
                continue
            if not modern and d>4:
                rail(m,offset(a,norm,-.06),offset(b,norm,-.06),z+.08,1.05,
                     ('527970' if m.name.startswith('东区') else '97a2a1') if dom else '929e9d')
            # A thin mosaic band wraps right into the cornice. Use the
            # actual slab elevation at each end instead of a floating lip.
            depth=slab+.069
            if j and not modern:
                m.wall(a,b,z-slab,depth,tint(trim,1.16),'entry_plaster',d/2.57,depth/2.57,
                       (a[0]+a[1])*.17,1.-depth/2.57)
            else:
                m.wall(a,b,z-slab,depth,trim if j else ivory)
        if z>=slab:
            m.poly(g,z-slab,tint(tone,.867),flip=True)
        if not modern or z>=slab:
            m.poly(g,z+.069,'aea99e')
    if not modern:
        # West 3 has measured piers at the court edge in west_stairs.
        # Repeating the generic inset row would obstruct the galleries.
        court=rect(-566.17,-531.667,-517.5,-524.318) if west_three else None
        edge_columns(m,dil(g,-.45),bottom,h-bottom,7.8 if dom else 8.5,.16 if dom else .23,tone,omit=court)
    for a,b,d,norm in outer:
        m.wall(a,b,h-.42,.81,trim)
        if d>3:rail(m,a,b,h+.35,.68,'a5afad')
    m.poly(g,h+.38,'c3c4bf','roof',9)
    m.poly(g,h-.4,tint(tone,.73),flip=True)
    if top:headhouse(m,g,h+.4,tone,dom)
    return h

def residences(sc):
    # Numbering is from GDUT's 2026 campus guide. Thin inter-block walkways
    # and alternate design overlays are separated from occupied volumes.
    for district,series,ys in [
        ('东区',[73,74,70,77,57,76,75,71,79,72,81,60,59,61],
         [-335,-384,-432,-289,-336,-384,-432,-479,-289,-336,-385,-430,-478,-526]),
        ('西区',[111,112,115,117,108,109,87,85,110,106,103,104,102,100,125,86],
         [-431,-479,-529,-576,-333,-382,-431,-479,-529,-431,-479,-529,-431,-479,-529,-576])]:
        iswest=district=='西区'
        prev=[]
        for idx,(bid,cy) in enumerate(zip(series,ys),1):
            name=f'{district}{idx}栋'
            zone='生活'+district
            m=Mesh('05 '+zone,name,cad=bid,floors=7,zone=zone)
            depth=22.1 if iswest else (22.8 if idx==11 else 19.4)
            p=B[bid].intersection(rect(-1100,cy-depth/2-.4,1100,cy+depth/2+.4))
            if bid==111:p=p.intersection(rect(-575,-450,-480,-410))
            if bid==115:
                from west_stairs import opening
                p=opening(p.intersection(rect(-574,-552,-460,-515)))
            if bid==81:p=p-rect(89,-405,103,-363)
            if bid in (72,79):p=p-rect(89.15,-400,102.75,-270)
            # Keep narrow light wells and leave eastern passage unobstructed.
            p=clean(p)
            tone,trim=[('e7ded1','b2b59c'),('efd2c7','bf9188'),('d4dfe1','8fa8ae')][
                ((0 if idx<=4 else 1 if idx<=9 else 2 if idx<=12 else 1 if idx<=15 else 2)
                if iswest else (1 if idx<=3 else 2 if idx<=8 else 1 if idx<=11 else 0))]
            x,y,X,Y=p.bounds
            if iswest and idx in (1,2,3,4):tone,trim='e3e0d3','b4a88e'
            if bid==112:
                from calibration import west_court
                west_court(m)
            from west_fronts import ENCLOSED,occupied
            enclosed=iswest and idx in ENCLOSED
            if enclosed:m.meta['shop_front']=True
            h=block(m,p,7,'dorm',tone,trim,3.26,openfloor=not enclosed)
            if enclosed:occupied(sc,m,idx,p)
            if bid==115:
                from west_stairs import create
                create(sc)
            # Roof building number and covered vertical cores.
            for sx in (x+7,X-7):
                if not p.intersects(Point(sx,cy)):continue
                for v in (-1,1):
                    m.box(sx,cy+v*3,h+.4,8,.33,2.75,trim)
                for k in range(5):m.box(sx,cy-3+k*1.5,h+3.14,8.7,.58,.24,'acb5b4')
            if iswest and idx<=4:
                for sx in [x+8,X-8]:
                    for dx in [-4,4]:
                        for dy in (-3.1,3.1):m.box(sx+dx,cy+dy,h+3.22,.21,.25,1.18,'afa764')
                    for k in range(4):
                        m.box(sx,cy-3.4+k*2.26,h+4.25,9.05,.31,.29,'beb267')
            sign(m,('w' if iswest else 'e')+str(idx),district[0]+' '+str(idx),x+9,Y+.13,h-2.05,5,2.15,(-1,0),'ffcb61')
            # Ground-floor bicycle racks are added separately in the furnishing pass.
            if bid in (72,79,81):
                bridge=rect(88.8,cy-3.1,103.25,cy+3.1)
                for j in range(1,7):
                    m.prism(bridge,3.26*j-.29,.34,trim,ivory,bottom=True)
                    for yb in [cy-3,cy+3]:rail(m,(89,yb),(103,yb),3.26*j)
                m.poly(bridge,h+.18,trim)
            # Paired slim gallery connections between dormitories.
            for ox,oy,oX,oY in prev:
                if abs(cy-oy)>61 or abs(cy-oy)<30 or min(oX,X)-max(ox,x)<40:continue
                topy=min(cy,oy)+depth/2-.8;btmy=max(cy,oy)-depth/2+.8
                if btmy-topy<5:continue
                for t in [max(x,ox)+2.4,min(X,oX)-2.4]:
                    if 84<t<107 and not iswest:continue
                    if iswest and (idx==7 or (idx==3 and t< -555)):continue
                    p2=rect(t-1.94,topy,t+1.94,btmy)
                    for j in range(1,7):
                        m.prism(p2,j*3.26-.35,.36,'c4bcb2',ivory,bottom=True)
                        for a in (t-1.91,t+1.91):rail(m,(a,topy),(a,btmy),j*3.26)
                    m.prism(p2,h-.25,.28,'babab4','dbd8d0',bottom=True)
                    column_grid(m,(t-1.58,topy+.4),(t-1.58,btmy-.4),3,.05,h-.05,.19,tone,False)
                    column_grid(m,(t+1.58,topy+.4),(t+1.58,btmy-.4),3,.05,h-.05,.19,tone,False)
                    reserve(p2)
            prev.append((x,cy,X,Y))
            sc.poi(name,(x+X)/2,cy,11,143,.26,.41,zone,district[0]+str(idx)+' 宿舍'+(" 西三宿舍 西三栋" if iswest and idx==3 else ""))
            sc.finish(m)
            from residence_entry import residence
            residence(sc,district,idx,p)

def ancillary(sc):
    for name,bid,floors,kind in [
        ('东区教师宿舍1栋',69,9,'dorm'),('东区教师宿舍2栋',67,11,'dorm'),('东区教师宿舍3栋',68,11,'dorm'),
        ('东区教师公寓',13,11,'dorm'),('东区服务中心',56,2,'office'),('校医院',1,3,'office'),
        ('东一食堂',62,2,'glazing'),('东二食堂',18,2,'glazing'),('东二食堂附楼',17,2,'office'),
        ('东区配套用房',66,1,'office'),('西三食堂',84,2,'glazing'),('西四食堂',118,2,'glazing'),
        ('西区教师宿舍',142,8,'dorm'),('博士后公寓A栋',121,11,'dorm'),('博士后公寓B栋',123,11,'dorm'),('博士后公寓C栋',120,11,'dorm'),
        ('高级专家公寓A栋',96,5,'dorm'),('高级专家公寓C栋',98,5,'dorm'),('专家公寓',122,11,'dorm'),
        ('西苑配套用房',93,1,'office'),('西苑服务站',92,1,'office'),('公交首末站',0,1,'office')]:
        g=B[bid]
        x,y,X,Y=g.bounds
        zone='生活西区' if x<-400 else ('生活东区' if y<0 else '教学区')
        if bid==0:zone='校园周边'
        m=Mesh('06 '+zone+'配套',name,cad=bid,floors=floors)
        fh=3.32 if kind=='dorm' else (5.1 if kind=='glazing' else 4.2)
        if bid==56:
            from market_hall import build as market
            market(sc,m,g)
            continue
        if bid==62:
            from entrances import east_one
            h=east_one(m,g)
            sc.finish(m)
            import east_one_wing
            for section in east_one_wing.build(g):sc.finish(section)
            sc.poi(name,185,-525,h*.4,81,-.423,.29,zone,'东一饭堂  东一食堂')
            sc.poi('东一一楼入口',208.48,-513.,3.61,22,-.52,.173,zone,'广工东一(1)楼食堂 东一正门')
            continue
        if bid in (18,118):
            from dining_structure import east,west
            if bid==18:east(m,g)
            else:
                from entrances import west_four
                west(m,g)
                west_four(m)
            paved(dil(g,5))
            sc.finish(m)
            if bid==18:
                sc.poi(name,-35.3,-348.,4.,37.,1.04,.31,zone)
                from east_flight import start
                sc.landmarks[-1]['arrival']=start()
            else:
                sc.poi(name,-943.,-348.,4.,43.,-.35,.27,zone)
                sc.landmarks[-1]['arrival']=[-931.73,-398.011,.858,-117.,18.]
            continue
        if bid==142:
            m.meta['shop_front']=True
            fh=3.638
        h=block(m,g,floors,kind,'e3e1d7' if kind!='glazing' else 'fcf9f2','c2c6be',fh,openfloor=kind=='dorm' and bid!=142)
        if bid==142:
            from west_faculty import staff
            staff(sc,m,g)
        if '食堂' in name and floors>1 and bid!=17:
            # Broad canopies and second-storey terraces
            cap=dil(g,1.4)
            m.prism(cap,h+.55,.57,white,'cfd2cc',bottom=True)
            if bid==84:
                seen=set()
                for a,b,d,v in edges(dil(g,1.01)):
                    for t in seq(0,1,max(1,round(d/9.))):
                        xx,yy=at(a,b,t)
                        if (round(xx),round(yy)) in seen:continue
                        if bid==84 and (xx<-568 or xx> -501.7 or yy<-387.71):continue
                        seen.add((round(xx),round(yy)))
                        m.pole(xx,yy,.05,.38,h+.5,ivory,12)
            else:edge_columns(m,dil(g,1.01),.05,h+.5,9,.38,ivory,True)
            for a,b,d,n in edges(g.simplify(1.2)):
                if d<10:continue
                if bid==84 and n[0]>.53 and a[0]>-504.:continue
                rail(m,offset(a,n,1.24),offset(b,n,1.24),fh+.25)
                m.beam(offset(a,n,.6),offset(b,n,.6),fh-.09,1.72,.25,white)
            if bid==84:
                from entrances import west_three
                west_three(m)
            paved(dil(g,5))
        sc.finish(m)
        if kind=='dorm':
            from residence_entry import apartments
            apartments(sc,name,bid,g)
        if bid==84:sc.poi(name,-536.,-382.,4.6,59.,2.74,.33,zone,"西三饭堂 三饭堂 西三食堂")
        elif bid not in (17,66,92,93):sc.poi(name,(x+X)/2,(y+Y)/2,h*.45,max(95,round(max(X-x,Y-y)*1.44)),2.7,.48,zone)
    # Independent phase model. With the more recent 2026 guide as the reference
    # date these two sites are shown only as optional planning volumes.
    future=Scene()
    for name,bid,floors in [('西区17栋（校图待建）',124,9),('树人科技楼（校图待建）',16,4)]:
        m=Mesh('90 待建参考',name,cad=bid,planning=True)
        block(m,B[bid],floors,'glazing','e2eae6','c5deda',4.0 if bid==16 else 3.26,record=False)
        future.finish(m)
    future.save('model/Planning.glb')
