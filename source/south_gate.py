"""South plaza: stepped beds and four separate flights with level rests.

Dimensions follow the mapped deck edges. Riser count and railing spacing
are estimates from the front elevation and the stone-side approach.
"""
from math import sin,cos,pi
from geometry import seq,tint
from layout import reserve,rect

LOW=.192
HIGH=5.55
FOOT=597.7
TOP=571.
STAGES=(5,10,10,9)
TREAD=.453
PAUSE=(FOOT-TOP-sum(STAGES)*TREAD)/3
RISE=(HIGH-LOW)/sum(STAGES)
LANDINGS=[(376,20),(408,20),(440,20),(464.5,13)]


def profile():
    y,z=FOOT,LOW
    for i,n in enumerate(STAGES):
        end=y-TREAD*n
        raised=z+RISE*n
        yield i,n,y,end,z,raised
        y=end-PAUSE
        z=raised


def stair(m,x,width):
    left,right=x-width/2,x+width/2
    reserve(rect(left,TOP,right,FOOT))
    stone='aaa8a2'
    for i,count,y,end,z,upper in profile():
        def tread(y0,y1,level,base,shade):
            # The walking surface is the actual horizontal slab. Vertical
            # returns close each end without stacked overlapping solids.
            m.surface(rect(left,y1,right,y0),level,'plaza',shade)
            if level>base:m.wall((right,y0),(left,y0),base,level-base,'737574')
            m.wall((right,y1),(right,y0),.114,level-.114,stone)
            m.wall((left,y0),(left,y1),.114,level-.114,stone)
        for j in range(count):
            here=z+j*RISE
            y0=y-j*TREAD
            tone=('a7a7a2','aaa9a4','9e9e99','b2b0a8')[(i+j)%4]
            tread(y0,y0-TREAD,here+RISE,here,tone)
            m.beam((left,y0-.008),(right,y0-.008),here+RISE-.026,.036,.031,'cac7bc')
        if i<3:tread(end,end-PAUSE,upper,upper,'c0beb4')
        # Separate landings and turns at every rest. Handrail tails dip
        # down into a short horizontal return as on the stone-side stairs.
        posts=[left+.146,right-.146]
        if width>17:
            posts+=([x] if i<2 else [x-3.128,x+3.128])
        elif i>0:posts+=[x]
        for p,xx in enumerate(posts):
            intervals=max(1,round(count*TREAD/1.634))
            z0=z+RISE*.5
            y0=y+.047
            y1=end+.154
            for j in range(intervals+1):
                f=j/intervals
                h=z0+(upper-z0)*f
                y2=y0+f*(y1-y0)
                bottom=h-RISE*.72
                m.pole(xx,y2,bottom,.039 if p<2 else .032,h+1.016-bottom,'c6c5c0',8)
                if j==0:m.pole(xx,y2,z-.024,.043,.118,'c5c2ba',8)
            for H in ((.269,.493,.741,1.007)if p<2 else (1.006,)):
                size=.033 if H>.98 else .021
                line=[(xx,y0+.285,z0+H),(xx,y0,z0+H),(xx,y1,upper+H),(xx,end-.29,upper+H)]
                for a,b in zip(line,line[1:]):m.rod(a,b,size,'e0dfd9',8)
            for u,v in [(y0+.285,z0),(end-.29,upper)]:
                m.pole(xx,u,v+.263 if p<2 else v+.571,.034,.745 if p<2 else .44,'d2d2ce',8)
            if i<3 and p<2:
                for H in (.269,.493,.741,1.007):
                    m.rod((xx,end-.29,upper+H),(xx,end-PAUSE+.332,upper+RISE*.5+H),.024,'deddda',8)


def planted_stairs(m):
    for x,w in LANDINGS:stair(m,x,w)
    for x,w in ((392,12),(424,12),(454,8)):
        # Stone seat walls carry distinct clipped hedges. The hedge is
        # inset from the slab, exposing the curb cap at every flight.
        for j,(q,c) in enumerate(((0.,'4b6528'),(.354,'573443'),(.659,'9ba131'))):
            d=(.354,.659,1.)[j]
            a=FOOT-(FOOT-TOP)*q
            b=FOOT-(FOOT-TOP)*d
            low=.611+(6.041-.611)*q-.02
            high=.611+(6.041-.611)*d-.021
            left=x-w/2;right=x+w/2
            def slope(l,r,across,height,col,mat='base'):
                ps=[(l,b,high+height),(r,b,high+height),(r,a,low+height),(l,a,low+height)]
                if mat=='base':m.face(ps,col)
                else:m.tile(ps,col,mat,(r-l)/2.76,(a-b)/2.56)
                for side,u in [(0,l),(1,r)]:
                    pts=[(u,b,across),(u,a,across),(u,a,low+height),(u,b,high+height)]
                    m.face(pts if side else pts[::-1],col,mat)
                m.wall((r,a),(l,a),across,low+height-across,col,mat,4,1)
            slope(left,right,.138,-.214,'b19d80')
            for u in (left,right-.184):slope(u,u+.184,max(.14,low-.567),-.144,'c6b698')
            slope(left+.17,right-.17,max(.139,low-.357),.0,c,'hedge')


def banners(m):
    # The flag hoist stays fixed on the pole. Ripples start small at the
    # halyard and reach full amplitude in the free cloth.
    for sx in (384,432):
        for i,col in enumerate(['cf5240','dbae3c','278aab','779956','c43642','f0a239','29669a']):
            y=537.5+3.05*i
            m.pole(sx,y,5.55,.736,1.05,'767573',8,.45)
            m.pole(sx,y,6.27,.078,12.7,'dededc',10,.05)
            m.pole(sx,y,18.933,.083,.102,'a09783',10,.038)
            def p(t,v):
                u=2.74*t
                phase=sin(8.6*t+2.64*i+.06*sx-.448*v)
                l=.036+t*(.384*phase+.125*sin(19*t+i+v))
                return (sx+.048+u-.216*t*t,y+l,18.852-1.613*v-.267*t+.102*t*sin(i+v*2.+5*t))
            for j in range(12):
                for k in range(4):
                    a,b=j/12,(j+1)/12;c,d=k*.25,(k+1)*.25
                    m.face([p(a,c),p(b,c),p(b,d),p(a,d)],tint(col,1.017-.087*k),'fabric')
