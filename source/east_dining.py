"""South dining entrance, distinct from the double-height southwest corner."""
from architecture import *
from textures import materials,folder,font
from PIL import Image,ImageDraw

CENTRE=208.48
RUSSET='af4639'
BAND='d66953'
RAIL='7ab9a1'
WALL=-516.05
LINE=-512.71

def wrap(m,x,y,i):
    # Wrapped lettering is redrawn on the cylinder. Use a coloured contour
    # motif rather than a crop of the photograph or the university seal.
    key='east_pier'+str(i)
    text=['与广东崛起共成长','为广东发展作贡献'][i]
    materials[key]={'name':'东一门柱'+str(i+1),'tex':key+'.jpg','rough':.62}
    w,h=1024,768
    image=Image.new('RGB',(w,h),'#f2f2f3')
    d=ImageDraw.Draw(image)
    for k,c in enumerate(['#a1d8ef','#5884c4','#91418d','#ce4374','#fe9b36','#ffcd3d','#3273aa','#374a91']):
        curve=[(u,h*.736+17*k+sin(u*.017+k*.4)*26.+18*cos(u*.034+.84*k)+4*cos(u*.0512))for u in range(0,w+2,2)]
        d.polygon(curve+[(w,h),(0,h)],fill=c)
        d.line(curve,fill='#ffffff',width=2)
    ft=font(53)
    for j,ch in enumerate(text):
        d.text((462,86+j*61),ch,fill='#bc3039',font=ft,anchor='mm')
    for j in range(6):
        d.line((540,65+j*6,611-j*6,65+j*6),fill='#a39984',width=2)
    image.save(folder/(key+'.jpg'),quality=92)
    def pt(a,z):
        return (x+.484*cos(a),y+.484*sin(a),z)
    for k in range(32):
        a=-pi*.5+2*pi*k/32;b=a+pi/16
        m.tile([pt(a,1.509),pt(b,1.509),pt(b,4.02),pt(a,4.02)],'ffffff',key,-1/32,1,1.-k/32,0.)

def seating(m,x,y):
    from sections import sweep,tube,elbow_path
    # The pan, waterfall edge and back are one bent sheet across each seat.
    shape=[(.251,.991),(.249,1.035),(.205,1.062),(.045,1.023),(-.063,1.014),
           (-.134,1.051),(-.189,1.148),(-.23,1.398),(-.263,1.452),(-.293,1.456),
           (-.311,1.42),(-.258,1.116),(-.217,1.018),(-.139,.973),(.131,.967)]
    for i in range(5):
        u=x+i*.632
        sweep(m,[(u-.268,y+d,h) for d,h in shape],(.536,0.,0.),'ce5627')
        for s in (-1,1):
            for d in (.039,.212):
                m.pole(u+s*.203,y+d,.946,.014,.054,'676960',6)
        if i%2==0:
            pts=[(u-.281,y-.235,1.252),(u-.281,y-.14,1.162),
                 (u-.281,y+.193,1.162),(u-.281,y+.193,.948)]
            tube(m,elbow_path(pts,.036,3),.014,'777774',n=7)
    for u in [x+.282,x+2.247]:
        m.box(u,y,.601,.107,.125,.344,'c6c2ba')
        m.box(u,y,.593,.154,.463,.054,'e3e1d6')
    m.box(x+1.265,y,.901,3.009,.16,.096,'776c60')

def entrance(m):
    x=CENTRE
    opening=rect(178.02,-516.048,226.095,-511.89)
    left=178.021;right=226.094;middle=(left+right)/2
    apron=rect(177.93,-517.47,233.12,-509.17)
    reserve(apron)
    paved(apron)
    m.prism(opening,.095,.518,'b6ad9f','e1d2b7',bottom=True)
    for i in range(3):
        y=-510.98-i*.376
        m.box(middle,y,.068,right-left,.389,.231+i*.155,'b9b4a6','d4cbbb')
        m.box(middle,y+.166,.28+i*.155,right-left,.047,.022,'aea799')
    m.box(middle,-510.52,.148,right-left,.266,.041,'676664')
    for u in seq(179.,225.84,46):
        for k in range(5):m.box(u+(k-2)*.067,-510.49,.19,.036,.201,.008,'302f2a')
    for z in (4.994,10.524):
        for sx in seq(178.26,232.04,9):
            m.box(sx,-514.399,z-.351,.411,4.47,.411,'d9cfb9')
            m.box(sx+.53,-514.76,z-.154,.123,.221,.126,'fff9e1')
        for dz in (.184,.475,.756,1.069):
            m.box(205.23,LINE+.51,z+.521+dz,54.48,.078,.081,RAIL if z<7 else '737c79')
        for xx in seq(178.34,232.11,19):
            m.box(xx,LINE+.51,z+.497,.078,.072,1.164,RAIL if z<7 else '737c79')
    for i in range(-4,4):
        # The last street pier bears on the lower porch, not on the
        # left-hand nosings of the higher access stair.
        xx=225.481 if i==2 else x+3.71+7.42*i
        m.pole(xx,LINE,.535,.461,4.512,RUSSET,24)
        m.pole(xx,LINE,.605,.479,.095,'944139',24)
        m.pole(xx,LINE,5.49,.393,4.824,'be6b4e',20)
        m.pole(xx,LINE,9.79,.412,.317,'bd6b49',24,.648)
        m.pole(xx,LINE,10.064,.634,.424,'a65944',24)
        for k in range(28):
            t=k*2*pi/28
            m.pole(xx+.624*cos(t),LINE+.624*sin(t),10.094,.022,.382,'b5684a',5)
        if i in (-1,0):wrap(m,xx,LINE,0 if i==-1 else 1)
        elif xx<225.4:
            m.box(xx,WALL+.012,.54,.54,.48,4.53,RUSSET)
    # The open recess, glass leaves and transoms are fitted by the south wing.
    for sx in (x-4.06,x+4.06):
        m.box(sx,WALL+.147,.614,.397,.612,4.446,'933326')
        m.box(sx,WALL+.491,1.637,.296,.052,.57,'d2c3a7')
    # Preserve the small ceramic fascia above the clear door opening.
    m.box(x,WALL+.36,3.44,7.64,.165,1.14,'dfddce')
    sign(m,'eastgate','广工东一食堂',x,WALL+.453,3.72,3.176,.535,(-1,0),'ae3e35')
    # Continuous entrance soffit and fascia, with real wood battens.
    m.box(x,-513.46,4.646,9.768,5.25,.364,'795439')
    m.box(x,-510.85,4.594,9.798,.25,1.072,'94745b')
    for xx in seq(x-4.834,x+4.834,91):
        m.box(xx,-513.498,4.498,.067,5.458,.18,'d3ab73')
        m.box(xx,-510.761,4.54,.064,.138,1.076,'c29d72')
    for z in (4.505,5.636):m.box(x,-510.67,z,9.84,.174,.083,'b0916e')
    for dy,c in [(0.,'812629'),(.088,'dc3a40')]:
        sign(m,'eastonefront','广工东一(1)楼食堂',x,-510.599+dy,4.588,7.26,.986,(-1,0),c)
    seating(m,x-8.63,WALL+1.14)
    seating(m,x+5.99,WALL+1.14)
    seating(m,x+11.79,WALL+1.14)
    # Folded metal vent around the roof edge. The seams catch direct sun.
    xx=x+11.31
    m.box(xx,-512.34,9.771,.726,2.003,.61,'929b9d')
    m.box(xx,-511.59,10.226,.726,.64,2.25,'b3babc')
    m.box(xx,-513.04,12.179,.731,3.53,.631,'b7c0c1')
    for z in (10.256,11.208,12.162):m.box(xx,-511.59,z,.744,.668,.043,'6e7778')
    for y in (-512.11,-513.38,-514.18):m.box(xx,y,12.153,.752,.044,.669,'839396')
