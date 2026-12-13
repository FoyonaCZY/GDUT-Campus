"""Library public atrium, entrance and visible circulation.

The seven levels, white gallery edges, skylight and dark switchback stairs
follow the library sequence. Room boundaries and furniture remain indicative.
No private rooms or photographs are embedded in the model.
"""
from architecture import *
from entrances import slim_stair
from textures import materials

LEVELS=(.17,5.55,11.85,16.65,21.45,26.25,31.05)
IRON='343d48'
GLAZE='576068'
LIGHT='e5e3db'

def fittings():
    materials['diffuser']={'name':'图书馆采光顶','metal':0.,'rough':.38}
    materials['liner']={'name':'馆内灯带','metal':0.,'rough':.36}
    materials['archlight']={'name':'门厅暖光','metal':0.,'rough':.4}

def guard(m,a,b,z):
    rail(m,a,b,z,1.063,IRON,True)
    for h in (.367,.719):m.beam(a,b,z+h,.05,.052,'343841')

def public_hall(m,x,y,atrium):
    fittings()
    # Glass laylight backed by a diffuse luminous surface on the interior.
    m.poly(dil(atrium,.018),34.931,'fafcf8','diffuser',flip=True)
    for sx in seq(x-12,x+12,10):m.box(sx,y,34.548,.158,22.061,.38,'939995')
    for sy in seq(y-11,y+11,9):m.box(x,sy,34.555,24.116,.197,.361,'a5a8a4')
    m.wall((x-12.,y-11.),(x+12.,y-11.),34.93,.98,'c7ccc8')
    m.wall((x+12.,y+11.),(x-12.,y+11.),34.93,.98,'c7ccc8')
    for j,z in enumerate(LEVELS):
        h=(LEVELS[j+1] if j+1<len(LEVELS) else 35.53)-z
        if j not in (0,1,2):
            m.prism(rect(x-35.52,y-35.52,x+35.52,y+35.52)-atrium,z-.411,.411,'dadbd7','bdc0bf',bottom=True)
        # Edge of the carpet, thin shadow band, continuous rail and corner piers.
        floor=rect(x-17.89,y-16.53,x+17.89,y+16.53)
        if j==1:floor=floor|rect(x+16.,y-6.,x+33.64,y+6.)
        flooring=floor-atrium if j else floor
        m.surface(flooring,z+.013,'walk','acb2be')
        for sx in (x-16.91,x+16.91):
            for sy in seq(y-15.9,y+15.9,4):
                if j==1 and sx>x and abs(sy-y)<.32:continue
                m.box(sx,sy,z,.449,.484,h,'e5e6df')
        for side in (-1,1):
            # Keep the opening into the entrance hall free of walls and posts.
            door=side==1 and j==1
            u=x+side*17.98
            spans=[(-16.41,-5.88),(5.88,16.41)] if door else [(-16.41,16.41)]
            for lo,hi in spans:
                sy=y+(lo+hi)*.5
                m.box(u,sy,z,.212,hi-lo,h,'bdc2c3')
                a,b=(u-.14*side,y+lo),(u-.14*side,y+hi)
                if side==1:a,b=b,a
                m.wall(a,b,z+.323,min(3.04,h-.672),'839b9f','glazing',(hi-lo)/15,.52)
                for q in seq(lo,hi,max(1,round((hi-lo)/1.99))):
                    m.box(u-.157*side,y+q,z+.11,.087,.059,min(3.22,h-.46),'697574')
            v=y+side*16.43
            m.box(x,v,z,36.15,.237,h,'caccbf')
            m.box(x,v-.179*side,z+.22,34.9,.18,2.766,'536269')
            for sx in seq(x-16.94,x+16.94,15):
                m.box(sx,v-.316*side,z+.221,.085,.052,2.74,'b0b4ac')
            m.box(x,v-.189*side,z+2.34,35.,.248,.067,'b5bab5')
            if j:
                # Balconies look into a real, roof-lit void.
                u=x+12.*side
                m.box(u,y,z-.57,.325,22.22,.604,'efefe7')
                m.box(u,y,z-.57,.358,22.18,.065,'6e797b')
                guard(m,(u,y-5.71),(u,y+5.71),z+.017)
                guard(m,(x-6.318,y+11.*side),(x+6.318,y+11.*side),z+.017)
                m.box(x,y+11.*side,z-.57,23.95,.312,.596,'e4e4dd')
            m.box(x+13.17*side,y,z+.033,.182,21.983,.01,'a57372')
            under=z+h-.55
            for sx in seq(x-14.97,x+14.97,6):
                m.box(sx,y+13.29*side,under,2.46,.107,.067,'e8f3f1',mat='liner')
                m.box(x+14.99*side,y+(sx-x)*.74,under,.096,1.943,.066,'ecf1f5',mat='liner')
            if not j:continue
            for end in (-1,1):
                u=x+9.17*end
                v=y+8.412*side
                m.box(u,v,z-.343,5.73,5.16,.355,IRON,'c5c5c3')
                guard(m,(u-2.84,y+5.848*side),(u+2.84,y+5.848*side),z+.018)
            direction=1 if (j%2==0)==(side<0.) else -1
            low=LEVELS[j-1]
            v=y+side*(9.687 if j%2==0 else 7.151)
            slim_stair(m,(x-6.345*direction,v),(x+6.345*direction,v),2.304,low+.013,z+.013,IRON,'353d45')
    # The photographed couches face into the light well.
    for j in [1,2]:
        for side in (-1,1):
            for group in range(2):
                sx=x+14.16*side
                sy=y+(5.61 if group==0 else -5.61)
                z=LEVELS[j]+.018
                for k in range(-2,3):
                    tone=['e58639','a2c047','363942','d96a30','b6cf61'][(k+group+j)%5]
                    u=sx+(0 if side==1 else -.39)
                    v=sy+k*.942
                    m.box(u,v,z,.884,.926,.133,'4d4a42')
                    m.box(u,v,z+.13,.966,.926,.331,tone)
                    if k!=0:m.box(u-.347*side,v,z+.435,.256,.922,.422,tint(tone,.878))
    entrance(m,x,y)

def entrance(m,x,y):
    # Keep the centre line from the stairs to the balcony unconstrained.
    for side in [-1,1]:
        sy=y+side*5.94
        m.box(x+25.508,sy,5.56,15.26,.19,6.017,'d8d3c5')
        for i in range(6):
            m.box(x+19.14+2.55*i,sy-.108*side,6.25,2.517,.068,3.28,'b7a58e' if side==1 else '53717d')
        for k in range(12):
            m.box(x+18.508+1.273*k,y+side*2.882,10.55,.174,5.811,.211,'d1cbbd')
            m.box(x+18.508+1.273*k,y+side*2.882,10.493,.061,3.964,.056,'f6e4b6',mat='archlight')
    sx=x+25.53;sy=y+3.885;z=5.579
    # Long counter, recessed monitor stands and an angled return on each side.
    m.box(sx,sy,z,8.52,.716,1.023,'b68e62','ebddbc')
    m.box(sx,sy-.383,z+.826,8.721,.112,.061,'e6bc81',mat='archlight')
    m.box(sx,sy+.557,z+3.421,10.21,2.189,.33,'cda77b')
    m.box(sx,sy-.576,z+3.431,10.31,.073,.155,'ffe093',mat='archlight')
    for s in (-1,1):
        for v in [sy-.44,sy+1.067]:
            m.rod((sx+s*5.012,v,z+3.511),(sx+s*5.738,v,z+.072),.131,'b7a17e',7)
        m.rod((sx+s*5.012,sy-.57,z+3.463),(sx+s*5.738,sy-.57,z+.058),.067,'f0c277',7)
    for u in (sx-2.95,sx,sx+2.67):
        m.box(u,sy,z+.99,.089,.124,.428,'34333a')
        m.box(u,sy,z+1.193,.617,.068,.347,'252b2d')
        m.box(u,sy-.041,z+1.211,.562,.033,.293,'587a89')
    m.box(sx,y+5.638,z+.365,10.387,.17,2.86,'d0aa72')
    sign(m,'desk','总服务台',sx,y+5.49,z+1.901,3.23,.697,(1,0),'573a29')
    sign(m,'deskEn','General Service Counter',sx,y+5.478,z+1.618,3.41,.241,(1,0),'624735')
    for i in range(2):m.box(sx-1+i*2.,y-5.787,6.891,1.347,.178,.683,'55748c')
    for sx in (x+19.74,x+32.44):
        m.box(sx,y-4.945,z,.99,.872,.735,'bebeaf','857763')
        for j in range(8):
            a=j*pi/4
            m.rod((sx,y-4.94,z+.641),(sx+.52*cos(a),y-4.94+.61*sin(a),z+1.59+.127*cos(3*a)),.075,'5d8249',6,.037)


def lighting():
    # Visible luminaires above the desk and the two return galleries. Shared
    # by all clients, sorted by actual distance at runtime on lighter clients.
    rows=[(249.8,8.34,143.41),(244.8,8.27,145.91),(240.6,8.76,141.8),
          (253.8,8.46,142.39),(257.4,8.42,142.4)]
    for z in LEVELS:
        for x in (205.48,233.48):
            for y in (136.62,147.92):rows.append((x,round(z+2.9,3),y))
        for y in (132.61,152.16):rows.append((219.49,round(z+3.417,3),y))
    return rows
