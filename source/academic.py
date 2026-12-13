"""Campus academic blocks. Plan geometry is split at the real courtyards and bridges."""
from architecture import *
nums='零一二三四五六七八九'
def lattice(m,x,y,X,Y,z,c='c3ccc9',nx=12,ny=4,light=False):
    for a in seq(x,X,nx):
        m.box(a,(y+Y)/2,z,.22 if light else .48,Y-y+.6,.4 if light else .76,c)
    for b in seq(y,Y,ny):
        m.box((x+X)/2,b,z-.22,X-x+.5,.41 if light else .63,.58 if light else .95,c)
def teaching(sc):
    import innovation_court
    import teaching_quads
    for idx,bid,limits,n in [(1,19,(441,-26.05,670,24),5),(2,20,(441,-123,625,-71),5)]:
        name='教学'+nums[idx]+'号楼'
        m=Mesh('02 教学楼',name,cad=bid,floors=n)
        g=clean(B[bid].intersection(rect(*limits)))
        x,y,X,Y=g.bounds
        h=block(m,g,n,'office','ede8d4','a4ad81',4.21,top=False)
        # Open-air attic walkways, projecting cornices and paired roof pergolas.
        roof=clean(dil(g,.61))
        m.prism(roof,h+.4,.36,'a4ae80',False,bottom=True)
        m.poly(roof,h+.76,'bcb5a9','roof')
        from aerial import tower_courts
        tower_courts(m,g,h+.76)
        for px in (x+5,X-6):
            for py in (y+7,Y-9):
                if not g.intersects(Point(px,py)):continue
                m.box(px,py,h+.76,6.1,5.8,2.15,'d1d4bb')
                m.box(px,py,h+2.91,6.45,6.2,.3,'a6ae85','d9dac9')
        for sx in seq(x+4,X-4,round((X-x)/43)):
            # All column feet must land on the roof, including setbacks and
            # slots at the junction between wings 3/5 and 4/6.
            trace=LineString([(sx,y),(sx,min(y+30,Y))]).intersection(roof.buffer(-.29))
            runs=[q for q in getattr(trace,'geoms',[trace]) if q.geom_type=='LineString' and q.length>6]
            if not runs:continue
            front=min(runs,key=lambda p:p.bounds[1])
            low=front.bounds[1]+.38; high=min(low+8.65,front.bounds[3]-.25)
            column_grid(m,(sx,low),(sx,high),1,h+.76,2.7,.24,'bcc39c',False)
            m.box(sx,(low+high)/2,h+3.41,.73,high-low+1.48,.62,'b5bc92')
        for a,b,d,v in edges(g):
            if d>22:
                for j in range(n):
                    m.beam(offset(a,v,.08),offset(b,v,.08),j*4.21+3.49,.56,.23,'aeb68e')
                if abs(v[1])>.95 and b[1]>Y-7:
                    column_grid(m,offset(a,v,.48),offset(b,v,.48),max(1,round(d/8.6)),0,h+1,.28,'c5c9ad',True)
        # Outdoor stairwell at the projecting end.
        sx=X+1.55;sy=(y+Y)*.5
        from entrances import teaching_steps
        teaching_steps(m,sx,sy,n)
        m.box(sx,sy,h,4.1,12,.61,'99a47d')
        sign(m,'j'+str(idx),'教 '+str(idx),sx+2.1,sy,h-2,5,2.5,(0,1),'f8d578')
        from entrances import courtyard,way_marker
        courtyard(m,g,idx)
        marker={1:(672.3,14.2,1),2:(628.2,-82.4,1)}
        way_marker(m,idx,*marker[idx])
        for a,b,d,v in edges(g):
            if d<17. or not (abs(v[1])>.9 or abs(v[0])>.97):continue
            for j in range(1,n):
                m.beam(offset(a,v,.10),offset(b,v,.10),j*4.21-.43,.28,.44,'9baa75')
                for z0 in [.29,.64,1.04]:
                    m.beam(offset(a,v,.013),offset(b,v,.013),j*4.21+z0,.056,.064,'85b9a3')
        paved(g.buffer(3.7))
        sc.finish(m)
        sc.poi(name,(x+X)/2,(y+Y)/2,h*.45,round((X-x)*1.08+42),-.52,.51,'教学区','教'+str(idx)+' 教'+nums[idx])
    teaching_quads.create(sc)
    innovation_court.create(sc)
    import bellflowers
    bellflowers.walk(sc)
    m=Mesh('02 教学楼','教学楼连廊与共享平台',cad='47,49')
    for x in [518.8,579.1]:
        # Two intermediate open bridges between Teaching 1 and 2.
        teaching_quads.passage(m,x,-73.71,-25.977,4.61,(1,3,4))
    for x in (490.47,549.13,600.86):
        for y in (-54.76,-42.5):
            tree(x,y,'broad',.912,.12)
    deck=union([B[47],B[49]]).buffer(0).simplify(.45)
    # the square stays open at grade beneath the deck
    walkway(m,deck,5.25)
    for sx in [370.3,435.1]:
        stairs(m,(sx,103),(sx,84),8.9,.12,5.25)
    stairs(m,(416,146),(442,146),6,.12,5.25)
    for x in [370,435]:
        for yy in (-74,-40):
            m.box(x,yy,5.25,6,8,5.7,ivory)
            m.box(x,yy,10.95,6.7,8.6,.43,'afb79c')
    sc.finish(m)

def faculties(sc):
    for bid,idx,group,n in [(28,1,'工学',7),(31,2,'工学',7),(37,3,'工学',7),(46,4,'工学',7),
                           (32,1,'实验',6),(42,2,'实验',6),(43,3,'实验',7),(44,4,'实验',7),(29,0,'理学',7)]:
        name=group+(nums[idx]+'号'+('馆' if group=='工学' else '楼') if idx else '馆')
        m=Mesh('03 工学与实验楼',name,cad=bid,floors=n)
        g=B[bid]
        link=None
        if bid in [29,32]:
            body=g.intersection(rect(610,408 if bid==29 else 328,774,470))
            link=g-body
            g=body
        x,y,X,Y=g.bounds
        accent=('91aabd' if idx<=2 else 'ce9167') if group=='工学' else ('c77e64' if not idx else 'a3b5a1')
        h=block(m,g,n,'lab','eee6d9','c7c2b4',4.12,top=False,openfloor=True)
        if link is not None:walkway(m,link,5.1)
        # Structural bays on both long sides, including the distinctive end frames.
        for sx in [x+3.4,X-3.4]:
            far=sx-4.4 if sx<x+5 else sx+4.4
            for sy in seq(Y-37,Y-2.6,4):
                m.pole(far,sy,0,.57,h+2.25,'e8e0d4',10)
                m.beam((sx,sy),(far,sy),h+1.84,.62,.55,ivory,1)
            for j in range(1,n):
                z=4.12*j
                m.box(sx,(2*Y-39.6)/2,z-.38,5.45,35.5,.42,'c5bdb1','dad6cf')
                for sy in [Y-34,Y-6.1]:
                    m.box(far,sy,z+.1,.35,5.5,2.96,accent)
        for sy in [Y-40,Y+.6]:
            column_grid(m,(x+2,sy),(X-2,sy),round((X-x)/8.2),0,h+2.3,.34,ivory)
            for cx in seq(x+12,X-12,4):
                m.box(cx,sy,4.14,1.65,.48,h-4,accent)
            for j in range(1,n):
                m.box((x+X)/2,sy,j*4.12-.47,X-x+1.65,.63,.41,'e7e2db')
        # Floating roof grid and weather screens, open above each courtyard.
        shade=clean(dil(g,1.78))
        m.prism(shade,h+1.88,.66,'c9c6bc',False,bottom=True)
        m.poly(shade,h+2.54,'a5a296','roof',8)
        from aerial import grilles
        grilles(m,shade,h+2.54,'lab' if group!='工学' else 'faculty')
        for a,b,d,v in edges(shade):
            if d>5:rail(m,a,b,h+2.55,.82)
        for cx in [x+19,(x+X)/2,X-18]:
            m.box(cx,Y-27,h+2.55,9,6,2.65,accent)
            m.box(cx,Y-27,h+5.2,9.73,6.55,.31,'dbd9d3')
            for j in range(4):
                m.box(cx-4.5+j*3,Y-7.5,h+2.55,1.7,2.05,1.8,'c4cbca','e1e7e6')
                m.rod((cx-4.5+j*3,Y-7.5,h+4),(cx-4.5+j*3,Y-16,h+4),.31,'e3e6df',8)
        if group=='工学':
            sign(m,'g'+str(idx),'工学'+nums[idx]+'号馆',x-1.65,Y-19,h-2.42,13,2.3,(0,-1),'fbd387')
        paved(g.buffer(3))
        sc.poi(name,(x+X)/2,Y-20,h*.52,211,-.78,.45,'科研区',group+str(idx)+' '+group+nums[idx])
        sc.finish(m)
    m=Mesh('03 工学与实验楼','架空连廊与跨院格栅')
    for bid in [24,25,26,27,30,33,35,38,39,40,41,141]:
        walkway(m,B[bid],5.1)
    for x in [440,597,769]:
        for y in [169.6,249.2,328.4,408]:
            if x==769 and y>400:continue
            a,b=(x-9,x+10) if x==440 else (x-8,x+26)
            lattice(m,a,y,b,y+40,30.75,'deded6',6,10,True)
            for u in [a,b]:column_grid(m,(u,y+1),(u,y+39),3,5.1,25.65,.28,'d5d8d4')
    walkway(m,rect(620,127,776,141),5.1)
    for x in (626,693,755,770):walkway(m,rect(x-2,123,x+2,171),5.1)
    stairs(m,(609,470),(609,448),18,.12,5.1,4)
    sc.finish(m)

def technology(sc):
    for bid,name,n in [(15,'立德科技楼A座',6),(36,'立德科技楼B座',6),(34,'结构实验楼',2),
        (50,'创新科技楼A座',8),(50,'创新科技楼B座',8),(10,'求是科技楼A座',8),(9,'求是科技楼B座',11)]:
        m=Mesh('04 科技楼',name,cad=bid,floors=n)
        g=B[bid]
        if bid==50:
            g=sorted(parts(g),key=lambda p:p.centroid.x)[int('A' in name)]
            # A narrow outline beside block B is the raised approach, open below.
            g=g-rect(233.,-178.,244.99,-160.)
        if bid==9:g=union([g,B[6],B[7]])
        if bid in (9,10):
            from calibration import qiushi
            h=qiushi(m,g,bid,n)
            x,y,X,Y=g.bounds
            paved(g.buffer(3.8))
            sc.poi(name,(x+X)/2,(y+Y)/2,h*.48,max(138,round((X-x)*1.45)),2.51,.42,'科研区')
            sc.finish(m)
            continue
        h=block(m,g,n,'glazing' if bid==50 else 'lab','e2e3da','d2d1c7',48/11 if bid==9 else 4.18 if n>2 else 7.6,top=False,openfloor=(bid!=34))
        x,y,X,Y=g.bounds
        if bid==50:
            for a,b,d,v in edges(g.simplify(.9)):
                if d<10:continue
                if v[1]>.88 and d>25.:
                    m.wall(offset(a,v,.298),offset(b,v,.298),.74,h-1.2,'7e8793','glazing',d/15.4,4.09)
                    for j in range(9):m.beam(offset(a,v,.59),offset(b,v,.59),4.177*j-.22,.916,.412,'e0e1de')
                    for t in [0.,.126,.89,1.]:
                        sx,sy=offset(at(a,b,t),v,.61)
                        m.box(sx,sy,.17,.832,.893,h-.21,'e8e8df')
                    m.beam(offset(a,v,.134),offset(b,v,.134),h-.331,1.663,1.454,'f1f2ec')
                    continue
                for t in seq(0,1,max(1,round(d/4.56))):
                    sx,sy=offset(at(a,b,t),v,.2)
                    m.box(sx,sy,4.25,.33,.9,h-4.25,'d7ccbc',angle=atan2(b[1]-a[1],b[0]-a[0]))
            if 'B' in name:
                for k in [3,8]:walkway(m,B[k],5.25,True)
        elif bid==34:
            m.prism(rect(801,132,835,184),h,6.1,'b58164','c3b6a7')
            column_grid(m,(802,131),(832,131),5,0,h+7,.47,ivory)
            m.box(817,158,h+6.95,39,59,.72,'d4c59c','537e93')
            for xx in seq(798.3,835.6,22):m.box(xx,158,h+7.645,.111,58.84,.137,'648b99')
            lattice(m,840,169,876,201,h+2,ivory,6,6)
        else:headhouse(m,g,h+.4,'bdc8cc')
        paved(g.buffer(3.8))
        sc.poi(name,(x+X)/2,(y+Y)/2,h*.48,max(138,round((X-x)*1.45)),2.51,.42,'科研区')
        sc.finish(m)
