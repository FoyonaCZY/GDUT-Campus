"""Spatial refinements from the south-to-north flyover, in campus metres."""
from architecture import *

def curve(points,steps=3):
    ring=points
    for i in range(steps):
        ring=[at(a,b,t) for a,b in zip(ring,ring[1:]+ring[:1]) for t in (.25,.75)]
    return Polygon(ring)

def platform(m,shell):
    # Image 001, north edge of the raised terrace. Scallops run along the
    # park beyond the north grille, with one flight beside Innovation Avenue.
    lip=curve([(365.82,382.12),(365.82,358.79),(378.2,359.29),
               (386.42,359.23),(393.25,345.1),(401.35,344.16),
               (413.64,348.87),(419.25,346.58),(428.03,343.32),
               (434.03,360.14),(443.01,373.74),(451.06,379.78),
               (451.76,400.1),(366.05,398.9)])
    outer=union([rect(366.,379.5,455.,571.),lip,rect(349.,407.8,449.,449.2),
                 rect(350.,487.9,447.,537.5),rect(343.,449.,367.,489.),rect(444.,530.,479.,570.)])
    holes=[
        curve([(379.,405.67),(386.12,397.73),(382.51,384.67),(382.84,373.24),
               (393.51,371.6),(401.69,375.89),(418.73,374.84),(427.41,379.33),
               (423.67,390.68),(427.91,397.29),(421.07,405.78),(399.86,406.1),(393.3,405.28)]),
        curve([(381.14,423.89),(390.14,421.09),(400.32,422.36),(418.94,425.84),
               (423.71,425.4),(425.35,434.47),(422.53,443.37),(413.71,438.79),
               (401.11,438.37),(386.31,442.68),(381.1,439.44),(389.07,431.1),(381.,428.12)]),
        curve([(390.61,455.33),(397.82,450.61),(411.33,455.3),(426.31,451.83),
               (431.88,458.01),(425.63,467.99),(429.06,477.54),(421.08,482.56),
               (401.36,479.01),(398.61,466.53),(392.48,462.24)]),
        curve([(381.21,472.6),(384.11,469.36),(392.83,469.34),(397.81,474.78),
               (392.58,478.52),(387.8,474.21)]),
        curve([(400.1,520.16),(410.41,514.11),(420.34,520.49),(431.26,517.58),
               (429.86,531.91),(420.1,535.62),(412.1,540.06),(398.91,533.5)]),
        curve([(454.,544.),(460.,536.),(466.47,540.66),(466.,548.4),(456.,549.1)])
    ]
    cut=rect(366.36,343.,375.6,376.8)
    deck=clean(outer-union(holes)-dil(shell,-.3)-B[28]-B[21]-B[22]-cut)
    m.prism(deck,4.72,.83,'c0c3be',False,bottom=True)
    m.surface(deck,5.55,'plaza','e4e7ed')
    for ring in holes:
        # Keep railings on the solid side of each atrium. They remain physical
        # even if a browser has elected to defer the small rail uprights.
        m.prism(frame(ring.buffer(.254),.249)&deck,5.55,.168,'cecabb')
        path0=ring.buffer(.141).boundary
        coords=[path0.interpolate(k,normalized=True).coords[0] for k in seq(0.,1.,max(16,round(path0.length/1.34)))]
        for a,b in zip(coords,coords[1:]):
            if not deck.contains(Point(*at(a,b,.5))):continue
            m.box(*a,5.566,.066,.064,1.12,'ebe7da')
            for z in (5.99,6.29,6.627):m.beam(a,b,z,.057,.055,'e5e7db',.038)
    for a,b,d,v in edges(deck):
        if a[1]<370.58 and b[1]<371.4 and a[0]>377.21:
            m.box(*a,5.545,.061,.068,1.154,'ccccbe')
            for z in (5.97,6.32,6.616):m.beam(a,b,z,.058,.064,'e4e7dd',.024)
            m.beam(a,b,4.52,.286,.431,'ddcfad',.085)
    # Breaks between slabs, drainage channel at the edge of the gallery.
    for xx in [380.27,389.02,421.37,433.62]:
        patch=rect(xx-.18,349.,xx+.18,548.) & deck
        if not patch.is_empty:m.surface(patch,5.568,'plaza','adacaa')
    for sx in [381.18,391.47,402.89,413.88,424.58]:
        for yy in (375.58,396.84):
            if deck.buffer(-.64).contains(Point(sx,yy)):m.pole(sx,yy,.06,.41,4.76,'d5d3ca')
    # Sitting below the wavy upper edge is a paved motor court and a palm grid.
    court=rect(369.8,364.85,432.42,544.74)
    paved(court);reserve(court)
    reserve(rect(365.41,340.,376.2,379.4))
    m.surface(court,.176,'walk','ede8df')
    for xx,yy in [(389.23,379.21),(397.9,379.21),(406.54,379.21),(415.1,379.21),
                  (389.23,391.48),(397.9,391.48),(406.54,391.48),(415.1,391.48),
                  (389.23,401.32),(397.9,401.32),(406.54,401.32),(415.1,401.32),
                  (394.,428.08),(402.59,430.86),(415.,430.9),(406.2,464.),
                  (415.13,462.14),(424.36,460.16),(408.17,473.31),(420.66,476.76)]:
        if deck.buffer(.63).contains(Point(xx,yy)):continue
        m.prism(rect(xx-1.05,yy-1.03,xx+1.05,yy+1.03),.168,.124,'878373','8d934f')
        tree(xx,yy,'palm',1.114+.076*sin(xx+yy),.272)
    # Provide the open flight with a real landing rather than a coincident slab.
    return deck

def parked(sc,cars):
    for i,(x,y) in enumerate([(390.,384.62),(395.3,384.98),(405.5,385.1),(416.73,396.8),
                                (387.2,397.2),(410.67,397.23),(421.34,382.64),(412.67,474.92)]):
        sc.place(cars[[3,1,0,2,0,5,2,1][i]],'11 单车与停车','停车',x,y,.192,0 if i%2 else pi,.966)

def grilles(m,g,height,role):
    """Weathered roof zones and concrete grillage over the perimeter aisles."""
    x,y,X,Y=g.bounds
    h=height
    inset=dil(g,-1.43)
    m.poly(inset,h+.026,'918f87' if role=='lab' else 'aaa495','roof',7.86)
    border=frame(inset,.36)
    m.prism(border,h+.027,.241,'8d8c88','d3cec3')
    # No beam is extended across a light well.
    for sx in seq(x+1.,X-1.,round((X-x-2)/2.83)):
        for sy,sign1 in [(y,1.),(Y,-1.)]:
            reach=8.38 if role=='lab' else 7.41
            if not g.covers(LineString([(sx,sy+sign1*.6),(sx,sy+sign1*reach)])):continue
            m.box(sx,sy+sign1*reach*.5,h+.157,.234,reach+.264,.433,'aaa597')
    for a,b,d,n in edges(g):
        if d<6.65:continue
        if d>22.:
            m.beam(offset(a,n,-.226),offset(b,n,-.226),h+.138,.319,.64,'c5beb3')
            u=offset(a,n,-6.92);v=offset(b,n,-6.92)
            if g.covers(LineString([u,v])):m.beam(u,v,h+.186,.351,.407,'bbb7a8')
        for u in (.035,.969):
            px,py=offset(at(a,b,u),n,-.26)
            if g.contains(Point(px,py)):m.box(px,py,h-.018,.352,.312,.845,'c5bfb6')

def tower_courts(m,g,h):
    # Open, green stair flights in the north/south slots of each teaching court.
    for poly in parts(g):
        x,y,X,Y=poly.bounds
        if X-x<30 or Y-y<14:continue
        body=dil(poly,-.92)
        m.poly(body,h+.033,'beb3a2','roof',6.36)
        for a,b,d,n in edges(poly):
            if d<5.:continue
            m.beam(a,b,h+.024,.224,.308,'b2aa92')
            for t in seq(.042,.961,max(1,round(d/6.21))):
                p=at(a,b,t)
                a1=offset(p,n,-.562);b1=offset(p,n,-7.35)
                if d>12. and poly.contains(LineString([a1,b1])):
                    m.beam(a1,b1,h+.047,.131,.127,'a09a91')
