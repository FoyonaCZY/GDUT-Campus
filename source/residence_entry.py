"""Residence block entrances. Keep the rest of the pilotis permeable.

Bay positions use the unobstructed end of each long wing. Only the turns
at the West 2/3 threshold have a close walking-camera reference.
"""
from frontage import *

def choose(district,idx,g):
    x,y,X,Y=g.bounds
    west=district=='西区'
    if west and idx==3:return (-568.31,-522.12,SOUTH,5.25)
    if west and idx==2:return (-567.61,-484.21,NORTH,5.61)
    if west and idx==1:return (-512.15,-437.93,NORTH,6.15)
    if not west and idx==1:return (343.45,-328.91,SOUTH,6.21)
    # Position just inside the south apron. A small bay near an end is
    # preferable to a solid frontage across a planted courtyard.
    x0=x+10.4 if idx%2==1 else X-10.4
    if district=='东区' and idx in (9,10,11):x0=118.37
    if west and idx==7:x0=-693.31
    choices=[x0,x+12.16,X-12.16,x+7.1,X-7.1,(x+X)*.5]
    for t in choices:
        if g.covers(rect(t-2.83,Y-5.08,t+2.83,Y-.486)):
            return (t,Y-3.32,SOUTH,5.91)
    a,b,d,v=max((q for q in edges(g) if q[3][1]>.75),key=lambda q:q[2])
    return ((a[0]+b[0])*.5,max(a[1],b[1])-2.91,SOUTH,min(d-.27,5.51))

def lobby(f,width,tone,number,district,idx,gate):
    w=width/2
    # Most lower levels are covered; do not put a freestanding roof across
    # a whole courtyard. The dark return terminates only this one bay.
    f.slab(0,.643,.056,width+.363,2.872,'d7d4c4')
    f.block(0,-.486,.057,width,.627,2.61,'646862',True)
    f.poster(0,-.161,.115,width-.221,2.31,'glazing','759490',.58)
    for k in (-1,1):
        u=k*(w-.256)
        f.block(u,.089,.034,.411,.74,2.697,'d5d2be',True)
        f.poster(u,.467,.19,.395,2.384,'entry_plaster','f9f8ef',.167)
        f.block(u,.163,.049,.43,.694,.167,'9d988b')
        f.block(u,.303,2.541,.521,.523,.186,tint(tone,.76))
        f.block(k*(w-1.),-.017,.157,1.072,.189,.733,'6a7472',True)
        for j in range(4):
            f.block(k*(w-.581-j*.246),.088,.795,.033,.081,1.471,'85928e')
        f.block(k*(w-1.),.091,1.966,1.169,.086,.059,'727c78')
    f.door(0.,.162,.061,2.164,2.061,False,'71827a')
    canopy=3.842 if not gate else 4.227
    if district=='西区' and idx in (1,2,3):canopy=5.853
    f.canopy(0.,canopy*.5,2.167,width+.126,canopy,'c6cab5',False)
    f.block(0,canopy,2.235,width+.264,.214,.528,tone,True)
    f.block(0,canopy,2.749,width+.307,.226,.081,'aeb4a3')
    f.glow(0.,canopy+.106,2.248,width-.161,.039,.023,False)
    for side in [-1,1]:
        u=side*(w-.134)
        f.block(u,canopy-.16,.056,.176,.193,2.214,'9c9c90',True)
        f.block(u,canopy-.16,.051,.207,.234,.295,'636e69')
        if idx%2:
            for j in range(8):
                f.block(u,canopy-.32-j*.286,.063,.032,.036,2.1,'838f89')
            for z in (.173,.427,1.869,2.047):f.block(u,canopy-1.23,z,.057,2.36,.041,'879896')
        if side==1 and idx%2==0:
            f.grille(u+.32,canopy-.114,.252,.59,1.594,'9dafaa',True)
    if gate:f.info(-w+.398,canopy+.056,.776,.694,.977,'445a71')
    if idx in (1,4,8,12,16):
        from canopy import paint
        paint()
        f.planter(w+.572,canopy+.176,.057,.84)
    key=('w' if district=='西区' else 'e')+str(idx)
    sign(f.d,key,number,*f.p(0.,canopy+.122),f.h+2.306,min(1.69,.411*len(number)),.395,(-f.r[0],-f.r[1]),'f3efe0')
    f.info(-w+.76,.494,.981,.54,.791,'336184')
    f.info(w-.698,.528,1.208,.416,.571,'7e4136')
    f.block(.0,1.469,.062,2.263,.654,.025,'666e6b')
    for side in (-1,1):
        u=side*(w+.623)
        if gate:
            f.block(u,.362,.116,.981,.096,1.636,'697475',True)
            f.info(u,.429,.312,.916,1.344,tone)
        elif side==1:
            f.grille(u,.1,.003,.956,2.66,'929d92',True)
    if gate:
        for side in (-1,1):
            u=(w-.183)*side
            for j in range(3):
                f.block(u,.344+j*.537,.09,.068,.079,2.027,'aea684')
            for h in (.278,1.836,2.047):f.block(u,.835,h,.074,1.435,.046,'b3b3a7')
        # Number notices and a low stainless bulletin case on the inside wall.
        f.block(-w-.652,.576,1.517,.927,.032,.074,'e4bd69')
    else:
        for sy in (.51,.741,1.41,1.624):
            f.block(w-.881,.572,sy,.632,.045,.028,'a6b1ac')

def residence(sc,district,idx,g):
    # West 3 has a continuous tiled passage to the courtyard stairs.
    if district=='西区' and idx==3:return
    prepare()
    x,y,side,width=choose(district,idx,g)
    name=district+str(idx)+'栋'
    warm=(idx in (1,2,3,9,10,11)) if district=='东区' else idx in (5,6,7,8,9)
    color='8c5147' if warm else ('48756d' if district=='西区' else '557182')
    m=Mesh('05 生活'+district,name+' · 入口')
    d=Mesh(TRIM_LAYER,name+' · 门廊五金')
    f=Front(m,d,x,y,side,.177 if district=='西区' and idx==3 else .147)
    lobby(f,width,color,district[0]+' '+str(idx),district,idx,idx%3==0)
    v=6.3 if district=='西区' and idx in (2,3) else 7.134
    tile=Polygon([f.p(u,j)for u,j in [(-1.48,1.29),(1.48,1.29),(1.48,v),(-1.48,v)]])
    paved(tile);reserve(tile.buffer(.416))
    for s in (-1,1):
        f.block(s*1.371,3.626,.037,.052,4.711,.014,'c0a45e' if district=='西区' else 'b2b3a3')
    sc.finish(m);sc.finish(d)

def apartments(sc,name,bid,g):
    prepare()
    long=max((p for p in edges(g) if p[3][1]>.64),key=lambda q:q[2],default=None)
    if not long or long[2]<4.26:return
    a,b,wide,v=long
    x,y=offset(at(a,b,.53),v,-1.373)
    m=Mesh('06 公寓','入口 · '+name)
    d=Mesh(TRIM_LAYER,'门厅 · '+name)
    f=Front(m,d,x,y,(v[1],-v[0]),.155)
    f.slab(0,.766,.113,5.87,3.27,'c7c6b9')
    f.block(0,-.229,.11,5.54,.433,2.476,'68716d',True)
    f.poster(0.,.002,.201,5.113,2.127,'glazing','bad6df',.571)
    f.door(0,.129,.11,2.324,2.155,False,'826548')
    for u in (-2.341,2.341):
        f.block(u,.464,.09,.551,1.334,2.574,'bcb5a2',True)
        f.block(u,.62,.106,.587,1.09,.361,'767363')
    f.canopy(0,1.027,2.364,5.71,2.38,'aba996',True)
    f.lintel(0,2.203,2.46,5.704,.462,'625e58',name,'e6d29e',.316)
    f.info(1.674,.148,1.041,.626,.744)
    sc.finish(m);sc.finish(d)
