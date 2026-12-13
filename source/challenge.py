"""2026 publication views 046 and 098; guidepost in 100, ground views 047–050."""
from architecture import *
import layout as land

def avenues(m):
    """Side paths continue independently outside the planted edge."""
    from street_details import cycle_symbol
    x0=95.8
    for s in (-1,1):
        stops=[(-137,-25),(-12,47)] if s<0 else [(-137,47)]
        for ya,yb in stops:
            cx=x0+s*6.39
            m.stroke([(cx,ya),(cx,yb)],.103,.136,'f9c750')
            for r in [4.23,8.45]:m.stroke([(x0+s*r,ya),(x0+s*r,yb)],.104,.123,'efddc2')
            # Independent blue strip runs past the inside edge of the palm beds.
            arm=x0+s*12.33
            line=[(x0+s*6.68,-143.8),(x0+s*9.4,-140.86),(arm,-137.6)] if ya==-137 else []
            line.extend([(arm,ya),(arm,yb)])
            if yb==47:line.extend([(x0+s*10.4,51.14),(cx,54.53)])
            lane=path(smooth(line,2),3.07)
            terminal=union([disk(*p,1.535,9) for p in (line[0],line[-1])])
            lane=union([terminal,lane])
            m.poly(lane,.182,'159dd5','asphalt',4.4)
            margin=frame(lane,.084).intersection(rect(77,-137.37,116,47.24))
            m.poly(margin,.194,'ece8d1')
            for yy in [-128,-82,-35,13,41]:
                if ya<yy<yb:cycle_symbol(m,arm,yy,pi/2*s,.207)
            rest=rect(min(arm,x0+s*25.3),ya,max(arm,x0+s*25.3),yb)
            m.surface(rest,.164,'walk','f6e5d0')
            reserve(rest)
            for yy in range(ya+5,yb-9,17):
                for i in range(3):
                    sx=x0+s*(17.4+i*1.84)
                    tile=rect(sx-.46,yy-2.3,sx+.46,yy+2.3)
                    m.poly(tile,.174,'aaa99a' if i==1 else 'aeb35f')
        # Cyan, low backless seats, set on rectangular plinths.
        for y in (-115,-101,-67,-47,-33,6,26,36):
            x=x0+s*15.7
            m.box(x,y,.17,.72,5.6,.42,'d6dacf')
            m.box(x,y,.59,.84,5.72,.083,'20b8c9')
            for end in (-1,1):m.box(x,y+end*2.75,.18,.836,.205,.411,'227b93')
        for sy in (-126,-100,-75,-49,-7,20,43):
            tx=x0+s*9.6
            m.pole(tx,sy,.14,.088,7.8,'929fa3',8,.063)
            m.pole(tx,sy,.126,.132,.43,'767e80')
            m.rod((tx,sy,7.8),(tx-s*2.04,sy,8.14),.065,'d5dada')
            m.box(tx-s*2.11,sy,8.005,.77,.29,.15,'ece9db')
            for z in [4.15,5.74]:m.box(tx,sy,z,1.86,.061,.057,'868c86')
            for dx in (-.47,.47):
                m.box(tx+dx,sy,4.19,.77,.023,1.53,'bc3531')
                for i in range(2):m.box(tx+dx,sy,4.29+.092*i,.62-.15*i,.035,.04,'edc67a')
                m.box(tx+dx,sy,5.39,.17,.035,.176,'efd691')
    for u,v in [(113,130.5),(58,79)]:
        reserve(rect(u,-137.38,v,45))
    for y in [-131,-77,-44,8,40]:
        for s in [-1,1]:
            x=x0+s*19.2
            m.poly(rect(x-1.43,y-1.43,x+1.43,y+1.43),.188,'779d4f')
            tree(x,y,'broad',.79,.16)


def teaching_end(m):
    # A projecting return and open-air gallery wrap the corner of Teaching Six.
    x=130.68;y=-131.37
    for z in [4.21,8.42,12.63,16.84]:
        left=rect(x-2.56,y,x+2,y+28.4)
        top=rect(x-2.56,y-1.43,x+15.5,y+2.)
        ledge=union([left,top])
        m.prism(ledge,z-.43,.44,'b4b887','d1c9b4',bottom=True)
        for a,b,d,n in edges(ledge):
            if d>5 and (n[0]<-.4 or n[1]<-.4):
                rail(m,a,b,z+.03,1.05,'abd0bc',True)
                for dz in (.28,.57):m.beam(a,b,z+dz,.089,.101,'8eb69f')
    for sy in [y+1,y+9.1,y+17.2,y+25.3]:
        m.pole(x-1.92,sy,.11,.345,16.6,'ebe5d9',14)
    for i in range(2):
        m.box(129.16,y+5.84+12*i,16.93,3.69,9.8,.28,'b4af73')
    # 046 and the pedestrian bridge alignment across the ring road.
    # Keep both bearings off the carriageway. The landing is approximate.
    corridor=rect(128.1,-175.24,134.91,-130.31)
    m.prism(corridor,7.84,.62,'bbb88c','c9c8b6',bottom=True)
    for sx in [128.4,134.53]:
        lo=-175.18 if sx<130 else -171.07
        rail(m,(sx,lo),(sx,-131.24),8.46,1.12,'cdcebd',True)
        m.beam((sx,lo),(sx,-131.24),8.68,.09,.073,'8eac9c')
        m.beam((sx,-174.95),(sx,-131.16),7.71,.6,.34,'c1bba6')
        for sy in (-174.,-164.9,-140.0,-135.7,-131.67):
            m.box(sx+.07,sy,.05,.51,.54,7.81,'edece4')
            m.box(sx+.07,sy,7.62,.92,.71,.27,'dddacd')
    rail(m,(128.2,-175.15),(134.87,-175.15),8.46,1.11,'bdbca7',True)
    from entrances import slim_stair
    slim_stair(m,(157.2,-173.15),(147.11,-173.15),3.65,.15,4.31)
    m.box(146.05,-173.15,3.92,2.23,3.72,.39,'c6c3b9')
    for sign1 in (-1,1):
        yy=-173.15+sign1*1.835
        m.box(146.08,yy,.1,.31,.34,3.89,'dbd6c7')
        rail(m,(144.96,yy),(147.11,yy),4.31,1.10,'a2aaa8',True)
    slim_stair(m,(144.99,-173.15),(134.86,-173.15),3.65,4.31,8.46)
    for sy in (-174.7,-171.6):
        m.box(140.23,sy,.06,.32,.32,5.86,'ddd8ca')
    for j in range(3):
        m.box(129.1,y+13,4.21*(j+1)+.11,.55,9.7,3.6,'deddd8')
    for i in range(4):
        m.box(129.78,-110+3*i,14.54,.66,2.89,1.87,'d9d7d1')
    # Roof grill and repeated light olive balcony trim in 046.
    for k in range(3):
        for x1 in [128.2,133.76]:m.box(x1,-128.45,17.67+k*.235,.089,7.9,.107,'bcb079')
        for y1 in [-132.36,-124.57]:m.box(130.98,y1,17.67+k*.235,5.7,.087,.107,'bcb079')
    for sx in [128.26,133.76]:
        for sy in [-132.36,-124.57]:m.box(sx,sy,16.86,.12,.13,1.5,'a69e66')
    for s in (-1,1):
        m.box(128.01,-130.31+1.1*s,15.83,.19,2.18,1.45,'a4a67e')
    m.box(130.39,-132.91,15.73,4.81,.2,1.44,'9ba57e')
    sign(m,'teachsix_n','教 6',130.42,-133.08,15.72,3.72,1.58,(1,0),'f6ce54')
    sign(m,'teachsix_w','教 6',127.86,-130.29,15.81,3.71,1.53,(0,-1),'facd57')
    m.box(128.05,-111.57,13.07,.27,13.52,3.12,'f1eee6')
    sign(m,'entrepreneur','创新创业学院',127.86,-111.57,13.56,11.8,2.49,(0,-1),'cb5d16')
    sign(m,'entrepreneur_en','SCHOOL OF INNOVATION AND ENTREPRENEURSHIP',127.85,-111.57,13.23,11.86,.40,(0,-1),'a55925')
    m.box(129.71,-108.04,.17,1.58,22.52,3.71,'36717b')
    for yy in seq(-118.9,-97.2,18):m.box(128.86,yy,.18,.147,.116,3.71,'c5d3d3')
    m.box(128.76,-108.04,3.29,.35,22.48,.78,'355555')
    sign(m,'maker','国家级创新创业教育实践基地 · 工大创谷',128.51,-108.,3.31,18.6,.79,(0,-1),'edd9ac')
    # Qiushi is identified at the ground-level lobby.
    m.box(485.38,-166.86,3.42,23.14,.35,1.36,'e6e6d9')
    sign(m,'qslab','求是科技楼',485.38,-166.63,3.53,8.66,1.21,(-1,0),'886333')


def diagram():
    """A small local campus diagram from CAD polygons, for the map panel."""
    from PIL import Image,ImageDraw
    from textures import folder,materials,font
    key='guide_plan'
    im=Image.new('RGB',(528,962),'#f4f2ea')
    draw=ImageDraw.Draw(im)
    def pos(p):return int(264-p[1]*.293),int(360+p[0]*.27)
    def fill(poly,c):
        for part in parts(poly):
            if part.area>20:draw.polygon([pos(p) for p in part.exterior.coords],fill=c)
    fill(base,'#d5eaeb');fill(campus,'#a1c7ad');fill(water,'#78b8dc')
    for _,w,line,k in roads:draw.line([pos(p)for p in line.coords],fill='#fffdf0',width=max(1,int(w*.27)))
    from teaching_quads import map_shapes
    wings,links=map_shapes()
    for p in links:fill(p,'#95acad')
    for p in wings:fill(p,'#647f86')
    for i,b in enumerate(B):
        if i in (48,51):continue
        if i not in [2,14,16,45,107,119,124,126,135,136,137,138,139]:fill(b,'#647f86' if i!=134 else '#a24136')
    x,y=pos((112,54))
    draw.ellipse((x-10,y-10,x+10,y+10),'#d8312e',outline='white',width=3)
    draw.text((28,15),'大学城校区导览',font=font(31),fill='#832a33')
    draw.text((28,684),'广东工业大学',font=font(26),fill='#82212a')
    for i,t in enumerate(['图书馆','教学区','生活东区','生活西区','中心田径场','文化活动中心','南门','团结湖','求是科技楼','体育馆','东门','知行大道']):
        draw.text((30+237*(i%2),745+31*(i//2)),f'{i+1:02d}  {t}',font=font(19),fill='#384657')
    im.save(folder/'guide_plan.png',optimize=True)
    materials[key]=dict(name='大学城校区导览',tex='guide_plan.png')
    return key


def guidance(m):
    """100. Four sets of blades at the meeting of the two main campus streets."""
    x=111.84;y=54.0;red='a42d40';ink='293343';paper='f9f6f2'
    m.surface(rect(108.71,51.77,115.15,59.44),.169,'walk','dbd2c8')
    m.box(x,y,.1,.285,.285,4.79,ink)
    m.box(x,y,4.78,.33,.33,.32,red)
    m.box(x,y,.135,.989,.286,2.05,red)
    for dx in [-.492,.492]:m.box(x+dx,y,.135,.034,.303,2.05,'c9b7b6')
    localplan=diagram()
    m.wall((x+.458,y+.161),(x-.458,y+.161),.175,1.96,white,localplan,-1,1,1,0)
    m.wall((x-.458,y-.161),(x+.458,y-.161),.175,1.96,white,localplan,-1,1,1,0)
    for i,(a,items) in enumerate([
       (pi,[('知行大道','Zhixing Avenue'),('图书馆','Library'),('南门','South Gate')]),
       (0,[('知行大道','Zhixing Avenue'),('文化活动中心','Cultural Center'),('体育馆','Gymnasium')]),
       (pi/2,[('挑战路','Tiaozhan Road'),('生活东区','East Residence'),('教学区','Teaching Area')]),
       (-pi/2,[('湖滨道','Lakeside Path'),('团结湖','Tuanjie Lake')])]):
        u=cos(a),sin(a);v=(u[1],-u[0])
        # Raise the two arms aligned with Tiaozhan Road clear of adjacent plates.
        for j,(title,en) in enumerate(items):
            z=4.39-j*.421-(.06 if i>=2 else 0.)
            center=offset((x,y),u,-1.093)
            m.box(*center,z,1.92,.105,.39,ink,angle=a)
            m.box(*center,z+.018,1.9,.118,.353,paper,angle=a)
            if j==0:m.box(*offset(center,u,-.776),z+.018,.348,.144,.353,red,angle=a)
            for s in (-1,1):
                ax=(s*u[0],s*u[1])
                c=offset(offset(center,u,.115),v,.075*s)
                sign(m,'postCN'+str(i)+str(j),title,*c,z+.135,min(1.32,.205*len(title)),.217,ax,ink)
                sign(m,'postEN'+str(i)+str(j),en,*c,z+.04,min(1.34,len(en)*.041),.083,ax,ink)
                ar=offset(offset(center,u,-.766),v,.08*s)
                for dt in [-.087,.087]:
                    p=(*offset(ar,u,-.096),z+.195)
                    m.rod(p,(*offset(ar,u,-.012),z+.195+dt),.011,white if j==0 else ink)
                m.rod((*offset(ar,u,-.085),z+.195),(*offset(ar,u,.115),z+.195),.011,white if j==0 else ink)
    reserve(disk(x,y,.66))

def add_signs(sc):
    m=Mesh('02 教学楼','教六转角与创谷入口')
    teaching_end(m)
    sc.finish(m)
    m=Mesh('08 道路桥梁','知行大道与挑战路 · 导览牌')
    guidance(m)
    sc.finish(m)
