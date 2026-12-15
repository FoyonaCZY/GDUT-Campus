"""Street-scale architectural components for every district."""
from geometry import *
from textures import signtext,materials,folder
from PIL import Image,ImageDraw
import random,math
import window_fittings as fittings

def outdoor_unit():
    if 'compressor' in materials:return
    materials['compressor']={'name':'室外机百叶','tex':'outdoor.png','rough':.69}
    im=Image.new('RGB',(384,256),'#d5d4c7')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((8,6,377,249),14,'#e1e3de','#989c99',4)
    d.line((252,6,252,250),'#90968b',3)
    d.ellipse((22,19,237,234),'#444845','#a1a59c',5)
    for a in seq(0,2*pi,6)[:-1]:
        u,v=128+62*cos(a),126+62*sin(a)
        d.ellipse((u-34,v-37,u+34,v+37),'#363b38')
    for r in range(11,105,6):d.ellipse((129-r,126-r,129+r,126+r),outline='#bac1bd',width=2)
    for a in seq(0,2*pi,8)[:-1]:d.line((129,126,129+105*cos(a),126+105*sin(a)),'#b6b7ae',2)
    d.ellipse((113,110,145,142),'#dadcd8')
    d.rectangle((268,35,357,56),'#5d7780')
    for i in range(5):d.line((279,182+i*7,348,182+i*7),'#a6a69e',3)
    im.save(folder/'outdoor.png')

def articulate(m,g,inner,n,base,fh,style,rng):
    dom=style=='dorm'
    from frontage import shop_clearance
    omit=shop_clearance(m.meta.get('cad'))
    lift=int(base>=fh-.001)
    h=base+fh*(n-lift)
    if dom:outdoor_unit()
    from west_stairs import court_side
    for a,b,d,v in edges(inner):
        if m.meta.get('cad')==115 and court_side(a,b):continue
        if d<9 or abs(v[1])<.94:continue
        bays=max(1,round(d/(3.85 if dom else 3.55)))
        angle=atan2(b[1]-a[1],b[0]-a[0])
        def pos(t,r=.07):return offset(at(a,b,t),v,r)
        for j in range(bays+1):
            m.box(*pos(j/bays,.05),base,.087,.17,h-base,'b2b5af',angle=angle)
        for j in range(n-lift):
            z=base+j*fh
            if j<2 and style!='glazing':
                # At street height, the frame profile and opened top lights
                # have parallax. Higher floors retain the corresponding atlas.
                dw=d/bays
                variant=fittings.dorm if dom else fittings.classroom
                for i in range(bays):
                    scale=dw/(3.85 if dom else 3.55)
                    vertical=fh/(3.32 if dom else 4.15)
                    m.fitting(variant,*pos((i+.5)/bays,.023),z,angle+pi,scale,vertical)
                    if not dom and (i*13+j+int(a[1]))%5 in (0,2):
                        m.fitting(fittings.fanlight,*pos((i+.618)/bays,.037),z,angle+pi,scale,vertical)
            if not dom:
                m.beam(pos(0,.13),pos(1,.13),z+.84,.36,.107,'c1c1b9')
                if style!='glazing':m.beam(pos(0,.34),pos(1,.34),z+fh-.45,.89,.115,'c5c2b8')
            if dom:
                for i in range(bays):
                    if (i+j)%9==1:continue
                    # A small offset toward the projection of the bay's sill.
                    # Quarter-width offsets on the painted atlas keep the
                    # actual unit beneath its host bay when the lights change.
                    u=(i+.704)/bays
                    p,q=pos(u-.49/d,.435),pos(u+.49/d,.435)
                    m.box(*pos(u,.20),z+.27,.98,.44,.652,'d8d9d3',angle=angle)
                    m.wall(p,q,z+.27,.652,'eeeeee','compressor')
                    if j<2:m.fitting(fittings.condenser_rack,*pos(u,.441),z+.269,angle+pi)
                    if j<2 and rng.random()<.16:
                        cc=rng.choice(['b0c8cf','dcbea0','97b2c7','d9d3bf','c1b2c0','89a6a1'])
                        # One complete, non-blocking fixture per supporting
                        # pole, extruded cloth and clips. Keep the original
                        # placement stream independent of the level of detail.
                        m.fitting(fittings.linen(cc),*pos(u-.202/d,.62),z,angle+pi,1.,fh/3.26)
    for a,b,d,v in edges(g):
        if m.meta.get('cad')==115 and court_side(a,b):continue
        if d<11:continue
        for j in range(n-lift):
            z=base+j*fh
            if style!='glazing':
                m.beam(offset(a,v,-.04),offset(b,v,-.04),z+1.084,.074,.074,'bcc6c5')
        if d>15:
            for u in seq(.04,.96,max(1,int(d/29))):
                x,y=offset(at(a,b,u),v,-.21)
                foot=base if omit is not None and omit.contains(Point(x,y)) else .06
                m.pole(x,y,foot,.086,h-foot,'9ea9a7',8)
                if foot<.3:
                    m.fitting(fittings.drain_head,x+v[0]*.127,y+v[1]*.127,foot,atan2(-v[0],v[1]))
                for level in range(min(3,n-lift)):
                    m.box(x,y,base+level*fh+.739,.203,.213,.055,'7a837d')
    # Underside details on pilotis. Real shadows remain visible through the ground floor.
    if base>2 and not m.meta.get('shop_front'):
        for p in parts(g):
            x,y,X,Y=p.bounds
            if X-x<15:continue
            for sx in seq(x+4,X-4,max(1,round((X-x)/8))):
                segments=p.intersection(LineString([(sx,y-1),(sx,Y+1)]))
                for s in getattr(segments,'geoms',[segments]):
                    if s.length<3 or s.geom_type!='LineString':continue
                    u,v=s.coords[0],s.coords[-1]
                    m.beam(u,v,base-.86,.42,.54,'ada99d')
                    m.box(sx,s.centroid.y,base-.96,.27,2.5,.126,'657273')
                    m.box(sx,s.centroid.y,base-.99,.22,2.34,.058,'edf0e9')
            if Y-y>9:
                for sy in [y+1.86,Y-1.86]:
                    m.box((x+X)/2,sy,base-.64,X-x-3,.42,.31,'c2bdae')
