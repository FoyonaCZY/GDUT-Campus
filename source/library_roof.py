"""Roof and window structure visible on the approach from the south."""
from architecture import *
from textures import materials,folder
from PIL import Image,ImageDraw

def panes():
    # Two facade bays, one storey. Store an independent, dark-at-rest light map.
    # All windows are drawn, not cut out of the recording.
    file='stacklights.jpg'
    materials['screen'].update(light=file,finish='screen',metal=1.,rough=.972,normal=.483)
    materials['reading']={**materials['glazing'],'name':'图书馆内窗','light':file}
    canvas=Image.new('RGB',(1024,512),'#03070b')
    d=ImageDraw.Draw(canvas)
    rng=random.Random(273)
    for i in range(12):
        x=round(i*1024/12)+3;w=79
        intensity=.36 if i in (0,7,11) else rng.uniform(.73,1.04)
        for j in range(4):
            y=167+j*59
            base=['838b83','b2baba','d1dcd4','848c85'][j]
            d.rectangle((x,y,x+w,y+53),fill=tint(base,intensity))
            if j in [0,1]:
                c=tint('f6fff4',min(1.,intensity*1.3))
                d.rectangle((x+4,y+18,x+w-5,y+25),fill=c)
                d.line((x+9,y+29,x+w-25,y+33),fill=tint('dae1df',intensity),width=3)
            elif j==3:
                for column in range(rng.randint(2,5)):
                    u=rng.randrange(x,x+w-9)
                    d.rectangle((u,y+rng.randint(8,38),u+rng.randint(4,14),y+54),fill='#484340')
        for v in range(175,405,13):d.line((x,v,x+w,v),fill='#414648',width=3)
        d.rectangle((x+39,168,x+42,401),fill='#19222c')
    canvas.save(folder/file,quality=90,subsampling=0)

def roof(m,cx,cy):
    # Gridded laylight in the middle below the mechanical shafts and terrace.
    m.poly(rect(cx-12.17,cy-11.16,cx+12.17,cy+11.16),34.99,'657582','glass')
    m.prism(frame(rect(cx-12.68,cy-11.87,cx+12.68,cy+11.87),.56),34.89,1.09,'9c9d9a','dcdad3')
    for dx in seq(-12.,12.,10):m.box(cx+dx,cy,35.02,.193,22.7,.356,'a09b95')
    for dy in seq(-11.14,11.14,9):m.box(cx,cy+dy,35.051,24.31,.194,.286,'a7a59c')
    for x in (cx-12.32,cx+12.32):
        for y in (cy-11.45,cy+11.44):m.box(x,y,34.98,.461,.48,1.04,'ceccbe')
    colors=['f28d35','408d61','529fc4','b0adb0','e99537','629ece','4ca24b','cecbc9','df7d3a']
    walls=[(cx+39.8,cy-39.7),(cx+39.8,cy+39.7),(cx-39.8,cy+39.7),(cx-39.8,cy-39.7)]
    for j,(a,b) in enumerate(zip(walls,walls[1:]+walls[:1])):
        n=perp(a,b)
        for i,u in enumerate([8.25,16.5,24.75,33.,47.,55.25,63.5,71.75]):
            p=at(a,b,u/80.)
            tone=colors[(i+j*3)%len(colors)]
            for v,t in [(0.,2.72),(3.78,6.51)]:
                m.beam(offset(p,n,-v),offset(p,n,-t),35.87,.199,2.54,tone)
            m.beam(offset(p,n,-2.72),offset(p,n,-3.791),38.01,.201,.398,tone)
            m.beam(offset(p,n,-.02),offset(p,n,-6.51),38.40,.234,.084,'d8d6c9')
    for dx,dy,c in [(-17,-17,'e1a34b'),(17,-17,'619dcc'),(-17,17,'5ca563'),(17,17,'e77b3e')]:
        u,v=cx+dx,cy+dy
        m.box(u,v,35.85,9.67,9.67,3.41,c,'d6d1c4')
        for r in [-1,1]:
            for g in (-2.87,-.81,2.42):
                m.box(u+g,v+4.848*r,35.91,.91,.046,2.01,'414646')
        m.box(u,v,39.27,10,10,.36,'f3f1e8','898681')
        for a,b,_,n in edges(rect(u-5,v-5,u+5,v+5)):
            m.wall(a,b,37.53,2.04,'e6e9ea','copper',1,.5)
            rail(m,a,b,39.67,.77,white)
    # Four-cell wide shading lattice framing the internal courts.
    for sign1 in (-1,1):
        x=cx+sign1*26.79;y=cy+sign1*26.84
        for dx in seq(-4.24,4.24,4):
            m.box(x+dx,cy,36.76,.295,62.25,.57,'a4a298')
            m.box(cx,y+dx,36.76,45.11,.301,.56,'aca9a2')
        for dy in seq(-31.,31.,29):
            m.box(x,cy+dy,36.63,8.76,.305,.69,'aba89e')
        for dx in seq(-22.29,22.29,21):
            m.box(cx+dx,y,36.66,.322,8.61,.67,'aaa59c')
        for ty in (-19.85,0.,19.85):
            for t in (-4.06,4.06):m.box(x+t,cy+ty,35.87,.42,.42,.99,'afa99d')
        m.box(cx+sign1*11.34,cy-15.42,35.85,5.73,4.94,2.98,'b2b099','cacbc3')
    m.box(cx,cy-18.21,36.28,19.19,5.344,.46,'b0ada5','9e9b90')
    for t in seq(-4.5,4.5,6):m.box(cx+t,cy-14.43,36.71,.234,4.63,.311,'ccc6bd')
    for t in seq(-16.7,-12.1,3):m.box(cx,cy+t,36.72,9.3,.238,.334,'c7c3b9')
