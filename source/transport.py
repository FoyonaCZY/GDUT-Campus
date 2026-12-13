"""Small-scale wheel, frame and body geometry for parked vehicles."""
from geometry import *
def bicycle(sc,c,variant):
    m=Mesh('11 单车与停车','自行车')
    rubber='343a3a';silver='b9c4bb'
    def tube(x,z,X,Z,r,color,y=0.,Y=None):
        m.rod((x,y,z),(X,y if Y is None else Y,Z),r,color,5)
    for x in (-.555,.555):
        for i in range(24):
            t=i*pi/12;u=t+pi/12
            def ring(angle,r,y):return (x+cos(angle)*r,y,.331+sin(angle)*r)
            # Rounded dark tyre, silver rim and crossing spokes.
            for sign1 in [-1,1]:
                m.face([ring(t,.332,0),ring(u,.332,0),ring(u,.312,.024*sign1),ring(t,.312,.024*sign1)],rubber,'fabric')
                m.face([ring(t,.312,.024*sign1),ring(u,.312,.024*sign1),ring(u,.296,.016*sign1),ring(t,.296,.016*sign1)],silver,'fabric')
            if i%2==0:
                tube(x-.296*cos(t/2),.33-.296*sin(t/2),x+.296*cos(t/2),.33+.296*sin(t/2),.0032,'8d9a9b',.014,-.014)
        tube(x,.332,x,.332,.046,'747b7a',-.084,.084)
    for a,b in [((-.55,.33),(-.165,.743)),((-.206,.855),(-.047,.267)),((-.55,.33),(-.047,.267)),
                ((-.047,.267),(.375,.723)),((.375,.723),(-.135,.60 if variant%2 else .445)),((.55,.33),(.32,1.01))]:
        tube(*a,*b,.024,c)
    m.box(-.21,0,.843,.257,.165,.058,'282f30')
    tube(-.051,.276,-.051,.276,.118,'5c6968',-.052,.052)
    for j in [-1,1]:
        tube(-.04,.27,-.04+j*.15,.27,.016,'848a89',.09*j)
        m.box(-.04+j*.15,.15*j,.271,.082,.122,.029,rubber)
        tube(.32,1.01,.26,1.01,.018,silver,0,.233*j)
        tube(.26,1.01,.218,1.028,.024,rubber,.233*j,.312*j)
        tube(.46,.667,.67,.667,.018,'606764',.162*j)
        tube(.46,.667,.42,.873,.014,'505854',.162*j,.192*j)
        tube(.67,.667,.714,.873,.014,'505854',.162*j,.192*j)
        tube(.42,.873,.714,.873,.019,c,.192*j)
    for j in range(6):
        x=.44+j*.048
        tube(x,.684,x,.867,.006,'495960',-.179)
        tube(x,.684,x,.867,.006,'495960',.179)
    m.box(.566,0,.665,.30,.345,.031,'405055')
    m.box(.712,0,.813,.024,.38,.099,c)
    m.box(.712,0,.72,.024,.38,.063,'474f52')
    tube(.714,.876,.714,.876,.012,'404446',-.182,.182)
    tube(-.34,.31,-.32,.015,.014,'777674',-.04,-.185)
    return sc.finish(m,True)

def car(sc,c,variant):
    m=Mesh('11 单车与停车','轿车')
    glass='445862'
    # Side sections run from the rounded boot over the cabin to the bonnet.
    sections=[(-2.245,.67,.44,.63),(-2.16,.85,.32,.84),(-1.72,.92,.25,.95),
              (-1.56,.945,.23,1.024),(-.96,.941,.219,1.415),(-.66,.938,.217,1.47),
              (.43,.947,.22,1.466),(.82,.943,.22,1.299),(1.39,.944,.228,.925),
              (1.995,.903,.25,.836),(2.18,.837,.275,.69),(2.247,.692,.316,.594)]
    rows=[]
    extra=.162 if variant in (1,2,5) else 0
    for x,w,z,h in sections:
        high=1 if h>1.15 else 0
        h+=high*extra
        profile=[(-w*.84,z),(-w,z+.135),(-w,min(h-.089,.827)),(-w*.942,min(h-.055,.946)),
                 (-w*(.74 if high else .94),h-.022),(-w*.55,h),(0,h+.019),
                 (w*.55,h),(w*(.74 if high else .94),h-.022),(w*.942,min(h-.055,.946)),
                 (w,min(h-.089,.827)),(w,z+.135),(w*.84,z)]
        rows.append([(x,y,v)for y,v in profile])
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(13):
            win=(4<=i<=9 and j in (3,7)) or (i in (4,9) and 3<=j<=7)
            m.face([a[i-1],b[i-1],b[i],a[i]],glass if win else c,'fabric')
    for i in [0,-1]:
        for j in range(1,12):m.face([rows[i][0],rows[i][j],rows[i][j+1]],'3a4445','fabric')
    for s in (-1,1):
        m.rod((-.22,s*.9,.917),(-.22,s*.716,1.48+extra),.045,'353d3f',5)
        m.box(.979,s*.97,.952,.24,.191,.114,c)
        m.box(.853,s*.971,.95,.015,.16,.079,'889fa8')
        for x in [-.946,.036]:
            m.box(x,s*.948,.762,.158,.024,.035,'adb5b5')
            m.rod((x-.109,s*.946,.329),(x-.109,s*.945,.873),.006,'404649',4)
        for k in (-1,1):
            x=k*1.438
            m.rod((x,s*.779,.356),(x,s*.995,.356),.352,'2b3038',18)
            m.rod((x,s*.995,.356),(x,s*1.002,.356),.233,'a3acad',14)
            for i in range(5):
                a=2*pi*i/5
                m.rod((x,s*1.007,.356),(x+.21*cos(a),s*1.007,.356+.21*sin(a)),.024,'535b62',4)
            m.box(k*2.185,s*.584,.622,.124,.37,.114,'faf8e9' if k>0 else 'b64e3f')
        m.box(s*2.242,0,.46,.061,.44,.137,'48636f')
    return sc.finish(m,True)
