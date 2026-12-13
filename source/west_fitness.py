"""West fitness park and the small courts opposite. Frames along the street show
three lit risers, a covered exercise area, table tennis and badminton-height nets.
"""
from frontage import *

def standard(m,d,x,y,h=4.42):
    # Short square lamps with a recessed vertical luminous strip.
    m.box(x,y,.088,.198,.198,h,'505c5e')
    d.box(x,y,h+.08,.233,.233,.113,'73817d')
    for s in (-1,1):d.box(x,y+s*.106,h-.683,.085,.04,.689,'e7e2c3',mat='west_lamp')
    m.meta.setdefault('soffit',[]).append([x,h-.54,y,'warm'])

def park(sc):
    prepare()
    m=Mesh('07 体育场地','西区智能健身公园与球台')
    d=Mesh(TRIM_LAYER,'球台、健身器材和花木')
    z=.651
    plaza=rect(-752.64,-396.75,-719.88,-358.71)
    m.prism(plaza,.095,z-.1,'948f79','969a8c')
    m.surface(plaza,z,'walk','c4bfaf')
    for j in range(3):
        h=.163+(j+1)*.162
        y=-397.687+.378*j
        m.box(-735.8,y,.087,13.56,.391,h-.087,'928e77','c6c6b3')
        d.box(-735.8,y-.198,h-.041,13.641,.032,.021,'ffcd71',mat='west_amber')
    # Lit letters on the grass at the corner of the site.
    f=Front(m,d,-728.307,-397.458,NORTH,.198)
    f.block(0,.09,.072,8.81,.251,.072,'74796d',True)
    label='智能户外健身主题公园'
    f.letters(label,.071,.271,.181,7.149,.579,'fffcdd',True)
    f.letters('FITNESS THEME',-1.538,.266,.871,3.504,.349,'eaeed5',True)
    f.letters('PARK',1.927,.337,.844,2.345,.884,'fefae1',True)
    for x in [-749.9,-735.7,-723.6]:
        standard(m,d,x,-387.94)
        for u in (-1,1):
            m.pole(x+u*1.13,-387.92,z,.113,3.419,'7e8680',9)
            m.rod((x,-387.92,3.885),(x+u*1.82,-387.92,3.885),.069,'6a7874')
            d.box(x+u*1.36,-387.92,3.933,1.36,.821,.068,'416170')
        # Outdoor fitness frames and footrests.
        for u in (-2.08,0,2.08):
            m.pole(x+u,-382.61,z,.084,1.331,'568778',10)
            m.rod((x+u-.77,-382.61,1.999),(x+u+.77,-382.61,1.999),.053,'449889',7)
            for a in (-1,1):
                d.rod((x+u+a*.53,-382.61,1.963),(x+u+a*.32,-382.61,.965),.031,'799d90')
                d.box(x+u+a*.32,-382.54,.914,.263,.621,.078,'766946')
    for x in (-749.46,-741.29,-733.1,-724.93):
        for y in (-378.,-369.43):
            m.pole(x,y,z,.086,3.496,'cacabd')
            for u in (-1,1):
                d.face([(x,y+u*.17,4.179),(x+3.827,y+u*.17,3.233),
                        (x+3.827,y+u*3.26,3.094),(x,y+u*3.26,3.359)],'dddaca','fabric')
    for x,y in [(-752.1,-394.2),(-722.,-397.46),(-749.54,-361.27),(-731.9,-363.2)]:
        tree(x,y,'broad',.629,z)
        m.pole(x,y,z,.92,.164,'838571',12)
        for s in [-1,1]:
            d.rod((x+s*.811,y,z+.13),(x+s*.136,y,z+2.075),.063,'547963',6)
    # Facing the other side of the road there is a row of low table nets.
    yard=rect(-757.,-461.63,-716.14,-418.12)
    m.prism(yard,.074,.485,'76897f','3f967f')
    m.poly(yard,.573,'459b8c','asphalt',6)
    for j in range(3):
        m.box(-737.5,-417.09-j*.403,.117,9.162,.443,.149+j*.146,'8b8378','c3c7af')
    for x in (-752.197,-745.5,-738.803,-732.106,-725.41,-718.706):
        y=-424.76
        m.box(x,y,1.276,1.531,2.745,.076,'a33842','346b84')
        d.box(x,y,1.353,.022,2.718,.006,'e1e9dd')
        m.box(x,y,1.365,1.714,.033,.155,'324657')
        d.box(x,y,1.51,1.733,.038,.019,'e0e2dc')
        for s in (-1,1):
            for t in (-1,1):
                m.rod((x+s*.588,y+t*1.04,.56),(x-s*.209,y+t*.468,1.286),.041,'944340')
    for x in (-751.1,-741.72,-732.34,-722.96):
        for y in (-437.61,-453.77):
            q=rect(x-3.05,y-6.7,x+3.05,y+6.7)
            m.poly(q,.594,'539f8f','asphalt',6)
            m.poly(frame(q,.061),.624,'e8ded3')
            for sign in (-1,1):
                m.beam((x-3.04,y+sign*1.98),(x+3.04,y+sign*1.98),.616,.053,.016,'e6e3cf')
                m.pole(x+sign*3.135,y,.58,.043,1.563,'edeed9',7)
            m.wall((x-3.141,y),(x+3.141,y),1.391,.753,'6c6a57','net',7,.61)
            m.box(x,y,2.135,6.33,.036,.051,'e4dfde')
    for x in (-755.33,-746.97,-727.841,-718.4):
        for y in (-421.53,-445.5,-460.58):
            m.pole(x,y,.541,.082,6.722,'b1bcb8',8)
            m.box(x,y,7.22,1.33,.232,.126,'9fa4a3')
            d.box(x,y,7.159,1.251,.259,.059,'f0f2f2',mat='west_strip')
            m.meta.setdefault('soffit',[]).append([x,6.67,y,'cool'])
    for section in (plaza,yard):
        paved(dil(section,1.671));reserve(dil(section,2.217))
    sc.finish(m);sc.finish(d)
    sc.poi('西区智能健身公园',-734.419,-385.47,1.79,51.,-3.119,.321,'生活西区','健身主题公园 乒乓球 羽毛球 西苑二路')
    sc.landmarks[-1]['arrival']=[-727.86,-405.46,.065,196.,3.]
