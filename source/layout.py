"""Campus plots, actual stream alignments, and the drawing-space street network."""
from geometry import *
from shapely.ops import polygonize
from shapely import concave_hull,segmentize
from shapely.geometry import MultiPoint

data=json.loads(Path("data/areas.json").read_text(encoding='utf8'))
B,G=([shape(d['geometry']) for d in data[k]] for k in ('buildings','landscape'))
L=json.loads(Path("data/lines.json").read_text(encoding="utf8"))
parapets=[Polygon(p) for p in L['WALL-PARAPET'] if len(p)>3]
B.append(clean(parapets[2]-union(parapets[:2])))
# Rejoin dashed plot lines, discard the small inner utility perimeter.
rings=union([LineString(p).buffer(4,quad_segs=6) for p in L['用地界线']])
plots=sorted([max(parts(Polygon(u.exterior).buffer(-5.6)),key=lambda s:s.area).simplify(.86)
              for u in parts(rings) if u.area>6000],key=lambda p:p.centroid.x)
assert len(plots)==3
west,east,academic=sorted(plots,key=lambda p:p.area)[1],min(plots,key=lambda p:p.area),max(plots,key=lambda p:p.area)
campus=clean(union(plots))
lake=clean(Polygon(L['01现状河涌'][1]+L['01现状河涌'][0]).buffer(0).simplify(.22))
westwater=max(polygonize(union([LineString(s) for s in L['RIVER']])),key=lambda p:p.area)
# Water in the park between the dormitories is outside the campus plots.
canal=clean(Polygon(L['S-八涌堤线'][2]+L['S-八涌堤线'][3]).buffer(0).simplify(.6))
water=union([lake,westwater,canal])
park=Polygon([(-475,-275),(-443,-450),(-361,-666),(-306,-733),(-104,-750),(-150,-625),(-183,-497),(-192,-281),(-208,-255)])
def smooth(pts,steps=2):
    a=list(pts)
    for k in range(steps):a=[a[0]]+[at(u,v,t) for u,v in zip(a,a[1:]) for t in (.25,.75)]+[a[-1]]
    return a
roads=[]
def street(name,width,points,kind='lane',curves=False):
    ln=LineString(smooth(points,2) if curves else points).simplify(.1)
    roads.append((name,width,ln,kind))
    return ln

# Street spines follow the planning drawing, adjusted around the built plazas.
ch=street('挑战路 · 广工通道',12.1,[(95.8,-406.5),(95.8,67.1)],'cycle')
zx=street('知行大道',15,[(-240,154),(-164,173),(-86,127),(-8,85),(35,69),(80,67.1),(785,67.1)],'cycle',True)
cx=street('创新大道',10.2,[(359.6,-148.4),(359.6,548)],'axis')
street('环教北路',12,[(-508.5,-188.47),(-449.3,-199.1),(-389.41,-204.6),(-306,-210),(-199,-204),(-106,-190),(95.8,-148.4),(605,-148.4)],'main',True)
street('教学区东门',11.2,[(735,67.1),(840,67.1),(860,53)],'main',True)
street('环教路东段',12,[(604,-148.4),(643,-132),(758,-7),(765,3),(765,67.1),(803,67.1),(850,115),(886,156),(900,184),(902,208),(902,342),(890,368),(733,479),(623,538),(554,555),(480,556),(328,556),(282,565),(189,624),(110,602),(42,648),(-52,614),(-80,592),(-85,562),(-78,267),(-87,216),(-159,161)],'main',True)
street('环教路西段',10.6,[(-155,165),(-600,65),(-605,62),(-605,-38),(-622,-72),(-652,-100),(-686,-106)],'main',True)
street('环教西路',7.54,[(-508.5,-188.47),(-508.5,-120.),(-508.8,-57.),(-508.8,87.)])
street('西北门',7.46,[(-515.87,-229.61),(-509.4,-207.7),(-508.5,-198.),(-508.5,-188.47)],'main',True)
street('板球场北侧',6,[(-619,-58),(-509,-58)])
street('正门西侧',9,[(359.6,537),(359.6,681)])
street('正门东侧',8,[(489,555),(489,642)])
street('明德路',8.6,[(610,67),(610,542)])
# Reference 001 shows two planted courtyards where the drawing used to
# be interpreted as a continuous E–W vehicle lane through the plaza.
street('勤奋广场东侧',7.6,[(450.7,67.1),(450.7,171.5)])
street('广场林间步道',4.85,[(359.6,303.2),(440,303.2)],'walk')
for y in (149,229,309,389,468):
    street('研学路',7,[(610 if y==149 else 443 if y<380 else 359.6,y),(784 if y<250 else (900 if y<360 else (862 if y==389 else 750)),y)])
street('明德东路',6,[(784,67),(784,447)])
street('环教路支路',6,[(-138,-18),(95.8,-18)])
street('图书馆西侧',5,[(126,67),(126,110),(131,146),(149,171),(178,192),(223,199),(269,193),(293,153)],'walk',True)
street('湖滨道',3.8,[(102,67),(69,101),(68,168),(92,232),(137,264),(175,273),(213,303),(232,369),(238,414),(213,388),(188,397),(205,449),(225,520),(218,525),(197,465),(177,469),(168,501),(190,564),(173,551),(144,508),(123,519),(121,558),(78,563),(48,592),(12,589),(-4,559),(-9,506),(-60,470),(-82,470)],'walk',True)
street('湖西林道',3.2,[(52,75),(69,160),(78,289),(79,341),(80,411),(57,491),(4,534),(-85,543)],'walk',True)
street('林间小径',2.8,[(78,394),(101,395),(128,352),(205,299)],'walk',True)
street('林间小径',2.8,[(136,265),(124,356),(165,412),(173,477)],'walk',True)
# The west entrance reaches the second cross street. Its extension between
# the dorms is a courtyard, not a second exit onto Guang Gong No. 1 Road.
street('东苑二横路',10.5,[(-182.25,-406.5),(151.79,-406.5)],'main')
street('东六东七中庭',4.85,[(151.79,-406.5),(266.26,-406.5)],'lane')
street('东二东三中庭',3.55,[(266.26,-406.5),(345.78,-406.5)],'walk')
street('东苑一路',8,[(-13.75,-263),(-13.75,-596)])
street('东苑二路',6,[(151.8,-259),(151.8,-614)])
street('东苑三路',6,[(266.3,-312.6),(266.3,-503.9)])
street('东苑四路',5,[(383.5,-326),(383.5,-395.82)])
street('东苑环道',6,[(151.8,-577),(151.8,-603),(147,-634),(123,-635),(43,-635),(33,-632),(20,-597),(-18,-597),(-130,-597),(-141,-595),(-145,-582),(-161,-502),(-164,-406.5),(-172,-317),(-120,-291),(-30,-261),(104,-257),(216,-264),(261,-270),(282,-289),(335,-303),(378,-313),(383.5,-316),(383.5,-343),(383.5,-388.71),(382.27,-395.21),(378.8,-400.82),(261.2,-531.56),(213.8,-589.71),(204.7,-603.15),(191.03,-608.17),(151.8,-611)],'lane',True)
for i in (102,104,105,106,107,119,126,128):street('东苑支路',4.6,L['ROAD-CENTER'][i])
street('东七东八中庭',5.6,[(151.81,-455.34),(266.31,-455.34)],'lane')
street('东苑三横路',5,[(-25,-501.7),(-13.75,-501.7)])
# Use the curve beside East 8 and Dining 1. The last tangent follows
# the centre line across the plot boundary towards the outer street.
street('东苑三横路',10.4,[(-13.75,-502),(-5.99,-500.95),(1.76,-503.02),
       (257.47,-503.02),(264.81,-504.42),(271.13,-508.41),(293.24,-529.06)],'main')
street('东苑支巷',4.8,[(266.26,-455.46),(325.4,-455.46)])
street('东苑四横路',5.5,[(-14,-559),(151.8,-559)])
street('东苑一横路',4.6,[(151,-312.6),(266.3,-312.6)])
street('西苑横路',10,[(-1043.48,-406.5),(-487.8,-406.5)],'main')
street('西区东门',10,[(-487.8,-406.5),(-465.39,-406.5)],'lane')
street('西苑一路',9.5,[(-581.39,-612.39),(-581.35,-406.5),(-581.35,-311.)])
street('西苑三路',7,[(-872,-406.5),(-872,-545),(-884,-545)])
street('西苑二路',6,[(-713.45,-236),(-713.45,-406.5),(-711.61,-501.72),(-711.61,-549.25)])
street('西二西三中庭',7.5,[(-978,-502),(-464,-502)])
for i in (86,87,89,91,92,93,94,95,315):street('西苑支路',4.8,L['ROAD-CENTER'][i])
# End the western service loop at West Garden Road 2. The final
# drawing alternative runs beyond the current end of West Garden Road 1.
street('西苑支路',4.8,L['ROAD-CENTER'][301][:-8]+[(-713.45,-236.)])
street('西苑支路',4.8,[(-487,-417),(-489,-406.5)])
street('西苑支路',4.8,[(-762,-455),(-713,-455)])
street('西苑林荫道',3.2,[(-922,-322),(-864,-338),(-798,-327),(-750,-327),(-747,-265),(-786,-264),(-830,-283),(-935,-287)],'walk',True)
street('西苑横路支路',4.8,[(-713,-311),(-581,-311)])
# West 3 Dining has an internal footway, not a through street. The west
# district boundary and green strip intervene before the middle ring road.
DINING_WALK=[(-581.35,-311.),(-572.17,-300.26),(-555.85,-285.25),
             (-532.04,-287.96),(-509.88,-300.53),(-500.79,-308.44),
             (-494.09,-320.54),(-491.95,-345.21),(-490.112,-369.497),
             (-490.373,-392.13),(-491.47,-398.81),(-492.47,-406.5)]
street('西三饭堂环廊外步道',4.18,DINING_WALK,'walk',True)
# Context roads immediately surrounding the site.
mid=street('大学城中环西路',25,[(-883,-47),(-777,-119),(-633,-194.61),(-584.45,-210.47),(-541.25,-223.03),(-514.78,-229.75),(-467.42,-238.57),(-419.58,-244.34),(-398.15,-245.68),(-312,-247),(-166,-236),(13,-214),(107,-212),(216,-220),(369,-255),(506,-315),(531,-335)],'ring',True)
street('大学城外环西路',25,[(-210,668),(-60,699),(100,712),(246,703),(404,671),(566,612),(745,515),(1060,298)],'ring',True)
street('广工一路',13.5,[(157,-675),(293.24,-529.06),(490.85,-317.51),(613.76,-185.92),(1074,298)],'outer')
street('广工二路',10.2,[(-103,-758),(-147.7,-628.45),(-166.17,-572.8),(-178.53,-507.22),(-182.2,-463.43),(-182.25,-406.5),(-182.4,-381.5),(-186.71,-336.68),(-195.05,-292.44),(-215,-231)],'outer',True)
street('国医东路',10.2,[(-395,-604),(-421.2,-547.76),(-437.6,-505.11),(-451.55,-461.58),(-465.39,-406.5),(-478.21,-327.25),(-483.05,-236.01)],'outer',True)
street('国医西路',11,[(-951,-629),(-1009.8,-547.43),(-1030.86,-490.68),(-1042.25,-428.04),(-1043.48,-406.5),(-1042.19,-365.93),(-1032.93,-312.63),(-1010,-249),(-919,-128),(-852,-60)],'outer',True)
street('康陵路',10.6,[(-955,-626),(-836,-576),(-723,-569),(-601.62,-607.24),(-578.62,-612.96),(-512.73,-619.74),(-456.18,-615.91),(-395,-604)],'outer',True)
street('大学城内环西路',20,[(-108,-759),(5,-708),(91,-679),(157,-675)],'ring',True)
street('南亭村大街',9.5,[(-854,-64),(-829,9),(-821,119),(-802,145),(-693,84),(-611,90),(-198,181),(-145,202),(-106,259),(-110,397),(-184,674)],'outer',True)
street('湖心步桥接线',3,[ (168,501),(187,516),(202,536),(232,526)],'walk',True)
street('环场步道',3.7,[(-700+95*cos(t),-11+95*sin(t))for t in seq(-pi/2,3*pi/2,76)],'walk')
street('体育馆南路',4.5,[(-509,-58),(-387,-58),(-384,23),(-384,111)],'walk')
street('体育区步行道',3.2,[(-138,-18),(-137,115),(-171,159)],'walk',True)
street('图书馆北侧',4.8,[(126,89),(325,89),(359,89)],'walk')
outer=union([s.buffer(w/2+6) for name,w,s,k in roads if k in ('outer','ring')])
base=clean(union([outer,campus,park,rect(-365,-275,-193,-233),rect(-504,-338,-435,-224),rect(-235,-385,-144,-238),path([(96,-265),(96,-160)],80)]).buffer(26,quad_segs=5).buffer(-20,quad_segs=5).simplify(.65))
base=clean(union([Polygon(g.exterior) for g in parts(base)]))
water=clean(water.intersection(base.buffer(-.45)).simplify(.26))
# North crossings are constrained by both banks on the 2024 nadir view.
# Share endpoints with the plan, the desktop walking surface and UE limits.
footbridges=[((105.,231.),(139.,207.)),((206.,284.),(235.,261.)),
             ((231.,526.),(285.,526.)),((277.,602.),(364.,602.))]
built=[];reserved=[];plazas=[];plantbeds=[];talltrees=[];shrubs=[];pois=[]
# The exclusion polygons are reused by the planting pass and the plan QA.
def register(p):
    built.append(p)
def reserve(p):
    reserved.append(p)
def paved(p):
    plazas.append(p)
def bed(p):
    plantbeds.append(p)
def tree(x,y,kind='broad',size=1,z=0):
    talltrees.append((x,y,kind,size,z))
def hedge(x,y,size=1,z=0):
    shrubs.append((x,y,size,z))
