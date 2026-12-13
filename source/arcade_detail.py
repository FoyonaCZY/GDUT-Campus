"""Details along the two levels of the West 6 arcade, in metres.

The open aisle runs between the drink cabinets and a grey panel wall.
Contents of the cases and boxes are illustrative, with a shared label atlas.
"""
from math import sin,cos,pi
from geometry import seq
from shop_fittings import turned
from street_surfaces import PORCELAIN,STOCK

def ticket(m,i,points):
    # Columns have mirrored U because faces wind towards local +Y.
    m.tile(points,'ffffff',STOCK,-.122,.496,(i%8+1)/8-.0015,(i//8)/2+.002)

def wrap(m,x,y,z,r,h,i):
    for j in range(5):
        a=.106+2.93*j/5;b=a+2.93/5
        face=[(x+r*cos(t),y+r*sin(t),z+dz)for t,dz in ((a,0),(b,0),(b,h),(a,h))]
        m.tile(face,'f8f5ef',STOCK,-.0244,.496,(i%8+1)/8-.0015-j*.0244,(i//8)/2+.002)

def drinks(m,ids,bottle):
    for k,i in enumerate(ids):
        x=(k-2.5)*.078
        if bottle:
            glass=['85abbe','8eae8c','ae7660','ebe6da'][i%4]
            turned(m,x,0,[(.028,.001),(.035,.018),(.035,.148),(.031,.168),(.015,.19),
                          (.014,.204),(.016,.205),(.016,.22)],
                   [glass,glass,glass,glass,'b4ced7','dfdbcf','dfd8bd' if i%2 else 'b9483b'],9)
            wrap(m,x,0,.044,.0358,.097,i)
        else:
            turned(m,x,0,[(.026,0),(.031,.008),(.033,.017),(.033,.122),(.03,.134),
                          (.031,.135),(.031,.139)],['808b8a','b1beb8','a3b0ae','909f97','cccbc9','dee0db'],9)
            wrap(m,x,0,.014,.0337,.112,i)
            m.box(x,0,.14,.009,.021,.0025,'747a76')

def cold_soda(m):drinks(m,(2,2,6,6,10,10),True)
def cold_fruit(m):drinks(m,(0,0,1,1,7,7),True)
def cold_tea(m):drinks(m,(4,4,8,8,13,13),True)
def cold_cans(m):drinks(m,(1,1,1,6,6,6),False)
def cold_coffee(m):drinks(m,(14,14,11,11,2,2),False)

def retail_case(m,green):
    c='247855' if green else 'b52a36'
    m.box(0,0,.002,.374,.287,.2,'dedfd8')
    for y in (.143,-.143):
        m.box(0,y,.036,.38,.006,.116,c)
        m.box(-.093,y,.099,.137,.011,.014,'f4edc9')
    for k in (-.156,-.092,-.03,.03,.092,.156):
        for y in (-.091,0,.091):
            m.pole(k,y,.202,.024,.022,'aed2d2',7,.014)
            m.pole(k,y,.223,.014,.015,'ecedee' if green else c,7)
    for t in (-.13,.119):m.box(t,.148,.021,.013,.007,.156,'d4d8cc')
    m.box(0,.149,.065,.119,.009,.041,'dcd8c3')

def water_red(m):retail_case(m,False)
def water_green(m):retail_case(m,True)

def open_box(m):
    # The survey shows opened boxes and a loose flap over the drain.
    m.box(0,0,.008,.385,.342,.011,'98754f')
    for side in (-1,1):
        m.box(.188*side,0,.015,.012,.346,.338,'a98058')
        m.box(0,.166*side,.015,.375,.011,.338,'af895f')
        m.box(.188*side,0,.351,.013,.346,.003,'d2b78c')
        for k in range(5):
            m.box(.196*side,-.067+k*.012,.093,.004,.006,.047,'544734')
        m.box(.196*side,.047,.104,.004,.077,.103,'e2dac9')
        m.box(.196*side,.045,.159,.006,.016,.197,'d7b78a')
    m.face([(.191,-.172,.35),(.191,.172,.35),(.266,.172,.249),(.277,-.155,.229)],'b59066')
    for j in range(3):
        for k in range(3):
            x=(k-1)*.105;y=(j-1)*.094
            h=.054+.031*((k+j*2)%4)
            m.pole(x,y,.107,.061,h,'ebe6dc',7,.05)
            m.pole(x,y,.107+h,.049,.044,'f2f0e6',6,.016)

def cooler(f,x,index):
    # Back, interior, plinth and front doors. Keep all the merchandise inside
    # the glass. The case front used to overlap the full-width solid shelf.
    f.block(x,-.086,.036,1.108,.536,2.042,'959e9c',True)
    f.block(x,.377,.035,1.109,.453,.117,'485251',True)
    f.block(x,.374,1.899,1.106,.507,.195,'c7cfce',True)
    f.block(x,.189,.147,1.067,.023,1.753,'b4cbd4',mat='冰柜柜面')
    for s in (-1,1):
        f.block(x+s*.545,.387,.111,.028,.439,1.877,'b6c0bd',True)
        f.block(x+s*.496,.592,.161,.022,.022,1.738,'c2dfe9',mat='冰柜柜面')
        f.glow(x+s*.484,.566,.172,.011,.024,1.712,False)
        for n in range(3):
            f.block(x+s*.532,.653,.294+n*.719,.037,.037,.084,'596463',mat='extrusion')
    stock=(cold_soda,cold_fruit,cold_tea,cold_cans,cold_coffee)
    for j in range(6):
        z=.176+.279*j
        f.block(x,.386,z,1.058,.363,.016,'c5c9c7',mat='extrusion')
        f.block(x,.562,z-.013,1.056,.017,.031,'cbd4d4')
        for k in (-1,1):
            item=stock[(j+2*index+(k+1)//2)%len(stock)]
            f.fit(item,x+.25*k,.488,z+.018,height=1.12 if j<3 else 1.015)
            f.block(x+.30*k,.574,z-.007,.081,.004,.021,'eece72' if (index+j)%3==1 else 'efefda')
    for s in (-.532,0.,.532):
        f.block(x+s,.625,.119,.034,.062,1.814,'738481',mat='extrusion')
        f.block(x+s-.011,.657,.129,.004,.009,1.786,'b4bcb9')
    for side in (-1,1):
        u=x+.266*side
        f.pane(u,.628,.151,.513,1.742,True)
        a=x+.061*side
        for z in (.681,1.226):f.block(a,.673,z,.021,.079,.024,'525f5e')
        f.block(a,.712,.684,.021,.023,.563,'485352',mat='extrusion')
    f.block(x,.64,1.933,1.096,.059,.16,'d5e1ea',mat='冰柜柜面')
    f.glow(x,.598,1.874,.959,.053,.031,False)
    for j in range(6):f.block(x-.386+j*.154,.655,.057,.127,.006,.016,'262f32')
    f.block(x,.675,1.96,.276,.008,.041,'8e4b47')
    for j in range(4):f.block(x-.19-.018*j,.676,1.957,.011,.01,.06,'348a73')
    if index in (0,4):f.fixture(x,.87,1.916,False)

def aisle(m,d,left,right,edge,top,low):
    # Individual scratched steel plates at the drain, with a stone border.
    lo=left+2.826;hi=right-2.826
    m.wall((right,edge+.225),(left,edge+.225),low,top-low,'f7f8fe',PORCELAIN,(right-left)/5.682,1.)
    d.box((lo+hi)*.5,edge+.247,low+.008,hi-lo,.044,.031,'747d78')
    for x in seq(lo+.088,hi-.088,round((hi-lo)/.874)):
        d.box(x,edge+.515,low+.021,.006,.305,.005,'505657')
        for side in (-1,1):d.pole(x+.014,edge+.515+side*.126,low+.022,.007,.003,'adb1a7',6)
    # Green painted rail uses a pair of flat cheeks either side of the pipes.
    # The flat section, small welded rings and base plates are visible up close.
    for j,x in enumerate(seq(left,right,14)):
        shade=('527464','72937c','618574')[j%3]
        m.box(x,edge+.087,top+.005,.047,.148,1.14,shade)
        for dx in (-.034,.034):
            d.box(x+dx,edge+.088,top+.036,.011,.154,1.105,'6e947c')
            for k in range(4):
                z=top+.183+k*.316
                d.rod((x+dx-.009,edge+.087,z),(x+dx+.009,edge+.087,z),.0565,
                      '526655' if k%3 else '777568',10)
        d.box(x,edge+.086,top+.031,.179,.213,.043,'628270')
        for t in (-.066,.066):d.pole(x+t,edge+.15,top+.052,.014,.011,'788578',7)
    # A folded stack rests on the ledge. Empty cartons remain against the wall.
    for side in (-1,1):
        for j in range(6):
            d.box(-622.88+side*.277+.028*cos(j),edge+.128,top+.102+j*.009,
                  .518,.318,.007,'b48f63' if j%2 else 'd1b38a',angle=.036*j*side)
    for j,x in enumerate((-616.461,-616.916,-623.772)):
        d.fitting(open_box,x,edge+.451,low+.026,.032*(j-1))
    for j in range(3):d.fitting(water_green,-626.122,edge+.43,low+.024+j*.243,.033*j)
    d.fitting(water_red,-625.72,edge+.445,low+.02,-.064)
    # Restrained rust at seams on the top rail, outside the clear walking strip.
    for x in seq(left+.24,right-.34,17):
        d.rod((x,edge+.087,top+1.131),(x+.025,edge+.087,top+1.131),.046,'6e806d',10)

def entry_stock(f):
    # Alternating shrink-wrapped packs, the red stacks and a narrow hanging rack.
    for row in range(3):
        for side in (0,1):
            f.fit(water_green,-3.091+side*.406,-.197,.093+row*.24,(-1)**row*.044)
    for i in range(3):
        f.fit(water_red,-2.445,.376,.029+i*.238,rotation=.027*i)
    for ix in range(4):
        u=-2.521+.19*ix
        for j in range(3):
            v=.084+.035*sin(ix*1.731+j)
            f.block(u,v,.978+j*.207,.161,.048,.207,('799a4a','bf7045','548446','ba4930')[ix],rotation=.046*cos(ix*j))
            f.block(u,v+.031,1.043+j*.207,.114,.011,.056,'ebd49d')
    for k in range(5):
        f.block(-3.969,-1.107,.1+k*.414,2.156,.356,.029,'d3ccba')
        for j in range(4):f.fit((cold_cans,cold_fruit,cold_soda)[(j+k)%3],-4.692+.488*j,-.987,.131+k*.414)
    f.block(-4.688,-.054,1.309,1.092,.012,.139,'427f78')
