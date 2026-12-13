"""Only visual context beyond the playable plots, never navigable geometry.
Footprints/river/centre lines are a separate ODbL dataset. See data/NOTICE.md.
Inferred storeys, vegetation and wall details are illustrative.
"""
from collections import defaultdict
import json
from math import atan2,cos,sin,hypot,ceil
from pathlib import Path
from random import Random
from PIL import Image,ImageDraw
import numpy as np
from shapely import prepare
from shapely.ops import unary_union
from layout import (base,parts,edges,water,Point,LineString,Polygon,Mesh,rect,clean,at,perp,
                    offset,seq,tint,dil,frame)
from textures import folder,materials
from canopy import sprays

LAYER='12 校外远景'

def ground_mosaic():
    # Muted low-frequency variations give the distant river margins and
    # the wooded campus perimeter a different scale from a close-up lawn.
    rng=np.random.default_rng(1552)
    a=np.zeros((1536,1536),np.float32)
    for count,w in [(8,22),(31,15),(96,10),(204,8),(713,7)]:
        t=rng.normal(0,1,(count,count)).astype('f4')
        a+=w*np.asarray(Image.fromarray(t).resize((1536,1536),Image.Resampling.BICUBIC))
    b=np.clip(a,-42.,46.)
    arr=np.stack([111+b,127+b*.85,87+b*.66],axis=-1)
    Image.fromarray(arr.astype('u1')).save(folder/'distant_soil.jpg',quality=89)
    materials['outerland']=dict(name='周边草木',tex='distant_soil.jpg',rough=.96)

def facade():
    # Six bays and five storeys. Only needed at long distance.
    pic=Image.new('RGB',(768,640),'#c5c7c3')
    p=ImageDraw.Draw(pic)
    rng=Random(321)
    for i in range(5):
        top=i*128
        p.rectangle((0,top,767,top+8),'#969992')
        p.rectangle((0,top+120,767,top+127),'#e2e4df')
        for j in range(6):
            x=j*128
            shade=rng.choice(('#839197','#789099','#646e73','#6b8086','#626e72'))
            p.rectangle((x+13,top+20,x+113,top+94),'#505a5f')
            p.rectangle((x+19,top+25,x+109,top+89),shade)
            if rng.random()<.33:p.rectangle((x+20,top+28,x+56,top+87),'#aab0ae')
            p.rectangle((x+60,top+20,x+64,top+92),'#b8c6c7')
            p.rectangle((x+15,top+19,x+113,top+26),'#424e53')
            p.rectangle((x+12,top+91,x+114,top+99),'#e7e4df')
            if rng.random()<.49:p.rectangle((x+88,top+79,x+125,top+106),'#b7b8b5')
    pic.save(folder/'distant.jpg',quality=89)
    materials['distant']=dict(name='街区窗带',tex='distant.jpg',rough=.79)

def ring(pts):return [(x/2,y/2) for x,y in pts]

def short_trees(sc):
    rng=Random(12902)
    out=[]
    for i in range(3):
        m=Mesh('12 街区乔木','校外树种 '+str(i))
        m.pole(0,0,-.14,.27,5.85,'534d3e',5,.145)
        for k in range(3):
            t=k*2.1+i
            sprays(m,(1.92*cos(t),1.65*sin(t),5.54+k*.6),(3.85,3.65,3.05),
                   ['536c40','4b653e','45673c'][i],rng,6)
        out.append(sc.finish(m,True))
    return out

def add_surroundings(sc):
    data=json.loads(Path('data/surroundings.json').read_bytes())
    assert data['license']=='ODbL-1.0'
    facade()
    ground_mosaic()
    rng=Random(3094)
    # The open data is kept outside the original campus. Actor and player
    # limits still use the original campus perimeter in all three clients.
    field=rect(-3300,-2870,3300,2790)
    waters=clean(unary_union([Polygon(ring(r[0]),[ring(loop)for loop in r[1:]]).buffer(0)
                             for r in data['water']]).intersection(field))
    land=clean(field-base.buffer(-.45)-waters)
    paved=[]
    streets=[]
    for width,line in data['roads']:
        g=LineString(ring(line)).simplify(.47)
        if g.is_empty or base.contains(g):continue
        paved.append(g.buffer(width*.52,cap_style=2,join_style=2,mitre_limit=1.55))
        if width>=6:streets.append(g)
    network=clean(unary_union(paved)-base.buffer(-.15))
    m=Mesh(LAYER,'岛岸和街区底色')
    m.poly(land,-.41,'d1d8d8','outerland',1327)
    m.poly(clean(waters-base.buffer(-.31)),-.85,'4b6d6d','water',81)
    m.poly(network,-.295,'7b8080','asphalt',26)
    m.poly(clean(network.buffer(1.24,quad_segs=1)-network-base),-.31,'a6a595')
    m.poly((waters.buffer(3)-waters)&land,-.35,'ada582')
    sc.finish(m)
    # Spatial batching keeps the far bank and the village independently cullable.
    batches=defaultdict(list)
    bounds=base.buffer(3.25)
    prepare(bounds)
    for height,pts in data['buildings']:
        p=Polygon(ring(pts)).buffer(0)
        if p.area<12 or bounds.intersects(p):continue
        if height<=0:
            village=p.area<255
            floors=rng.choice([3,4,4,5,5,6,6,7] if village else [3,4,5,5,6,6,7,8,9])
            if p.area>3300:floors=rng.choice([3,4,5,6])
            height=floors*3.19+rng.uniform(-.52,.52)
        height=max(3.5,min(95,height))
        x,y=p.centroid.coords[0]
        if abs(x)<1200 and abs(y)<900 and p.area<480 and not p.disjoint(waters):continue
        key=(int(x//635),int(y//540))
        batches[key].append((p,float(height),x,y))
    built=[]
    count=0
    for key,batch in sorted(batches.items()):
        m=Mesh(LAYER,'周边楼群 %d %d'%key)
        for p,h,x,y in batch:
            count+=1
            built.append(p)
            tone=rng.choice(['d4d1c8','c5bcae','c6b2a2','ccad97','c2c5c0','a9b0b1','b0a69c','beb8b0','acb2ac','ccb7a6'])
            roof=rng.choice(['888886','8b918f','91928b','93918c','9a948e'])
            floors=max(1,round(h/3.25))
            for a,b,span,n in edges(p):
                if span>3.45:
                    m.wall(a,b,-.68,h+.66,tone,'distant',max(.166667,round(span/3.25)/6),floors/5,0,.0)
                else:m.wall(a,b,-.68,h+.66,tone)
            m.poly(p,h-.021,roof)
            if p.area>670 and hypot(x,y)<1420:
                m.prism(frame(p,.235),h-.021,.6,tone)
                if p.contains(Point(x,y).buffer(3.6)):
                    m.box(x,y,h,5,3.6,rng.uniform(1.3,3.),'a09c90','b0aba2')
        sc.finish(m)
    blocked=unary_union([bounds,waters,network,*built]).buffer(1.6,quad_segs=2)
    prepare(blocked)
    nursery=short_trees(sc)
    spots=set()
    def canopy(x,y,s):
        cell=round(x/5.4),round(y/5.4)
        if cell in spots or blocked.intersects(Point(x,y)):return
        sc.place(rng.choice(nursery),'12 街区乔木','校外树丛',x,y,-.43,rng.uniform(-3.14,3.14),s,round(s*rng.uniform(.94,1.22),3))
        spots.add(cell)
    for g in streets:
        for t in np.arange(6,g.length-2,18.5):
            a=g.interpolate(t).coords[0]
            if hypot(*a)>1650:continue
            b=g.interpolate(t+1).coords[0]
            canopy(*offset(a,perp(a,b),rng.choice([-7.2,7.2])),rng.uniform(.89,1.42))
    for t in np.arange(0,base.exterior.length,6.8):
        a=base.exterior.interpolate(t).coords[0]
        b=base.exterior.interpolate(t+.84).coords[0]
        for side in (-1,1):
            canopy(*offset(a,perp(a,b),side*rng.uniform(4.4,17.7)),rng.uniform(.88,1.58))
    for side in parts(waters):
        e=side.exterior
        if e.length<155:continue
        for along in np.arange(.44,e.length-5,11.8):
            a=e.interpolate(along).coords[0]
            if hypot(*a)>1515 or hypot(*a)<425:continue
            b=e.interpolate(along+.91).coords[0]
            for sign1 in (-1,1):
                canopy(*offset(a,perp(a,b),sign1*rng.uniform(3.5,14.)),rng.uniform(1.,1.58))
    for i in range(5800):
        x,y=rng.uniform(-1350,1380),rng.uniform(-1060,1180)
        if abs(x)<600 and abs(y)<506:continue
        if rng.random()<.37 and y<515:continue
        canopy(x,y,rng.uniform(.96,1.61))
    print('Off-campus context',count,'building shells',len(spots),'tree groups')
