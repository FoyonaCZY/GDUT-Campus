"""The offset junction outside the northwest gate, in east/south metres.

The north side of the ring is continuous lawn and a perimeter fence until
Guoyi East Road. The footway beside Dining 3 stays on the residence side.
"""
from architecture import *
import pavement

PERIMETER=[(-712.5,-194.72),(-676.36,-208.58),(-636.,-225.83),(-593.81,-240.49),
           (-547.01,-253.78),(-509.33,-262.17),(-497.35,-276.11),(-490.22,-299.66),
           (-487.89,-316.33),(-488.45,-332.04),(-488.92,-345.53),
           (-486.563,-358.118),(-485.617,-377.913),(-482.39,-396.61),(-487.65,-396.73)]

def crossing(m,cx,cy,heading,span):
    # Bars are parallel to pedestrian travel. No stripe follows the retired spur.
    count=round(span/.741)
    for j in range(count):
        q=(j-(count-1)/2)*.741
        m.box(cx+q*cos(heading),cy+q*sin(heading),.113,.382,3.612,.018,'ecebe0',angle=heading)

def street_lamps(m,d,x,y,ang):
    m.pole(x,y,.109,.093,4.256,'647277',10,.067)
    m.pole(x,y,.102,.188,.49,'445865',12)
    def q(a,b):return x+a*cos(ang)-b*sin(ang),y+a*sin(ang)+b*cos(ang)
    for s in [-1,1]:
        d.box(*q(0,s*.212),2.718,.356,.263,1.178,'343d3e',angle=ang)
        for i,col in enumerate(('258472','a87c35','b94331')):
            z=2.923+i*.349
            d.rod((*q(0,s*.324),z),(*q(0,s*.37),z),.129,col,10)
            d.box(*q(0,.41*s),z+.136,.306,.19,.039,'49504c',angle=ang)

def junction(m,d):
    # Two staggered kerb openings, separated by the eastbound walk.
    crossing(m,-516.2,-229.14,1.354,24.84)
    crossing(m,-467.31,-238.16,1.426,24.74)
    crossing(m,-482.49,-251.34,.002,10.42)
    street_lamps(m,d,-511.1,-215.86,1.351)
    street_lamps(m,d,-521.93,-241.91,1.351)
    street_lamps(m,d,-473.68,-251.91,1.404)
    # The northwest gate opens onto a small paved fan and a narrower avenue.
    pad=Polygon([(-521.41,-214.77),(-508.41,-217.83),(-499.1,-201.6),
                 (-499.95,-190.42),(-514.81,-188.66),(-521.6,-202.31)])
    reserve(pad.buffer(1.31));paved(pad)
    for sx,sy in [(-515.73,-207.12),(-505.82,-212.73),(-514.57,-203.33)]:
        for n in range(3):
            u=sx+.64*n
            m.pole(u,sy,.114,.081,.755,'3e4543',9)
            for z in (.489,.603):d.pole(u,sy,z,.082,.048,'edbf55',9)
    for s in (-1,1):
        for j in range(5):
            sy=-213+j*1.725
            q=-510.61+s*2.94+j*.304
            m.box(q,sy,.141,.106,.105,.92,'b0b6ab')
            if j<4:
                for z in (.34,1.033):d.rod((q,sy,z),(q+.304,sy+1.725,z),.032,'c9c8bf')
                for k in range(1,6):
                    t=k/6
                    d.box(q+t*.304,sy+t*1.725,.312,.024,.023,.771,'8c9893')
    # Planting is contained within the west precinct. The footway bends
    # round the dining hall and never reaches the junction through the lawn.
    line=LineString(PERIMETER)
    reserve(line.buffer(.76))
    for a,b in zip(PERIMETER,PERIMETER[1:]):
        length=math.dist(a,b)
        m.beam(a,b,.051,.244,.37,'918d83')
        if a[0]>-498. and b[1]<-311.:
            # The north-south edge is a wrought rail, not a wire sports net.
            n=max(1,round(length))
            angle=atan2(b[1]-a[1],b[0]-a[0])
            for i in range(n):
                x,y=at(a,b,(i+.5)/n)
                d.fitting(pavement.rail_section,x,y,.383,angle,length/n,1.)
                if i%4 and y < -348.:
                    d.fitting(pavement.planter_tile,x-.612,y,.113,angle,.85)
            for t in seq(.09,.96,max(2,round(length/4.76))):
                x,y=at(a,b,t)
                if -392.<y<-370.:
                    hedge(x-.694,y,.547,.147)
        else:m.wall(a,b,.38,1.668,'374645','net',length/2.818,.745)
        d.beam(a,b,.396,.077,.065,'495953')
        d.beam(a,b,1.914,.073,.083,'414d49')
        for t in seq(0,1,max(1,round(length/4.97)))[:-1]:
            u,v=at(a,b,t)
            m.box(u,v,.055,.273,.283,2.17,'c1c1b3')
            d.box(u,v,2.222,.339,.34,.096,'aaa99f')
    for x,y,s in [(-489.622,-316.778,.873),(-492.179,-313.818,1.071),
                  (-489.609,-322.118,.928),(-489.343,-329.178,.725)]:
        tree(x,y,'broad',s,.053)
    for u,v in [(-572.,-252.),(-562.,-260.6),(-554.,-267.3),(-542.6,-267.8),
                (-531.2,-265.9),(-524.3,-274.12),(-507.3,-281.96),(-504.,-292.2)]:
        tree(u,v,'broad',.79,.024)
    # Roadside plaque and the round speed-limit sign beside the courts.
    x,y=-513.91,-173.92
    m.pole(x,y,.127,.064,3.44,'968d7a',8)
    m.box(x,y,2.615,2.98,.137,.868,'45668a')
    sign(d,'ringwest','环教西路',x,y-.087,2.86,2.032,.411,(1,0),'f4f9f8')
    d.box(x,y-.077,2.62,2.927,.021,.111,'d1dae3')
    x-=2.4
    m.pole(x,y,.104,.053,2.541,'796e65',8)
    m.rod((x,y,2.75),(x,y-.103,2.75),.448,'b23732',24)
    d.rod((x,y-.101,2.75),(x,y-.136,2.75),.384,'e6e6dc',24)
    sign(d,'ringlimit','25',x,y-.152,2.62,.436,.341,(1.,0.),'37332e')
