"""Window-wall sections compiled as solids. Local +Y is into the room.

The room is modelled as far as can be seen from the surrounding gallery.
Depths and joinery are reconstructions, not an as-built survey.
"""
from math import cos, sin, pi, sqrt
from sections import profile, face_with_holes, band, frame, sweep, panel, tube, elbow_path
from geometry import tint

ALLOY='667573'
SEAL='30393a'
WHITE='d4d5c9'
STEEL='abb2b3'
JAMB='bdb6a6'
SHADE='64655d'
FRAME='364546'
DORM_W=3.85
STUDIO_W=3.55
# x extent, sill, opening head. The door has a stepped threshold.
DORM=(-.579,1.427,1.063,2.884)
DOOR=(-1.756,-.752,.072,2.878)
STUDIO=(-1.608,1.631,.979,3.636)
LAB=(-1.65,1.656,1.118,3.592)


def rect(a,b,z,t):
    return [(a,z),(b,z),(b,t),(a,t)]


def sheet(m,a,b,z,t,y,c,mat='base',reverse=False):
    p=[(x,y,h)for x,h in rect(a,b,z,t)]
    m.face(p[::-1] if reverse else p,c,mat)


def throat(m,opening,c,door):
    a,b,z,t=opening
    def ring(y,inset):
        return [(x,y,h) for x,h in rect(a+inset,b-inset,z+(0 if door else inset),t-inset)]
    stations=[(.0,0),(.018,.015),(.102,.015),(.123,.033),(.241,.033),(.296,-.009)]
    for j,((y,v),(y1,v1)) in enumerate(zip(stations,stations[1:])):
        band(m,ring(y,v),ring(y1,v1),tint(c,[1.03,.938,.763,.705,.964][j]),reverse=True)
    if not door:
        # Cut stone stool, stop for the closed sash, bevel, drip and end grain.
        section=[(.177,z+.046),(.08,z+.046),(-.197,z+.016),(-.21,z+.009),
                 (-.21,z-.028),(-.194,z-.04),(-.171,z-.04),(-.165,z-.026),
                 (-.143,z-.026),(-.139,z-.04),(.012,z-.04),(.015,z+.004)]
        sweep(m,[(a-.069,y,h) for y,h in section],(b-a+.138,0,0),'c1baad')
        # Lintel carries a shallow rebate on the underside.
        sweep(m,[(a-.037,y,t+h) for y,h in [(-.065,.048),(.03,.048),(.03,-.023),(-.019,-.023),
               (-.021,-.01),(-.033,-.01),(-.041,-.023),(-.061,-.017)]],(b-a+.074,0,0),tint(c,1.04))
    else:
        sweep(m,[(a-.027,y,z+h) for y,h in [(-.152,.011),(-.126,.028),(.228,.028),(.228,-.018),(-.152,-.018)]],
              (b-a+.054,0,0),'aba89e')
    # The one-piece back face has the wider, splayed opening.
    return rect(a-.009,b+.009,z if door else z-.009,t+.009)


def core(m,kind,finish,corner):
    dorm=kind=='res'
    width,high=(DORM_W,3.32) if dorm else (STUDIO_W,4.15)
    body=rect(-width*.5,width*.5,0.,high)
    apertures=[DORM,DOOR] if dorm else [LAB if kind=='lab' else STUDIO]
    face_with_holes(m,body,[rect(*o) for o in apertures],0.,finish)
    inner=[throat(m,o,finish,o==DOOR) for o in apertures]
    face_with_holes(m,body,inner,.296,'c8c1b0',reverse=True)
    band(m,[(x,0.,h)for x,h in body],[(x,.296,h)for x,h in body],tint(finish,.854))
    if dorm:
        # The door is actually recessed. Ventilation slots are above a
        # glazed upper panel; there is no room-height printed door card.
        a,b,z,t=DOOR
        sheet(m,a+.047,b-.047,z+.012,1.774,.201,'6a7d78')
        sheet(m,a+.047,b-.047,2.477,t-.041,.22,'343e3c')
        sheet(m,a+.046,b-.046,z+.029,1.764,.237,'66746a',reverse=True)
    a,b,z,t=apertures[0]
    # Tubular mullions and transoms remain silhouettes beyond the range of
    # the hardware. All positions are on the recess, not the facade plane.
    nx=3 if dorm else 4
    nh=2 if dorm else 3
    for i in range(nx+1):
        x=a+.049+(b-a-.098)*i/nx
        span=.054 if i in (0,nx) or (not dorm and i==2) else .038
        m.box(x,.18,z+.036,span,.091,t-z-.067,FRAME,mat='extrusion')
    for j in range(nh+1):
        h=z+.05+(t-z-.10)*j/nh
        m.box((a+b)/2,.175,h-.022,b-a-.068,.084,.044,FRAME,mat='extrusion')
    if dorm:
        for x in (DOOR[0]+.06,DOOR[1]-.06):
            m.box(x,.183,.091,.075,.104,2.761,ALLOY,mat='extrusion')
        for h in (1.749,2.471,2.792):
            m.box(-1.254,.193,h,.924,.086,.062,ALLOY,mat='extrusion')
    # Return perpendicular walls before they meet at an outside corner.
    # The last module of a run uses an inner blind, clear of the other wing.
    deep=.476 if corner else (1.675 if dorm else 2.263)
    left=-width/2+.007;right=-left
    ceiling=high-(.35 if dorm else .45)
    base=.067
    sheet(m,left,right,base,ceiling,deep,'495653' if dorm else '444f51')
    for x,s in ((left,1),(right,-1)):
        ring=[(x,.295,base),(x,deep,base),(x,deep,ceiling),(x,.295,ceiling)]
        m.face(ring if s>0 else ring[::-1],'808279')
    for h,c in ((base,'555853'),(ceiling,'908d80')):
        ring=[(left,.295,h),(right,.295,h),(right,deep,h),(left,deep,h)]
        m.face(ring if h==base else ring[::-1],c)
    if dorm:
        # The gallery-side drain follows the grout joint, clear of the
        # opening and carried through the floor sleeve at both ends.
        m.pole(1.706,-.094,.063,.052,3.2,'bbbfb5',12)


def shutter_map(head,angle,offset):
    def rot(x,y,z):
        dy=y-offset;dz=z-head
        return x,offset+dy*cos(angle)-dz*sin(angle),head+dz*cos(angle)+dy*sin(angle)
    return rot


def fan(m,g,a,b,z,t,opening,detail=True):
    """Projected sash, head pivot, pane and operating stays share one hinge."""
    xm=(a+b)/2
    w=b-a;h=t-z
    # Positive Z is up. A negative rotation takes the sill outwards.
    rot=shutter_map(t,-opening,.159)
    rim=[(0.,.136,ALLOY),(.004,.132,ALLOY),(.032,.132,'586967'),
         (.04,.14,SEAL),(.04,.174,SEAL),(.029,.18,FRAME),(0,.18,ALLOY)]
    frame(m,xm,(t+z)*.5,w,h,rim,mapper=rot)
    g.face([rot(u,.162,v)for u,v in rect(a+.034,b-.034,z+.033,t-.034)],'88a2a7','shop_glass')
    if not opening:return
    for x in [a+.012,b-.012]:
        toe=rot(x,.168,z+.072)
        hinge=(x,.166,z+.225)
        elbow=(x,.025,z+.16)
        for p,q in [(toe,elbow),(elbow,hinge)]:
            tube(m,[p,q],.0066,STEEL,n=7)
        tube(m,[(x-.011,elbow[1],elbow[2]),(x+.011,elbow[1],elbow[2])],.013,FRAME,n=8)
        tube(m,[(x-.044,.149,t),(x+.044,.149,t)],.013,STEEL,n=10)
    if detail:
        tube(m,[rot(x,.115,z+.021) for x in [xm-.067,xm+.067]],.011,ALLOY,n=8)


def door_set(m,g,variant):
    a,b,z,t=DOOR;x0=.5*(a+b)
    frame(m,x0,(z+t)*.5,b-a-.063,t-z-.068,
          [(0,.104,FRAME),(.007,.089,ALLOY),(.049,.089,ALLOY),(.049,.124,SEAL),(.057,.126,SEAL),
           (.057,.153,SEAL),(.042,.155,FRAME),(.042,.243,ALLOY),(0,.243,ALLOY)])
    for i in range(6):
        h=2.542+i*.04
        sweep(m,[(a+.092,y,h+dz) for y,dz in [(.121,0),(.126,-.01),(.197,.022),(.194,.031)]],(b-a-.184,0,0),ALLOY,'extrusion')
    g.face([(x,.2,h)for x,h in rect(a+.079,b-.079,1.794,2.478)],'9fb2ad','shop_glass')
    # Pressed lower leaf. Recessed field, taper and folded stainless shoe.
    col=('637d78','62777a','64756a','73807d')[variant%4]
    frame(m,x0,.939,.822,1.502,[(0,.178,ALLOY),(.024,.168,ALLOY),(.033,.168,SEAL),(.058,.197,col),
                                (.058,.202,col),(0,.202,ALLOY)])
    panel(m,(x0,.198,.94),.702,1.374,.009,.018,.003,col,'extrusion',n=2)
    panel(m,(x0,.181,.159),.872,.094,.023,.006,.004,'878d84','extrusion',n=2)
    for h in (.365,1.31,2.265):
        tube(m,[(a+.087,.134,h),(a+.087,.134,h+.113)],.013,STEEL,n=9)
    cx=b-.139
    panel(m,(cx,.142,1.225),.066,.215,.031,.022,.005,'93a29c','extrusion',n=2)
    tube(m,elbow_path([(cx,.168,1.25),(cx,.06,1.25),(cx-.143,.06,1.249),
                       (cx-.151,.097,1.248)],.018,4),.012,STEEL,n=11)
    tube(m,[(cx,.127,1.166),(cx,.109,1.166)],.018,FRAME,n=10)
    # Offset U-shaped pipe brackets and a real socket joining the riser.
    for h in (.391,2.623):
        tube(m,[(1.706,-.094,h+d) for d in [0,.009,.047,.057]],
             [.055,.064,.064,.055],'abaea2',n=13)
        tube(m,[(1.706+.062*cos(j*pi/10),-.094-.062*sin(j*pi/10),h+.027)
                for j in range(11)],.006,STEEL,n=6)
        for s in [-1,1]:
            m.box(1.706+s*.066,-.042,h+.014,.009,.094,.027,ALLOY)
    tube(m,elbow_path([(1.706,-.094,2.605),(1.706,-.094,2.815),
                        (1.593,-.094,2.942),(1.43,-.094,2.942),(1.43,.008,2.942)],.064,4),
         .021,'aeb3a8',n=9)


def windows(m,g,kind,variant):
    dorm=kind=='res'
    a,b,z,t=DORM if dorm else LAB if kind=='lab' else STUDIO
    if dorm:door_set(m,g,variant)
    frame(m,(a+b)*.5,(z+t)*.5,b-a-.056,t-z-.058,
          [(0,.118,FRAME),(.012,.102,ALLOY),(.043,.102,ALLOY),(.047,.13,SEAL),
           (.05,.137,SEAL),(.051,.184,FRAME),(.037,.214,ALLOY),(.034,.238,ALLOY),(0,.238,FRAME)])
    nx=3 if dorm else 4;nh=2 if dorm else 3
    dw=(b-a-.098)/nx;dh=(t-z-.1)/nh
    for i in range(nx):
        for j in range(nh):
            x=a+.049+dw*i;bottom=z+.05+j*dh
            gap=.029 if i==0 else .021
            end=dw-(.031 if i==nx-1 else .021)
            vent=(j==nh-1 and i==(1 if variant%2 else nx-2)) or (kind=='lab' and i==0 and j==1)
            angle=(.245 if dorm else .383) if variant in (1,2) else 0.
            if vent:
                fan(m,g,x+gap,x+end,bottom+.023,bottom+dh-.024,angle)
            elif not dorm and j==1 and i in (0,3):
                # Two tracking planes, with their own pull channels.
                s=.007 if i==0 else -.018
                fz=bottom+dh*.5;cx=x+(gap+end)*.5
                frame(m,cx,fz,end-gap,dh-.05,[(0,.122+s,ALLOY),(.038,.122+s,ALLOY),(.038,.168+s,SEAL),(0,.168+s,FRAME)])
                sheet(g,x+gap+.029,x+end-.029,bottom+.058,bottom+dh-.057,.139+s,'859ca5','shop_glass')
                tube(m,elbow_path([(x+gap+.016,.131+s,fz-.087),(x+gap+.016,.082+s,fz-.087),
                     (x+gap+.016,.082+s,fz+.087),(x+gap+.016,.132+s,fz+.087)],.018,3),.009,STEEL,n=8)
            else:
                sheet(g,x+gap-.008,x+end+.008,bottom+.013,bottom+dh-.013,.169,'819ba5','shop_glass')
    # Two tracks, including recessed drainage slots at their open ends.
    for depth in (.029,.062):
        sweep(m,[(a+.053,depth+y,z+v)for y,v in [(-.009,.037),(-.009,.059),
                 (-.006,.062),(.004,.059),(.004,.047),(.01,.047),(.01,.037)]],
              (b-a-.106,0.,0.),STEEL,'extrusion')
    for x in (a+.237,b-.237):
        panel(m,(x,-.208,z-.009),.063,.013,.011,.005,.001,'514b42',n=2)
