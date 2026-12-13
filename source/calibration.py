"""Corrections measured in proportion to known building spans in the D: photo set.
Numbers refer to 实景参考/来源与标注.csv. Positions in metres, Z is elevation.
No reference image, remote URL or user path is part of the exported scene.
"""
from architecture import *


def qiushi(m,g,bid,n):
    """041–044. Recessed teaching windows, deep white returns, glass link."""
    register(g)
    x,y,X,Y=g.bounds
    fh=4.18 if bid==10 else 48/11
    h=fh*n
    low=2*fh
    cream='eae8de';blue='405363';sill='323f4d';bronze='d7913d'
    front=rect(x,y,X,Y)
    facade=dil(front,-.65)
    # The south edge is transparent at grade. Leave the end of the undercroft open.
    for sy in (y+1.28,Y-1.28):
        for sx in seq(x+1.6,X-1.6,round((X-x-3)/8.4)):
            m.pole(sx,sy,.04,.43,low-.31,'d7d4c9',12)
    for sy in seq(y+1.5,Y-1.5,3):m.pole(X-1.4,sy,.05,.43,low-.21,'e5e2d7',12)
    core=rect(x+2,y+1.65,X-8,Y-5.1)
    m.prism(core,.035,low-.36,'d6d6ce','aaaea7')
    for a,b,d,v in edges(core):
        if d>15:
            m.wall(offset(a,v,.035),offset(b,v,.035),.18,3.72,'d4e4ef','glazing',d/12,.55)
            m.wall(offset(a,v,.035),offset(b,v,.035),fh+.15,2.8,'b9ced5','glazing',d/12,.42)
    m.prism(dil(core,.8),fh-.45,.62,'eeece3',bottom=True)
    # Full-height returns form a much larger frame than a typical floor edge.
    start=x+8.8
    split=y+11.45
    outside=dil(front,1.08).buffer(-1.32,join_style=2).buffer(1.32,quad_segs=5)
    m.prism(outside,low-.83,.67,cream,'e6a451',bottom=True)
    m.prism(dil(front,.14),low-.17,.32,cream,'d0cfc4',bottom=True)
    for j in range(2,n):
        z=j*fh
        # White box spandrel, dark reveal, continuous window, thin transom.
        panel=1.77 if bid==10 else 1.86
        m.prism(frame(dil(front,-.32),.68),z-.23,panel,cream,'bfc1ba',bottom=True)
        m.prism(frame(dil(front,-.265),.22),z+.55,.035,'babbb5')
        for a,b,d,v in edges(facade):
            m.wall(a,b,z+panel-.26,fh-panel+.12,blue,'glass')
            m.beam(offset(a,v,.034),offset(b,v,.034),z+fh-.87,.093,.066,sill)
            m.beam(offset(a,v,.028),offset(b,v,.028),z+panel-.23,.118,.09,'29363f')
            if v[0]>.5 and j>2:limit=.46
            else:limit=0
            for i,t in enumerate(seq(0,1,max(1,round(d/1.34)))):
                if t<limit:continue
                m.box(*offset(at(a,b,t),v,.057),z+panel-.22,.097,.097,fh-panel,'637075' if i%4 else '9ba4a4')
        # Thin projecting sunscreen frames break up the south elevation.
        for l,r in [(start+1,X-32),(X-31.5,X-9.5)]:
            if r-l<2:continue
            if j==2 and r>X-20:continue
            for z1 in [z+panel-.29,z+fh-.28]:
                m.box((l+r)*.5,Y-.11,z1,r-l,1.08,.105,'87939a')
            for sx in seq(l,r,max(1,round((r-l)/1.18))):
                m.box(sx,Y+.26,z+panel-.22,.09,.34,fh-panel,'77838d')
    m.box(X-.035,(y+split)*.5,low-.74,2.25,split-y+2.1,h-low+2.06,cream)
    m.box(X+.15,split+1.16,low-.22,1.72,.23,h-low+.08,bronze)
    m.box(x+4.4,Y-.02,low-.74,8.8,2.19,h-low+2.04,cream)
    m.box(start+.13,Y+.08,low-.18,.29,2.0,h-low+.1,bronze)
    for j in range(2,n+1):
        m.box(X+1.1,(y+split)*.5,fh*j+.3,.05,split-y+2.05,.029,'c9c9c1')
    m.prism(outside,h-.45,.88,cream,'c7c5bb',bottom=True)
    m.prism(frame(outside,.25),h+.41,1.,'e8e6dc','faf8f0')
    m.prism(frame(outside,.27),h+1.40,.10,'efeee6')
    m.box((X+start)*.5,Y+.12,h-.47,X-start,1.68,.12,'dd9a40')
    m.box(X+.01,(Y+split)*.5,h-.48,1.87,Y-split,.13,'e29f47')
    m.poly(dil(front,-.14),h+.446,'e4e3df','roof',8)
    for sx in ([x+11,x+41,X-37,X-11] if bid==10 else [x+12,X-12]):
        sy=y+7.8
        m.box(sx,sy,h+.41,8.2,7.1,3.28,'c8c7c0')
        m.box(sx,sy,h+3.68,8.53,7.46,.32,'ebebe5','bcbcb7')
        m.box(sx,sy+3.58,h+.44,1.78,.18,2.47,'89979a')
        m.box(sx,sy+4.19,h+2.88,3.,1.53,.17,'e4e5e0')
        for s in (-1,1):m.box(sx+2.81*s,sy+3.62,h+2.04,.78,.16,.43,'656f74')
        m.rod((sx-2.6,sy+3.8,h+.65),(sx-2.6,y+14,h+.65),.074,'a24533')
    m.rod((x+3,y+14,h+.65),(X-3,y+14,h+.65),.081,'b13a2b')
    for sx in seq(x+5,X-5,round((X-x)/11)):
        for sy in (y+14,Y-2.15):m.box(sx,sy,h+.44,.16,.16,.54,'8f9391')
        m.box(sx,Y-3.24,h+.45,1.71,1.01,.95,'bfc1bd')
        m.box(sx,Y-3.21,h+1.4,1.78,1.08,.11,cream)
        m.box(sx,Y-2.718,h+.69,1.36,.06,.6,'727c7f')
    if bid==10:
        for k in [11,12]:walkway(m,B[k],5.25,True)
        for sx in (x+15,x+44,X-20):
            p=rect(sx-11,Y+2.7,sx+11,Y+6.65)
            bed(p);reserve(p)
            for v in seq(sx-10,sx+10,12):hedge(v,Y+3.2,.78,.16)
        paved(rect(x-2,Y,X+3,Y+8))
    else:
        # Bridge visible from the east plaza past the service drive in 044.
        bridge=clean(B[4]-g)
        register(bridge)
        m.prism(dil(bridge,.75),low-.57,.59,bronze,'d5d1c7',bottom=True)
        m.prism(dil(bridge,.78),20.56,.63,'d89742','c8c5bd',bottom=True)
        inner=dil(bridge,-2.29)
        for a,b,d,v in edges(inner):
            m.wall(a,b,.1,low-.65,'92b7c4','glazing',d/11,1.)
        for a,b,d,v in edges(bridge):
            m.wall(a,b,low,20.6-low,'709abb','glazing',d/12,1.45)
            m.beam(offset(a,v,.055),offset(b,v,.055),14.38,.21,.56,'384d5c')
            if d<5:continue
            for t in seq(.04,.96,round(d/1.36)):
                m.box(*offset(at(a,b,t),v,.079),low,.085,.085,20.7-low,'304859')
            column_grid(m,offset(a,v,-.85),offset(b,v,-.85),max(1,round(d/6.9)),0,low-.5,.41,'e9e9e2')
        walkway(m,B[5],5.25,True)
    return h


def relief(m,text,x,y,z,em,step,depth=.26,tilt=.49,tone='fffef8'):
    """Cast individual letters from the same local font used for the billboards.
    Font outline holes stay open. The back of each character leans toward the hall.
    """
    from fontTools.pens.basePen import BasePen
    from fontTools.ttLib import TTFont
    class Outline(BasePen):
        def __init__(self,gs):
            super().__init__(gs)
            self.loops=[]
            self.path=[]
        def _moveTo(self,p):self.path=[p]
        def _lineTo(self,p):self.path.append(p)
        def _closePath(self):
            if len(self.path)>2:self.loops.append(self.path)
            self.path=[]
        def _endPath(self):self._closePath()
        def _qCurveToOne(self,c,b):
            a=self.path[-1]
            for t in (.25,.5,.75,1.):
                self.path.append(at(at(a,c,t),at(c,b,t),t))
        def _curveToOne(self,c,d,b):
            a=self.path[-1]
            for t in (.2,.4,.6,.8,1.):
                self.path.append(at(at(at(a,c,t),at(c,d,t),t),at(at(c,d,t),at(d,b,t),t),t))
    from typefaces import choose
    filename,index=choose()
    with TTFont(filename,fontNumber=index) as face:
        glyphs=face.getGlyphSet()
        chars=face.getBestCmap()
        for i,c in enumerate(text):
            path0=Outline(glyphs)
            glyphs[chars[ord(c)]].draw(path0)
            body=Polygon()
            for ring in path0.loops:
                body=body.symmetric_difference(Polygon(ring).buffer(0))
            l,b,r,t=body.bounds
            body=affinity.translate(body,-(l+r)/2,-b)
            body=affinity.scale(body,em/(r-l),em/(t-b),origin=(0,0))
            mid=y-(i-.5*(len(text)-1))*step
            batch=m.batches['base']
            off=len(batch.verts)//3
            # Local axes are (right, up, in) with positive determinant.
            m.prism(body,0,depth,tone,'afad9d',bottom=True)
            verts=np.frombuffer(batch.verts,np.float32).reshape(-1,3)[off:]
            right,inside,up=verts.copy().T
            verts[:,0]=x-inside*cos(tilt)-up*sin(tilt)
            verts[:,1]=z+up*cos(tilt)-inside*sin(tilt)
            verts[:,2]=mid-right
            del verts
            for v in [-.30,.30]:
                m.rod((x-.45,mid+em*v,z-.31),(x-.45,mid+em*v,z+.46),.052,'acb0aa')
                m.rod((x-.92,mid+em*v,z-.10),(x-1.,mid+em*v,z+1.41),.059,'9c9c8f')


def culture_entry(m):
    """092–095. The lawn is a continuous terraced approach, flanked by stairs."""
    base_x=47.5;crest=37.4;mid=-96.25
    high=2.19
    main=rect(2,mid-27,crest,mid+27)
    pave=union([main,rect(1,mid-24,16,mid+24)])
    m.prism(pave,.08,high-.08,'bdbaa9','cbc8b9')
    m.surface(pave,high+.008,'plaza','eeeade')
    for yy in (mid-20,mid+20):
        stairs(m,(base_x,yy),(crest,yy),12.9,.155,high,2,'bab8b3')
        for s in (-1,1):
            y0=yy+6.61*s
            p=[(base_x,y0-.15),(base_x,y0+.15),(crest,y0+.15),(crest,y0-.15)]
            m.poly(Polygon(p),lambda x,y:.41+(base_x-x)/(base_x-crest)*(high-.15),'dfdcd5')
            for a,b,d,n in edges(Polygon(p)):
                top=lambda u:.41+(base_x-u[0])/(base_x-crest)*(high-.15)
                m.face([(*a,.1),(*b,.1),(*b,top(b)),(*a,top(a))],'c3bdb0')
        for cc in (-5.1,0,5.1):
            m.beam((2,yy+cc),(crest,yy+cc),high+.013,.13,.014,'948c7a')
    def plane(x):return .17+(base_x-x)*(high-.15)/(base_x-crest)
    ramp=rect(crest-.05,mid-13.37,base_x,mid+13.37)
    m.poly(ramp,lambda x,y:plane(x),'b0cc73','grass',4.7)
    for sign1 in (-1,1):
        sy=mid+sign1*13.36
        m.face([(crest,sy,.13),(base_x,sy,.13),(base_x,sy,.17),(crest,sy,high+.02)],'7e8a4b')
    for a,b in ((13.1,25.2),(27.6,crest)):
        p=rect(a,mid-13.42,b,mid+13.42)
        m.poly(p,high+.035,'acd16a','grass',4.7)
        m.poly(frame(p,.10),high+.058,'c4bdae')
    relief(m,'文化活动中心',43.,mid,plane(43.)-.018,2.47,3.79,.26,.58)
    # Curved glazed entrance and a slender secondary canopy.
    a=rect(-20,-136,9,-57)
    outline=disk(-19,-112,23,22).intersection(a)
    m.prism(outline,14.65,.44,'f4f3ed','d3d4c9',bottom=True)
    for angle in seq(-.92,1.08,6):
        m.pole(-19+21.6*cos(angle),-112+21.6*sin(angle),1.90,.34,12.78,'f0ede6',14)
    portal=rect(-17.9,-105.6,1.19,-86.8)
    m.prism(portal,8.24,.52,'efece5','c4bbac',bottom=True)
    for sy in seq(-104.45,-88.02,9):
        m.box(-4.83,sy,2.04,.12,1.74,3.7,'385462')
        m.box(-4.72,sy+.83,2.04,.12,.11,3.95,'b9c5c4')
        m.box(-4.70,sy-.02,2.99,.1,.06,.77,'c9cdcc')
    for xx in [58,68]:
        m.beam((xx,mid-45),(xx,mid+45),.154,.27,.015,'a7a098')
    # A small secondary identification strip under the canopy uses the old
    # label slot so that other renderers keep the same material identifiers.
    sign(m,'cult','文化活动中心',-4.57,mid,6.22,7.3,1.03,(0,1),'e5e8df')
    reserve(rect(-3,mid-28,base_x+1,mid+28))


def west_court(m):
    """076–078 (January 2023). Keep the through lane and both skywalks free."""
    blue='374f99';yellow='f8ab33';steel='a4acb4';z=.243
    site=rect(-564,-514.12,-490,-507.06)
    reserve(site.buffer(.46))
    m.prism(site,.019,.20,'dad4c8','e9e2cd')
    m.poly(rect(-563.86,-510.31,-490.12,-507.21),z,'db5067')
    m.poly(rect(-563.86,-513.98,-490.12,-510.31),z,'148875')
    for sx in (-554,-535,-511,-493):
        tree(sx,-506.42,'broad',1.03,.08)
    for sx in np.arange(-563,-490,1.08):hedge(sx,-515.33,.82,.08)
    for x in (-562.7,-558,-552,-546,-526,-502,-492.5):tree(x,-515.5,'broad',.83,.08)
    def post(x,y,h):
        m.pole(x,y,z,.074,h,blue,10)
        m.pole(x,y,z,.121,.037,blue,10)
        m.pole(x,y,z+h,.077,.048,yellow,10,.058)
    def bar(p,q,r=.031,c=yellow):
        m.rod((p[0],p[1],z+p[2]),(q[0],q[1],z+q[2]),r,c,7)
    # Twin striders and foot platforms on the red lane.
    for x in (-558.3,-524.4):
        for dx in (-1.09,0,1.09):post(x+dx,-507.91,1.15)
        for s in (-1,1):
            c=x+s*.545
            for q in (-1,1):
                a=c+q*.43
                m.pole(a,-507.91,z+.89,.103,.095,yellow)
                bar((a,-507.91,.94),(a,-508.18,.17),.047)
                bar((a,-508.18,.18),(a-q*.19,-508.18,.18),.05)
                m.box(a-q*.19,-508.18,z+.17,.26,.38,.055,yellow)
                bar((a,-507.91,.97),(a,-507.73,1.21))
            bar((c-.46,-507.73,1.21),(c+.46,-507.73,1.21))
    # Overhead ladder and graduated horizontal bars.
    for i in range(5):
        x=-551.4+1.55*i
        post(x,-507.94,1.92+.09*i)
        if i:bar((x-1.55,-507.94,1.74+.09*i),(x,-507.94,1.74+.09*i),.048,blue)
    for y in [-509.76,-508.25]:
        for x in [-536.1,-532.55]:post(x,y,2.18)
        bar((-536.1,y,2.14),(-532.55,y,2.14),.062,blue)
    for x in seq(-536.1,-532.55,11):bar((x,-509.76,2.12),(x,-508.25,2.12))
    # Wheel trainers, torque discs and curved sit-up benches.
    for x in (-558.4,-555.8,-521.2):
        y=-512.38;post(x,y,1.22)
        for s in (-1,1):
            cx=x+s*.45
            bar((x,y,.8),(cx,y,1.23),.057,blue)
            for a,b in zip(seq(0,2*pi,18),seq(0,2*pi,18)[1:]):
                point=lambda t:(cx,y+.11+.12*sin(t),1.23+.35*sin(t))
                f=lambda t:(cx+.36*cos(t),*point(t)[1:])
                bar(f(a),f(b),.026)
            for a in seq(0,2*pi,4)[:-1]:bar((cx,y+.11,1.23),f(a),.025)
    for x in (-546.7,-530.1,-504.8):
        y=-512.47
        for b in [-.39,.39]:
            for side in [-1,1]:
                bar((x+side*.67,y+b,0),(x+side*.67,y+b,.57),.049,blue)
        for i in range(13):
            u=i/12*2-1
            p=lambda s:(x+u*1.1,y+.4*s,.37+.33*(1-u*u))
            bar(p(-1),p(1),.032,blue)
            for d in (-1,1):
                if i:bar((x+last*1.1,y+.4*d,.37+.33*(1-last*last)),p(d),.049,blue)
            last=u
    for x in (-539.7,-514.5,-495.8):
        y=-512.3;post(x,y,1.05);m.pole(x,y,z+1.04,.27,.049,blue,16)
        for a in [0,2*pi/3,4*pi/3]:
            q=x+.68*cos(a);v=y+.68*sin(a)
            bar((x,y,.04),(q,v,.04),.04,blue)
            m.pole(q,v,z+.046,.09,.12,blue)
            m.pole(q,v,z+.16,.235,.062,yellow,16)
    # Yellow suspended seat in 078.
    for x in (-519,-499.8):
        y=-508.58
        for dx in [-1,1]:
            for dy in [-.64,.64]:post(x+dx,y+dy,2.1)
            bar((x+dx,y-.64,2.08),(x+dx,y+.64,2.08),.073,blue)
            for dy in [-.21,.21]:bar((x+dx*.74,y,2.05),(x+dx*.74,y+dy,.61),.018,steel)
        bar((x-1,y,2.07),(x+1,y,2.07),.061)
        for j in range(5):
            m.box(x,y-.23+.12*j,z+.55,1.54,.098,.064,yellow)
            m.box(x,y+.24,z+.62+.096*j,1.54,.064,.073,yellow)
    for x in [-513,-511.1,-509.2]:
        post(x,-509.6,1.1)
        post(x,-508.65,1.1)
    for y in [-509.6,-508.65]:bar((-513,y,1.1),(-509.2,y,1.1),.054,blue)


def dining(m):
    """080. Curved, overhanging balcony with the staircase beside the east door."""
    shell=clean(B[18])
    x,y,X,Y=shell.bounds
    fore=Polygon([(-45,-384),(-22,-384),(-19.6,-330),(-42,-327),(-54,-344)])
    fore=union([fore,rect(-28,-361.9,-17.71,-332.05)])
    paved(fore);reserve(fore)
    # The toe of the stairs must meet the walk, with no strip of bare soil.
    m.surface(rect(-21.4,-359.41,-17.78,-353.21),.158,'plaza','d5cdc0')
    # Follow the arc defined by the surveyed footprint, replacing the chord
    # by a buffered, smooth return at each mullion.
    curve=[(-42.39,-374.11),(-36.08,-365.37),(-32.69,-355.18),(-32.2,-344.5),(-35.60,-334.30)]
    points=smooth(curve,2)
    chain=LineString(points)
    for h,s in [(5.1,2.45),(10.95,3.18)]:
        shade=chain.buffer(s,cap_style=2,quad_segs=4)
        m.prism(shade,h-.34,.53,'efeee6','deddd6',bottom=True)
        rim=list(chain.offset_curve(-s).coords)
        for a,b in zip(rim,rim[1:]):
            if h<8 and min(a[1],b[1])<-353.35 and max(a[1],b[1])>-359.45:continue
            rail(m,a,b,h+.19,1.03,'828f92',True)
    for a,b in zip(points,points[1:]):
        n=perp(a,b);d=math.dist(a,b)
        for h in [1.14,2.28,3.52,6.72,8.03,9.49]:
            m.beam(offset(a,n,.04),offset(b,n,.04),h,.14,.091,'657373')
        m.box(*offset(a,n,.013),.12,.115,.115,10.07,'a7aeae')
    # The stair lands outside the facade, with railings and a projecting frame.
    stairs(m,(-19.15,-356.3),(-29.19,-356.3),4.68,.18,5.28,3,'b5b8b7')
    m.box(-31.02,-356.3,4.76,3.74,5.09,.53,'dfdbd1')
    for y in [-358.87,-353.73]:
        m.box(-30.88,y,.13,.53,.49,10.81,'ecebe5')
        m.box(-30.85,y,10.84,6.2,.44,.51,'f8f6ee')
        rail(m,(-29.24,y),(-32.69,y),5.29,1.12,'bfc4c1',True)
    m.box(-32.72,-356.32,5.32,.56,3.99,3.65,'324f55')
    for y in [-357.92,-356.32,-354.72]:
        m.box(-32.36,y,5.33,.14,.09,3.71,'c9c8bd')
    m.box(-32.35,-345.4,.19,1.29,8.9,4.45,'344854')
    for yy in seq(-349.3,-341.7,5):
        m.box(-31.64,yy,.2,.154,1.45,3.46,'4b6c75')
        m.box(-31.55,yy-.74,.22,.092,.077,3.47,'b3c0bf')
        m.box(-31.44,yy+.51,1.17,.077,.055,1.1,'eae7dd')
        m.box(-31.51,yy,1.3,.075,1.44,.071,'a0433a')
    m.box(-31.41,-345.54,3.63,.43,9.58,.92,'82362e')
    sign(m,'food18','东二食堂',-31.16,-345.54,3.62,4.52,.98,(0,1),white)
    for i in range(6):
        m.box(-31.29,-344+i*.19,4.6,.6,.065,.13,'8b999e')
    for i in range(4):
        m.box(-32.32,-351.46-i*2.24,2.67,.34,1.85,.48,['0f978b','dc6a49'][i%2])
    for x,sy in [(-35.36,-365.6),(-31.46,-350.46),(-31.45,-340.22),(-34.1,-334.82)]:
        m.pole(x,sy,.14,.305,10.55,white,12)
