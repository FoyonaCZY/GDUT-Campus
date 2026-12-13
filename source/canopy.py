"""Branch sprays and bent leaf normals shared by the three renderers.

One RGBA atlas contains four independent silhouettes. Each cluster is made
from thin, bowed surfaces. No opaque hulls or camera-facing billboards.
"""
from array import array
from math import sin,cos,pi,sqrt
from random import Random
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from geometry import at,seq,tint
from textures import folder,materials

ATLAS='banyan_v2.png'

def paint():
    materials['sprig']={'name':'小叶榕枝叶','double':True,'cut':True,'tex':ATLAS,'rough':.83}
    if (folder/ATLAS).is_file():return
    side=768
    image=Image.new('RGBA',(2*side,2*side))
    for quadrant in range(4):
        rng=Random(17633+quadrant)
        sub=Image.new('RGBA',(side,side),(159,171,146,0))
        pen=ImageDraw.Draw(sub)
        def leaf(x,y,a,l,light):
            u=cos(a);v=sin(a)
            x+=l*.43*u;y+=l*.43*v
            if abs(x-side*.5)>side*.478-l or abs(y-side*.5)>side*.478-l:return
            w=rng.uniform(.132,.245)*l
            bend=rng.uniform(-.45,.45)*w
            def p(t,d):return x+l*u*t-v*(w*d+bend*t*t),y+l*v*t+u*(w*d+bend*t*t)
            z=rng.uniform(.82,1.16)*light
            c=rng.uniform(.87,1.08)
            def col(k):return tuple(min(255,int(k*z*t)) for t in (198*c,207,178*c))+(255,)
            a0=p(-.58,0);a1=p(.59,.04)
            pen.polygon([a0,p(-.33,-.7),p(-.06,-.90),p(.23,-.65),a1,p(.08,0.)],col(.86))
            pen.polygon([a0,p(-.41,.5),p(-.07,1),p(.21,.75),a1,p(.08,0.)],col(1.08))
            if l>22:
                pen.line((a0,p(.08,0.),a1),fill=col(1.16),width=1)
        def twig(x,y,angle,l,depth,light):
            x1=x+l*cos(angle);y1=y+l*sin(angle)
            dist=sqrt((x1-side/2)**2+(y1-side/2)**2)
            if dist>side*.451:return
            pen.line((x,y,x1,y1),fill=(109,106,91,255),width=depth+1)
            if depth:
                for k in range(1+(depth>=2)):
                    t=.47+k*.23
                    a=angle+rng.choice([-1,1])*(.7+k*.36)
                    leaf(*at((x,y),(x1,y1),t),a,rng.uniform(15,26),light*.92)
                for sign in (-1,1):
                    t=rng.uniform(.48,.83)
                    twig(*at((x,y),(x1,y1),t),angle+sign*rng.uniform(.48,1.24),
                         l*rng.uniform(.64,.81),depth-1,min(1.04,light+.041))
                twig(x1,y1,angle+rng.uniform(-.53,.53),l*rng.uniform(.59,.86),depth-1,min(1.12,light+.095))
            else:
                n=rng.choice((7,8,9))
                for k in range(n):
                    t=k/(n-1)
                    a=angle+rng.uniform(.45,1.49)*(1 if k%2 else -1)
                    leaf(*at((x,y),(x1,y1),t),a,rng.uniform(15,34),light*(.92+t*.18))
                leaf(x1,y1,angle,rng.uniform(17,26),light*1.17)
        count=[13,15,13,12][quadrant]
        mid=(side*.5+rng.uniform(-15,18),side*.5+rng.uniform(-12,25))
        # Overlapping branches leave open pockets, both along the perimeter
        # and inside the crown. Clamped margins prevent atlas bleed at distance.
        for j in range(count):
            a=j*2.39996+rng.uniform(-.56,.56)
            length=rng.uniform(80,137)
            twig(mid[0]+rng.uniform(-31,32),mid[1]+rng.uniform(-26,29),a,length,3,.735)
        for j in range(14):
            a=j*2.39996+rng.uniform(-.44,.44)
            twig(mid[0]+cos(a)*rng.uniform(48,191),mid[1]+sin(a)*rng.uniform(0,135),
                 a+rng.uniform(-2,2),rng.uniform(39,82),2,rng.uniform(.75,1.06))
        image.paste(sub,(side*(quadrant%2),side*(quadrant//2)))
    image.save(folder/ATLAS,optimize=True)

def sprays(m,o,d,c,rng,n=12):
    x,y,z=o;w,b,h=d
    angle=rng.uniform(0,2*pi)
    phase=rng.randrange(4)
    buf=m.batches['sprig']
    if not hasattr(buf,'leaf_normals'):buf.leaf_normals=array('f')
    for i in range(n):
        a=i*2.39996+angle+rng.uniform(-.27,.27)
        p=rng.uniform(-.65,1.22)
        radial=rng.uniform(.29,.78)
        if i<2:radial=.1
        if i==0:p=1.39
        if i==1:p=-.39
        nav=a+rng.uniform(-.4,.4)
        cx=x+w*cos(a)*radial*cos(p)
        cy=y+b*sin(a)*radial*cos(p)
        cz=z+h*sin(p)*radial
        # A little irregularity prevents radial symmetry and straight seams.
        width=w*rng.uniform(.59,1.05);height=h*rng.uniform(.73,1.18)
        tilt=p*.72+rng.uniform(-.5,.56)
        if i==0:tilt=1.38
        u=(-sin(nav),cos(nav),0.)
        v=(-cos(nav)*sin(tilt),-sin(nav)*sin(tilt),cos(tilt))
        face=(cos(nav)*cos(tilt),sin(nav)*cos(tilt),sin(tilt))
        quad=(phase+i)%4
        shift=(quad%2,quad//2)
        points=[];uv=[]
        # Five vertices share a curved tangent field across four triangles.
        for k,(t,q) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1),(0,0)]):
            bump=0 if k<4 else min(width,height)*.19
            points.append(tuple(base+width*t*u[j]+height*q*v[j]+bump*face[j] for j,base in enumerate((cx,cy,cz))))
            uv.append(((shift[0]+.5+.484*t)/2,(shift[1]+.5-.484*q)/2))
            # Blend a lighting normal from the main crown and the local tuft.
            pos=points[-1]
            nx=pos[0]*.114+face[0]*.39+u[0]*t*.56+v[0]*q*.35
            ny=pos[1]*.114+face[1]*.39+u[1]*t*.56+v[1]*q*.35
            nz=.84+v[2]*q*.36+sin(p)*.51
            leng=sqrt(nx*nx+ny*ny+nz*nz)
            buf.leaf_normals.extend((nx/leng,nz/leng,ny/leng))
        # More luminous at the top, deeper and less saturated at the base.
        gain=rng.uniform(1.07,1.47)+.12*sin(p)
        along=(.95 if i<2 else 1.)
        buf.add(points,(0,1,4,1,2,4,2,3,4,3,0,4),tint(c,gain*along),uv)
