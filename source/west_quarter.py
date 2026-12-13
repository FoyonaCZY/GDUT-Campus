"""West residence court, from a street-level walking survey.

Entrance facing west: the dining hall is on the left, shops on the right.
The northward walk crosses under the covered link before the east turn.
All finishes are generated. No image or personal data from the survey is embedded.
"""
from architecture import *
from textures import folder,materials
from PIL import Image,ImageDraw

green='45766a'
NORTH=-581.35

def finishes():
    if 'west_shop' in materials:return
    for key,title,rough in [('west_strip','西区廊灯',.32),('west_amber','西区暖光',.39),
                            ('west_lamp','庭院灯罩',.36),('west_wet','湿润石板',.29)]:
        materials[key]=dict(name=title,rough=rough,metal=.16 if key=='west_wet' else 0)
    for k in ('shop','canteen','brick','tile','stucco','louvre'):
        n=1024 if k not in ('tile','louvre') else 512
        h=512 if k!='stucco' else 256
        im=Image.new('RGB',(n,h),'#d3cebb')
        d=ImageDraw.Draw(im)
        rng=random.Random(43289+len(k))
        if k in ('shop','canteen'):
            im.paste('#92846b' if k=='shop' else '#aeaea4',(0,0,n,h))
            # Lit windows, deep ceiling and alternating opaque panels.
            for i in range(8):
                x=128*i
                d.rectangle((x,7,x+126,110),'#cbc9ad')
                d.rectangle((x,110,x+126,h),'#a99678' if k=='shop' else '#d9d6ba')
                d.polygon([(x,0),(x+126,0),(x+97,83),(x+18,83)],'#c9c3a2')
                d.rectangle((x+17,32,x+110,41),'#ffffdf')
                if k=='shop':
                    d.rectangle((x+8,130,x+124,394),'#8a7b68')
                    for j in range(4):
                        y=138+j*63
                        for t in range(7):
                            clr=rng.choice(['#965950','#aec1bf','#caa747','#eee8bf','#ce8056','#445c67','#69887e'])
                            d.rectangle((x+10+t*16,y+rng.randrange(16),x+24+t*16,y+47),clr)
                            d.rectangle((x+11+t*16,y+24,x+21+t*16,y+29),'#c8bca5')
                        d.rectangle((x+6,y+46,x+127,y+53),'#e9e6c8')
                else:
                    for dx in range(0,128,16):d.rectangle((x+dx,150,x+dx+5,467),'#cec7ac')
                    d.rectangle((x,180,x+126,193),'#e5e1cb')
                    d.rectangle((x,337,x+126,350),'#eee8d2')
                d.rectangle((x,417,x+127,510),'#c8ba97' if k=='shop' else '#ada990')
                d.rectangle((x,441,x+127,446),'#ecdcbd')
                d.rectangle((x+3,0,x+6,510),'#8b927d')
        elif k=='louvre':
            im.paste('#344e4c',(0,0,n,h))
            for y in range(0,512,22):
                d.rectangle((0,y+7,n,y+16),'#b5c0af')
                d.rectangle((0,y+7,n,y+9),'#e8e4da')
            for x in range(0,512,128):d.rectangle((x,0,x+5,512),'#46554e')
        elif k in ('brick','tile'):
            im.paste('#77766b' if k=='brick' else '#797c7a',(0,0,n,h))
            w=64 if k=='tile' else 128
            for row,y in enumerate(range(0,h,64)):
                for x in range(-w,n,w):
                    u=x+(row%2)*w//2 if k=='brick' else x
                    col=bytes.fromhex('b68c79' if k=='brick' else 'd3d1bd')
                    tone=rng.randint(-14,12)
                    d.rectangle((u+2,y+2,u+w-2,y+62),tuple(v+tone for v in col))
                    d.line((u+1,y+1,u+w-1,y+1),'#e4dcd0',2)
        else:
            im.paste('#d7cbb1',(0,0,n,h))
            for j in range(320):
                x=rng.randrange(n);v=rng.randrange(156,207)
                d.line((x,0,x+rng.randrange(-2,2),rng.randrange(15,h-9)),(v,v-2,v-14),rng.randint(1,4))
            for x in range(0,1024,256):d.rectangle((x,0,x+1,h),'#a8a496')
            d.rectangle((0,h-11,n,h),'#8a8679')
        arr=np.float32(im)
        a=np.random.default_rng(len(k)*496).normal(0.,4.,(h,n,1))
        im=Image.fromarray(np.clip(arr+a,0,255).astype('u1'))
        file='west_'+k+'.jpg'
        im.save(folder/file,quality=88,subsampling=0)
        name={'shop':'西区橱窗','canteen':'西三落地窗','tile':'架空层小方砖','brick':'西苑红砖','stucco':'西区水刷石','louvre':'西区百叶窗'}[k]
        materials['west_'+k]=dict(name=name,tex=file,rough=.27 if k in ('canteen','shop') else .85)

def luminous(m,x,y,z,w,d,h,kind='west_strip',tone='e3eee8'):
    m.box(x,y,z,w,d,h,tone,mat=kind)

def fascia(m,origin,width,title,accent='485456'):
    x,y=origin
    m.box(x,y,2.5,width,.24,.698,accent)
    sign(m,'svc_'+str(abs(round(x*10))),title,x,y+.154,2.613,min(width-.3,len(title)*.54),.51,(-1,0),'fcf5df')
    luminous(m,x,y+.145,2.514,width-.22,.05,.043,'west_amber','ffdaa1')

def storefronts(m):
    # Ground-floor openings line the south elevation of West 1.
    y=-418.66
    spans=[(-570.65,-559.5,'生活服务'),(-559.25,-550.7,'图文服务'),
           (-550.45,-539.4,'营业厅'),(-539.1,-525.85,'社区服务'),
           (-525.6,-513.4,'便利店'),(-513.2,-504.7,'快递服务'),(-504.45,-493.,'生活服务')]
    for k,(x,X,t) in enumerate(spans):
        cx=(x+X)*.5;w=X-x
        m.box(cx,y-.32,.118,w,.46,3.04,'746959')
        m.wall((X,y),(x,y),.36,2.24,'ffffff','west_shop',w/8,1,k*.25,0.)
        m.box(cx,y+.05,.13,w,.225,.26,'524d48')
        m.box(cx,y+.03,2.29,w,.105,.133,'a4907e')
        for u in seq(x+.1,X-.1,round(w/1.33)):
            m.box(u,y+.085,.36,.066,.095,2.09,'605957')
        for u in [x+.05,X-.05]:
            m.box(u,y+.099,.12,.22,.246,2.93,'b6aa97')
        if k==3:
            m.box(cx,y+.157,.31,w-.64,.19,2.27,'aa4c44')
            m.box(cx,y+.251,.46,6.34,.15,1.87,'e5e2d4')
            m.box(cx,y+.332,.51,6.12,.05,1.78,'ca5548')
            for sx in (x+.56,X-.56):
                m.box(sx,y+.24,.19,.27,.24,2.31,'b48265')
                luminous(m,sx,y+.368,.29,.04,.044,1.92,'west_amber')
        fascia(m,(cx,y+.264),w,t,'653538' if k==3 else '454746')
        door=cx+.56
        m.box(door,y+.325,.16,2.31,.092,2.16,'465559')
        for n in (-1,1):
            m.box(door+n*.569,y+.391,.257,1.058,.066,1.93,'978874')
            m.box(door+n*.137,y+.481,.751,.046,.059,1.011,'d7ddda')
            luminous(m,door+n*.58,y+.431,1.78,.98,.048,.106,'west_amber')
            luminous(m,cx+n*w*.28,y+.37,2.39,2.25,.26,.079,'west_amber','fcdda3')
        # Security grilles above the light boxes, retracted in the evening.
        for z in (2.27,2.36):m.box(cx,y+.189,z,w-.2,.16,.035,'b7aba0')
        m.box(cx,y+.49,.106,w,.95,.095,'ada48e')
    # Recessed windows and green gallery balustrades of the upper floors.
    for j in range(1,7):
        z=j*3.26
        m.wall((-493.,-419.11),(-571.,-419.11),z-.425,.47,'e5ddc1','west_stucco',12,1)
        for k in range(4):
            m.box(-532.,-419.02,z+.191+.252*k,78.1,.079,.112,green)
        for sx in seq(-569.4,-495.1,18):
            m.wall((sx+.65,-420.31),(sx-.65,-420.31),z+.52,1.93,'c3d2c5','west_louvre')
            if (round(sx)+j)%3:
                luminous(m,sx,-420.155,z+2.362,1.19,.073,.17,'west_strip','cfdbc6')

def food_front(m):
    # Warm full-height window wall facing the east entrance avenue.
    m.wall((-566.4,-389.65),(-498.,-389.65),.3,8.68,'fff7e8','west_canteen',5.8,2)
    for x in seq(-566.41,-498.,23):
        m.box(x,-389.72,.185,.155,.161,9.6,'919795')
        m.box(x,-389.796,.216,.04,.026,9.5,'bbc1bc')
    for z in (.25,1.76,3.42,4.9,6.58,8.4,9.64):
        m.box(-532.2,-389.741,z,68.5,.18,.123,'9ca3a1')
    # Surveyed deep return at the west end, with an open, column-supported roof.
    m.box(-560.67,-391.08,10.36,24.67,4.8,.64,'eae5d7','d3d3c6')
    m.box(-560.67,-393.47,10.05,24.8,.52,.62,'c7c3b5')
    for x in seq(-572.4,-548.7,4):
        m.pole(x,-393.2,.135,.303,10.30,'e3dfcf',14)
        m.box(x,-391.12,9.85,.37,4.31,.52,'e3dfd2')
        luminous(m,x,-391.5,9.77,.84,.25,.056)
    for z in (11.19,11.49,11.79,12.04):m.box(-560.49,-393.58,z,24.83,.082,.084,'adaba0')
    for x in seq(-572.74,-548.28,10):m.box(x,-393.61,10.84,.071,.07,1.26,'acaea2')
    # Render the illuminated letter seen in the supplied north-front view.
    for c in (-570.95,-570.2):
        points=[(c-.387*cos(t),-393.78,9.39+1.34*sin(t))for t in seq(0,pi,15)]
        for a,b in zip(points,points[1:]):
            m.face([(a[0]-.071,a[1],a[2]),(b[0]-.071,b[1],b[2]),
                    (b[0]+.071,b[1],b[2]),(a[0]+.071,a[1],a[2])],'ffc44b','west_amber')
            m.face([(a[0]+.071,a[1],a[2]),(b[0]+.071,b[1],b[2]),
                    (b[0]-.071,b[1],b[2]),(a[0]-.071,a[1],a[2])],'ffc44b','west_amber')
    for x in seq(-562.,-499.,14):
        for z in [4.47,8.865]:
            luminous(m,x,-389.712,z,1.73,.175,.079,'west_strip','ffefd3')
    for x in (-554.,-524.7,-505.3):
        m.box(x,-390.08,.188,5.15,.93,3.52,'494d49')
        for j in range(4):
            m.box(x-1.83+j*1.21,-390.61,.269,1.09,.135,2.72,'7e847e')
            m.box(x-1.76+j*1.21,-390.72,1.05,.056,.067,.85,'ccc9b4')
        m.box(x,-390.65,3.34,5.78,.74,.82,'b6afa0')
        luminous(m,x,-391.021,3.38,5.55,.037,.105,'west_amber')
    for x in (-547.49,-540.45,-513.8,-500.4):
        m.box(x,-390.23,.202,1.33,.67,2.38,'d7d5c8')
        for i in range(15):m.box(x,-390.596,.578+i*.108,1.148,.093,.053,'797e79')
    # Freestanding information board and low planter under the canopy.
    for sx in (-539.92,-535.42):m.box(sx,-393.74,.12,.115,.118,2.58,'848785')
    m.box(-537.67,-393.7,.66,5.08,.18,2.05,'81578c')
    m.box(-537.67,-393.82,.77,4.87,.056,1.46,'e6ded2')
    sign(m,'westnews','反诈防骗  守护平安',-537.67,-393.83,2.32,3.29,.309,(1,0),white)
    for i in range(4):
        sx=-539.44+i*1.188
        m.box(sx,-393.871,2.005,1.017,.041,.16,'84619b')
        for k in range(6):m.box(sx,-393.88,1.028+k*.14,.995 if k%2 else .79,.035,.032,'8d8989')



def covered_link(m,cy,with_sign=False):
    # The fascia carries a 4.3 m clearance plate. Model eye-height space and
    # the plate separately, with the body of the deck above the clearance.
    x1,x2=-592.46,-570.82
    y1,y2=cy-4.15,cy+4.15
    m.prism(rect(x1,y1,x2,y2),4.61,.625,'cbc6b9','b8bcb3',bottom=True)
    for x in (-590.7,-572.78):
        for y in (y1+.62,y2-.62):
            m.pole(x,y,.096,.434,4.67,'e1ddd1',16)
            m.pole(x,y,4.36,.566,.27,'cdccc3',12)
            m.pole(x,y,5.22,.267,3.07,'e8e5dc',12)
    for y in seq(y1+.36,y2-.36,3):
        m.box((x1+x2)/2,y,4.41,x2-x1,.182,.26,'e3dfd4')
    for x in seq(x1+.75,x2-.75,4):
        m.box(x,cy,4.37,.257,y2-y1,.262,'ece7d9')
        luminous(m,x,cy,4.3,.32,1.72,.067,'west_strip','f4fff2')
        luminous(m,x,cy+2.82,4.32,1.06,.26,.054)
    for sy,sgn in [(y1,-1),(y2,1)]:
        m.wall((x1,sy+sgn*.048),(x2,sy+sgn*.048),4.56,.67,'d1ccbe','west_stucco',4,1)
        for dz in (.24,.50,.78,1.04):
            m.box((x1+x2)/2,sy+sgn*.13,5.25+dz,x2-x1,.092,.076,'477064')
        for xx in seq(x1+.1,x2-.1,10):m.box(xx,sy+sgn*.13,5.23,.102,.093,1.12,'52685f')
    m.prism(rect(x1-.24,y1-.2,x2+.24,y2+.2),8.16,.39,'e8e4d9','cccbbb',bottom=True)
    for xx in (-588.,-580.9,-574.5):
        luminous(m,xx,y2-1.13,8.06,1.16,.31,.077)
    if with_sign:
        # The red-and-white circle faces the road from both directions.
        for side in (-1,1):
            y=cy+side*4.31
            for radius,d,c in [(.392,0,'a2332d'),(.306,.052,'ede8db')]:
                m.rod((NORTH,y+side*d,4.956),(NORTH,y+side*(d+.046),4.956),radius,c,24)
            sign(m,'arch43','4.3m',NORTH,y+side*.12,4.848,.55,.212,(-side,0),'232730')
    for dx in (-1,1):
        xx=NORTH+dx*7.2
        for yy in [cy-1.95,cy+1.95]:
            m.box(xx,yy,4.24,.11,.11,.42,'8a8580')

def threshold(m):
    # The covered threshold at West 2/3 has no six-level bridge stack.
    x=-568.54
    roof=rect(x-3.16,-517.6,x+3.16,-489.6)
    m.prism(roof,4.36,.48,'e2e2d9','c3c1b8',bottom=True)
    for dx in (-2.69,2.69):
        for sy in (-515.45,-506.96,-496.75,-491.56):
            m.pole(x+dx,sy,.09,.379,4.39,'e2e0ce',18)
            m.pole(x+dx,sy,.16,.386,.22,'b8b19b',18)
        for z in (5.13,5.4,5.69,5.95):m.box(x+dx,-503.6,z,.09,27.5,.074,'53796f')
        for sy in seq(-517.2,-490.,13):m.box(x+dx,sy,4.84,.083,.082,1.17,'536d63')
    for sy in seq(-516.9,-490.2,8):
        m.box(x,sy,4.096,6.49,.192,.32,'d5d3c7')
    for sy in (-514.66,-511.67,-508.03,-504.31,-500.62,-496.97,-493.4):
        luminous(m,x,sy,4.164,.32,1.82,.096)
    for dx in (-.85,1.81):
        m.rod((x+dx,-517.,3.88),(x+dx,-490.,3.88),.089,'6e7771',9)
        for sy in [-514,-509.9,-505.8,-501.7,-497.6,-493.5]:
            m.box(x+dx,sy,3.77,.25,.053,.511,'838b84')
    for side in [-1,1]:
        # Two open leaves sit parallel to the drive.
        yy=-502.+side*3.32
        m.box(x-3.04,yy,.18,.24,.26,2.74,'c8b99d')
        for z in (.28,.64,2.06,2.48):m.box(x-1.55,yy,z,3.,.077,.062,'c7bda5')
        for u in seq(x-2.94,x-.15,12):m.box(u,yy,.28,.049,.064,2.34,'d4c7a8')
        if side<0:
            m.box(x-3.01,yy-.971,1.75,.12,1.79,.41,'3d7499')
            sign(m,'westentry3','西三栋',x-3.084,yy-.971,1.78,1.39,.36,(0,-1),'e6f1ee')
    tiles=rect(-571.12,-524.25,-565.76,-504.36)
    m.poly(tiles,.192,'fcfcf7','west_tile',2.48)
    for xx in [-570.93,-566.05]:m.box(xx,-514.26,.191,.088,19.63,.009,'e0ad38')
    for sy in (-513.6,-518.8):
        m.box(x+2.28,sy,.191,.34,1.37,.05,'8f8d78')
    reserve(roof.buffer(.49))
    # Shade-side small lanterns and the low garden bed stay off the route.
    for xx in [-562.,-549.5,-536.5,-523.5,-510.5,-497.5,-484.5]:
        yy=-506.14
        m.pole(xx,yy,.13,.05,2.05,'405e50',8)
        m.pole(xx,yy,2.14,.127,.12,'3c5348',8,.189)
        m.pole(xx,yy,2.53,.261,.125,'344b45',9,.076)
        luminous(m,xx,yy,2.26,.315,.315,.268,'west_lamp','ffefca')
        m.pole(xx,yy,.125,.097,.15,'3b4e46',9)
    for xx in seq(-558,-493,34):
        hedge(xx,-505.98,.47,.05)
    for sx in seq(-560,-490,8):
        tree(sx,-497.04,'broad',.96,.03)

def court_street(m):
    north=rect(-573.85,-419.46,-492.2,-411.46)
    south=rect(-570.82,-401.59,-494.9,-388.43)
    m.poly(north,.197,'e6dfcf','west_brick',3.9)
    m.poly(south,.193,'d1d1ca','west_tile',3.41)
    m.surface(rect(-576.03,-405.9,-570.86,-399.26),.13,'walk')
    reserve(north);reserve(south)
    for sx in seq(-566,-497,9):
        m.poly(rect(sx-1.67,-415.67,sx+1.67,-413.28),.212,'816752','concrete',2.6)
        m.prism(frame(rect(sx-1.78,-415.76,sx+1.78,-413.07),.14),.182,.197,'b0a998','ccc1b2')
        banyan(m,sx,-414.64,1.165+.094*sin(sx))
    for sx in [-568.64,-554.,-538.29,-526.47,-514.22,-502.87]:
        yy=-397.97
        m.poly(rect(sx-1.44,yy-1.27,sx+1.44,yy+1.27),.213,'7d674a','grass')
        m.prism(frame(rect(sx-1.56,yy-1.39,sx+1.56,yy+1.39),.119),.186,.066,'aeaca4')
        tree(sx,yy,'broad' if sx>-553 else 'palm',.819 if sx>-553 else 1.27,.187)
    for y in (-401.57,-411.42):
        for x in seq(-570.8,-492.6,71):
            m.box(x,y,.085,1.076,.173,.128,'b8b2a4','cdc8bb')
        for x in (-568,-546.9,-525.3,-503.13):
            m.box(x,y+(.29 if y<-409 else -.29),.106,.786,.407,.061,'686964')
            for j in range(7):
                m.box(x-.302+j*.10,y+(.29 if y<-409 else -.29),.169,.046,.324,.01,'323938')
    # Concrete bollards and yellow outlined bicycle stalls beside the kitchen.
    for xx in (-568.41,-549.43,-535.53,-516.12,-501.43,-494.1):
        m.pole(xx,-400.7,.169,.132,.63,'797876',9,.115)
        m.pole(xx,-400.7,.721,.13,.054,'d2cdba',10)
    for a,b,y in [(-566,-557,-396.51),(-551,-541,-396.51),(-536,-527.44,-396.51),(-518.3,-508.7,-396.6),(-508.12,-497,-396.6)]:
        m.poly(frame(rect(a,y-1.24,b,y+1.23),.087),.219,'dfac36')
    for a,b in [(-563.,-560.),(-548.,-545.),(-533.,-530.),(-512.,-509.)]:
        m.poly(frame(rect(a,-401.03,b,-399.22),.08),.224,'deb140')
    for sx in (-567.,-549.,-531.,-513.,-493.):
        m.arc(sx,-408.02,.109,.507,.067,'dda936',n=28)
        m.poly(disk(sx,-408.02,.418,10),.112,'535653')
        for q in [-.19,0,.19]:
            m.stroke([(sx-.27,-408.02+q),(sx+.27,-408.02+q)],.121,.023,'747772')
    for yy in (-440.,-466.8,-489.,-516.5):
        m.arc(NORTH+.89,yy,.132,.443,.068,'e9ca71',n=24)
        m.poly(disk(NORTH+.89,yy,.375,9),.13,'5c605e')
    m.stroke([(-566.4,-502.),(-480.1,-502.)],.135,.10,'d6af42')
    for sy in (-443.6,-453.4,-468.8,-483.8,-497.18):
        for sx in (-588.74,-574.22):
            banyan(m,sx,sy,1.14+.085*sin(sy))
    # Reference shows a blue crossed circle with a short white legend.
    m.pole(-576.11,-426.61,.136,.051,3.6,'818782',8)
    m.box(-576.11,-426.61,2.13,1.02,.103,1.39,'eeeeee')
    for radius,depth,col in [(.452,.071,'b83c37'),(.39,.119,'2b5198')]:
        m.rod((-576.11,-426.6,2.997),(-576.11,-426.6+depth,2.997),radius,col,24)
    for sign1 in (-1,1):
        m.rod((-576.412,-426.456,2.997+sign1*.299),(-575.811,-426.456,2.997-sign1*.298),.035,'b83338')
    sign(m,'nobike','通道两侧禁停',-576.11,-426.53,2.224,.946,.209,(-1,0),'2d3033')
    m.poly(rect(-576.6,-440.,-570.91,-419.08),.186,'f2e1cd','west_brick',3.91)
    # Flush strips avoid the repeated perfectly dry appearance beside the curb.
    rng=random.Random(3753)
    for sx in [-560.,-536.,-509.]:
        for t in range(6):
            spot=affinity.scale(disk(sx+rng.uniform(-3.29,3.45),-401.1+rng.uniform(-.06,.24),.33,4),rng.uniform(.9,5.),rng.uniform(.22,.66))
            m.poly(spot,.215+t*.001,'7b7d7a','west_wet')



def street_lights():
    # x, elevation, south. Store the actual luminous centre for all engines.
    out=[(u,6.86,v) for u,v in [(-565.8,-412.71),(-550.9,-400.3),(-536.,-412.71),(-526.1,-400.32),
                                (-510.5,-412.71),(-496.9,-400.36)]]
    out.extend([(x,6.86,y)for x in (-587.57,-575.45) for y in (-446.,-467.,-487.,-508.)])
    return out

def lamps(m):
    for x,h,y in street_lights():
        side=1 if y<-409 else -1
        m.pole(x,y,.166,.089,h-.21,'b9bcb2',10,.068)
        m.pole(x,y,.146,.157,.54,'6f7372')
        m.rod((x,y,6.49),(x,y+side*.48,6.94),.054,'c1c4bc')
        m.box(x,y+side*.37,6.953,.43,.839,.114,'a4a7a5')
        luminous(m,x,y+side*.418,6.869,.367,.69,.087,'west_lamp','ffe7b3')
        if y>-430:
            for dz in (3.47,5.09):m.box(x,y,dz,1.38,.065,.06,'8f938f')
            for dx in (-.365,.365):
                m.box(x+dx,y,3.5,.59,.048,1.55,'aa4e62')
                m.box(x+dx,y,4.81,.27,.067,.12,'e4c7af')

def west_blocks(m):
    # Alternating lit rooms and service balconies, with runnels and rows
    # of green rails. The pattern is stable but does not represent occupants.
    rng=random.Random(1723)
    for y,left,right,normal in [(-419.25,-569.6,-495.7,1),(-516.83,-569.5,-467.,1),(-490.61,-569.5,-477.,-1),(-393.04,-702.,-593.,-1)]:
        bays=max(3,round((right-left)/3.83))
        for j in range(1,7):
            z=3.26*j
            if y!=-419.25:
                a,b=[(v,y+.1*normal)for v in (right,left)]
                if normal<0:a,b=b,a
                m.wall(a,b,z-.35,.46,'e3dcce','west_stucco',bays/2,1)
                for i in range(4):
                    m.box((right+left)*.5,y+.137*normal,z+.22+i*.27,right-left,.095,.112,'457e6c')
            for k in range(bays):
                xx=left+(k+.5)*(right-left)/bays
                if rng.random()<.49:
                    luminous(m,xx-.36,y-1.19*normal,z+1.60,1.05,.061,.89,'west_strip' if rng.random()<.74 else 'west_amber','e2e7d5')
                    for dx in (-.36,-.87,.15):m.box(xx+dx,y-1.13*normal,z+1.55,.058,.104,1.,'4c5252')
                    m.box(xx-.36,y-1.111*normal,z+2.28,1.08,.082,.056,'525b55')
                if rng.random()<.31 and j<=5:
                    for v in range(rng.randrange(1,4)):
                        sx=xx+.12+v*.41
                        length=rng.uniform(.43,.81)
                        m.box(sx,y-.28*normal,z+1.83-length,.32,.043,length,rng.choice(['c9d0d4','909eaa','803643','7d7c88','ddd2bf']))
                if k%4==0:
                    luminous(m,xx,y-.623*normal,z+2.76,1.37,.28,.063,'west_strip','deeded')
    # West 6 end return, visible beyond the dining hall.
    for j in range(1,7):
        z=3.26*j
        m.box(-591.24,-382.1,z-.391,1.65,19.3,.38,'b4a48d')
        m.box(-591.33,-382.16,z+2.82,1.26,17.86,.179,'bea58e')
        luminous(m,-590.91,-385.6,z+2.71,.62,1.15,.073,'west_amber','e6dfc3')
        for dz in (.26,.54,.82,1.06):m.box(-590.27,-382.,z+dz,.074,19.2,.068,green)
    for sy in (-390.49,-383.25,-374.5):
        m.pole(-590.44,sy,.09,.31,23.06,'ded8c9',12)
    for yy in (-390.,-385.66):
        m.box(-593.,yy,22.81,.86,.57,5.28,'9b9c91')

def avenue_crossings(m):
    # The view from the dining terrace continues along the tree-lined avenue.
    # Only one low connection spans each end of this block.
    for x in (-594.35,-703.1):
        bridge=rect(x-2.16,-420.95,x+2.16,-392.16)
        m.prism(bridge,4.76,.56,'c3beb1','ded9ce',bottom=True)
        for dx in (-1.89,1.89):
            for sy in [-418.93,-413.34,-399.54,-393.45]:
                m.pole(x+dx,sy,.05,.281,4.8,'e2e2dc',12)
                m.pole(x+dx,sy,5.3,.148,2.86,'e2e1d7',10)
            for sy in seq(-419.17,-393.08,13):
                m.box(x+dx,sy,5.303,.082,.08,1.11,'4c6a5e')
            for z in [5.6,5.87,6.14,6.4]:m.box(x+dx,-406.37,z,.083,27.88,.075,'487066')
            m.wall((x+dx+.33,-420.84),(x+dx+.33,-392.2),4.79,.524,'dfdcd0','west_stucco',6,1)
        m.prism(bridge,8.1,.41,'d9d6cc','e1ded3',bottom=True)
        for yy in (-415.41,-406.47,-397.46):
            luminous(m,x,yy,4.69,1.32,.28,.079)
            luminous(m,x,yy,8.01,.31,1.3,.066)
        reserve(bridge)
    for sx in seq(-602,-695,11):
        for y in (-414.5,-398.34):
            tree(sx,y,'broad',1.07+.094*sin(.28*sx),.1)

def banyan(m,x,y,size=1.):
    """Buttress roots and fine drooping runners, local to the surveyed trees."""
    rng=random.Random(round(-x*28+y*17))
    tree(x,y,'broad',size,.183)
    for j in range(7):
        a=2*pi*j/7.+rng.uniform(-.3,.3)
        r=rng.uniform(.72,1.33)
        c=rng.choice(['655952','5d544b','625748','554a40'])
        m.rod((x+r*cos(a),y+r*sin(a),.157),(x+.143*cos(a),y+.143*sin(a),rng.uniform(.44,1.09)),
              .086,c,6,.168)
    for i in (-1,1):
        dx=rng.uniform(.86,1.74)*i
        sy=rng.uniform(-1.,1.)
        h=rng.uniform(5.1,6.6)*size
        m.rod((x,y,2.78*size),(x+dx,y+sy,h),.148,'594f45',7,.08)
        for j in range(6):
            f=rng.uniform(.56,.95)
            m.rod((x+dx*f,y+sy*f,2.78*size*(1-f)+h*f),(x+dx*f+.025,y+sy*f-.085,rng.uniform(2.7,3.7)),.016,'615747',4,.007)

def court_details(m):
    # Continuous band of bicycles and a tiled entrance below the living floors.
    for i in range(2):
        zz=2.87-i*.156
        m.box(-536.,-518.4,zz,65.65,.36,.121,'bfbfb1')
        m.box(-535.7,-489.18,zz,67.31,.295,.12,'bdbbb2')
    for xx in seq(-566.4,-481.42,12):
        for yy in [-520.21,-487.71]:
            luminous(m,xx,yy,2.798,1.64,.296,.056)
            m.box(xx,yy,2.853,1.78,.362,.069,'858684')
    # Short lengths of painted gutter and a gray drain stack on the pilasters.
    for sx,sy,side in [(-565.72,-516.82,1),(-539.6,-516.82,1),(-510.4,-516.82,1),(-549.5,-490.8,-1),(-517.4,-490.8,-1)]:
        m.pole(sx,sy+side*.17,.11,.081,22.9,'a9aba3',8)
        for j in range(1,8):m.box(sx,sy+side*.16,j*3.26,.21,.212,.079,'737d77')
    # Keep the path centre and the transition under the eaves obstruction-free.
    for xx in (-573.77,-563.12):
        for y in [-515.31,-510.78]:
            m.pole(xx,y,.115,.159,.17,'9d9488')
    for sx,sy in [(-574.48,-420.04),(-589.49,-421.4),(-587.49,-438.4),(-574.17,-438.45)]:
        banyan(m,sx,sy,1.25)
    for xx in (-573.45,-589.24):
        for yy in (-445.55,-467.33,-488.31,-511.5):
            for dx in (.08,.39,-.35,.65):
                m.rod((xx+dx,yy+.21,2.51),(xx+dx+.029,yy+.079,6.55),.018,'645143',5,.006)
    # Warm passage at the far side of the dining hall.
    m.box(-561.41,-393.63,5.54,8.15,.19,.84,'a72e2c')
    sign(m,'serviceHall','文明用餐  节约粮食',-561.41,-393.736,5.71,6.37,.49,(1,0),'ffdf8d')
    for z in (5.488,6.373):luminous(m,-561.41,-393.679,z,8.32,.182,.05,'west_amber','daa557')

def fixture_centres():
    """Small-area fixtures. A height band determines the range and tint."""
    out=[(x,h,y+.418*(1 if y<-409 else -1))for x,h,y in street_lights()]
    for y in (-430.76,-528.31):
        for u in (-587.3,-580.9,-575.21):out.append((u,4.042,y+.23))
    for x in (-594.35,-703.1):out.extend((x,4.22,y) for y in (-415.41,-406.47,-397.46))
    for x in (-565.,-554.8,-544.87,-532.8,-519.5,-507.7,-498.34):out.append((x,2.38,-416.532))
    for x in (-564.,-552.68,-541.39,-530.1,-519.47,-508.1,-499.61):out.append((x,3.54,-392.06))
    for x in (-562.,-549.5,-536.5,-523.5,-510.5,-497.5,-484.5):
        out.extend([(x,2.32,-506.14),(x,2.61,-519.41),(x,2.61,-488.22)])
    for y in (-513.,-507.5,-502.,-495.):out.append((-568.54,3.652,y))
    return out

def survey(sc):
    finishes()
    # Establish the hardscape first so the tree pass cannot seed the stairs.
    reserve(rect(-589.98,-420.9,-489.5,-387.9))
    reserve(rect(-592.24,-533.7,-569.19,-416.98))
    reserve(rect(-572.11,-519.91,-473.06,-490.51))
    m=Mesh('13 西区街景','西区东门 · 饭堂前场及西一沿街')
    storefronts(m);food_front(m);court_street(m);lamps(m)
    avenue_crossings(m);court_details(m)
    sc.finish(m)
    m=Mesh('13 西区街景','西一至西三 · 外廊和架空门厅')
    west_blocks(m)
    covered_link(m,-430.76,True)
    covered_link(m,-528.31)
    threshold(m)
    sc.finish(m)
    sc.poi('西三宿舍',-562.83,-502.12,3.32,27,-1.545,.186,'生活西区','西三门廊 西三栋 健身区')
    sc.poi('生活西区东门',-489.,-406.5,1.6,73,1.48,.32,'生活西区','西区东门 西生活区东门')
    # The seasonal welcome arch is not modelled as a permanent gate.
    m=Mesh('13 西区街景','西区东门 · 路侧标识')
    for y in (-413.5,-399.2):
        m.box(-487.8,y,.05,.56,1.54,1.77,'706a62')
        m.box(-487.76,y,1.82,.77,1.7,.155,'8c322e')
        sign(m,'eastWest','生活西区',-487.49,y,.89,1.34,.38,(0,1),'f6f3e8')
    sc.finish(m)

def parked_bikes(sc,cycles):
    rng=random.Random(771)
    # Irregular rows are kept clear of the front entrances and yellow walk edges.
    def row(x,y,count,axis=0,spacing=.68):
        for i in range(count):
            if rng.random()<.115:continue
            sx=x+cos(axis)*(i+.48)*spacing+rng.uniform(-.045,.045)
            sy=y+sin(axis)*(i+.48)*spacing+rng.uniform(-.12,.12)
            idx=rng.choice((0,0,0,0,2,3,4,4))
            sc.place(cycles[idx],'11 单车与停车','单车',sx,sy,.22,
                     axis+pi/2+rng.uniform(-.38,.38),rng.uniform(.9,1.05))
    for a,b in [(-566,-557),(-551,-541),(-536,-527.44),(-518.3,-508.7),(-508.12,-497)]:
        row(a,-396.51,int((b-a)/.68))
    for x,y,n in [(-563.,-399.82,4),(-548.,-399.82,4),(-533.,-399.82,4),(-512.,-399.82,4),
                  (-563.,-521.77,18),(-546.,-521.77,14),(-523.,-521.77,27),
                  (-562.23,-496.68,13),(-546.44,-497.22,17),(-531.,-497.22,21),
                  (-568.,-408.75-4.,7),(-545.,-412.87,6)]:
        row(x,y,n)
