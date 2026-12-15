"""Transparent gallery behind the stair hall of the library."""
from math import ceil
from sections import elbow_path, tube, sweep, band
from geometry import seq
from library_steps import DECK
STEEL='75858c'
DARK='38474d'
LIGHT='d7d4c8'


def grid(m,glass,ax,a,b,d,z,t,fine,n=None):
    if b-a<.06:return
    n=n or max(1,round((b-a)/1.91))
    ss=seq(a,b,n)
    levels=[z+.037,z+(t-z)*.344,z+(t-z)*.703,t-.045] if t-z>3.77 else [z+.046,(z+t)*.5,t-.054]
    for u,v in zip(ss,ss[1:]):
        glass.wall(ax.p(u+.021,d),ax.p(v-.021,d),z+.047,t-z-.096,'a0b4bd','shop_glass')
    for s in ss:
        m.beam(ax.p(s,d-.084),ax.p(s,d+.051),z,.062,t-z,DARK)
        if fine:
            m.beam(ax.p(s,d+.046),ax.p(s,d+.073),z+.014,.041,t-z-.02,STEEL)
    for h in levels:
        m.beam(ax.p(a,d),ax.p(b,d),h-.026,.093,.058,DARK)
        if fine:
            ax.run(m,a,b,[(d+.046,h+.028),(d+.066,h+.015),(d+.067,h-.019),
                        (d+.063,h-.024),(d+.042,h-.026)],STEEL,'extrusion')


def sliding_portal(m,glass,ax,fine):
    z=DECK
    # Open pairs on two independent overhead tracks, with full return
    # depth on the outer jambs. Neither track crosses the walking line.
    for i,(d,span) in enumerate([(-6.047,2.905),(-8.488,2.726)]):
        for sign in [-1,1]:
            a=span*sign;b=(span+1.394)*sign
            a,b=sorted((a,b))
            m.beam(ax.p(a,d),ax.p(b,d),z+.011,.093,.149,DARK)
            m.beam(ax.p(a,d),ax.p(b,d),z+2.941,.089,.122,DARK)
            for s in (a,b):
                m.beam(ax.p(s,d-.042),ax.p(s,d+.043),z,.083,3.049,STEEL)
            glass.wall(ax.p(a+.046,d),ax.p(b-.046,d),z+.157,2.782,'a5b0b6','shop_glass')
            m.beam(ax.p(a,d+.028),ax.p(b,d+.028),z+1.119,.025,.072,'9a443d')
            if fine:
                for s in (a+.151,b-.151):
                    tube(m,elbow_path([ax.v(s,d+.013,z+.752),ax.v(s,d+.113,z+.752),
                         ax.v(s,d+.113,z+1.647),ax.v(s,d+.013,z+1.647)],.048,5),.018,'b9bcb8',n=14)
                for k in (0,1):
                    m.beam(ax.p(a+.071,d-.12*k),ax.p(b-.071,d-.12*k),z+3.078,.055,.052,STEEL)
            s=sign*(span+1.455)
            m.beam(ax.p(s,d-.212),ax.p(s,d+.148),z,.176,3.871,DARK)
            m.beam(ax.p(s,d+.127),ax.p(s,d+.183),z,.087,3.863,'8a8f8e')
        ax.run(m,-5.618,5.618,[(d-.183,z+3.053),(d+.202,z+3.053),(d+.224,z+3.075),
                   (d+.224,z+3.334),(d+.137,z+3.422),(d-.183,z+3.422)],'596165','extrusion')
        for s in (-1.46,1.46):
            m.beam(ax.p(s-.117,d+.204),ax.p(s+.117,d+.204),z+3.109,.146,.088,'283038')
        grid(m,glass,ax,-4.454,4.454,d-.057,z+3.406,z+4.401,fine,6)
    # Vestibule sides, floor rails and continuous overhead ribs.
    for sign in (-1,1):
        s=sign*5.669
        glass.wall(ax.p(s,-8.52),ax.p(s,-6.01),z+.055,4.317,'a0aeb2','shop_glass')
        for h in (.112,1.068,3.173,4.308):
            m.beam(ax.p(s,-8.523),ax.p(s,-6.),z+h,.083,.071,STEEL)
        for d in (-8.533,-7.246,-6.054):
            m.beam(ax.p(s-.053,d),ax.p(s+.053,d),z,.117,4.353,STEEL)
    ax.slab(m,[(-5.843,-9.18),(5.843,-9.18),(5.843,-5.522),(-5.843,-5.522)],10.089,.157,LIGHT)
    for s in seq(-5.61,5.61,35 if fine else 14):
        m.beam(ax.p(s,-8.571),ax.p(s,-5.512),9.864,.073,.085,'8b8070')


def lower(m,glass,sides,fine):
    for level,z,t,inset in [(0,.161,5.026,7.2),(1,5.55,11.372,6.45)]:
        for side,ax in enumerate(sides):
            opening=side==0 and level==1
            half=ax.half-inset
            # A perimeter gallery physically separates the glass and the
            # interior lining. Taper each corner back to the next glazing line.
            d=-inset
            stop=half-3.02
            segments=[(-half,half)] if not opening else [(-half,-4.455),(4.455,half)]
            for a,b in segments:
                grid(m,glass,ax,a,b,d,z,t,fine)
                u=max(a,-stop);v=min(b,stop)
                if u>=v:continue
                if opening:
                    if u>0:u=5.921
                    else:v=-5.921
                ax.wall(m,u,v,d-3.013,z,t,'84949a','reading')
                for s in seq(u,v,max(1,round((v-u)/6.17))):
                    m.beam(ax.p(s,d-2.911),ax.p(s,d-2.493),z,.402,t-z,'b9b9ad')
                    m.beam(ax.p(s,d-2.919),ax.p(s,d-.06),t-.263,.246,.233,LIGHT)
                # Leave a through view along the circulation band.
                for j,s in enumerate(seq(u+.93,v-.95,max(1,round((v-u)/3.92)))):
                    if s<u+.85 or s>v-.85 or j%5==2:continue
                    lo,hi=s-.719,s+.719
                    base=z+.114
                    ax.run(m,lo,hi,[(d-2.548,base),(d-2.219,base),(d-2.214,base+1.55),(d-2.549,base+1.55)],'6a6353')
                    if fine:
                        for h in (.044,.402,.739,1.115,1.499):
                            m.beam(ax.p(lo,d-2.188),ax.p(hi,d-2.188),base+h,.094,.026,'ad9d84')
                        for k in (lo+.02,hi-.02):m.beam(ax.p(k,d-2.384),ax.p(k,d-2.149),base,.045,1.578,STEEL)
            if opening:
                grid(m,glass,ax,-4.444,4.444,d,9.964,t,fine,7)
                ax.wall(m,-5.924,5.924,d-2.978,10.04,t,'58626a')
    sliding_portal(m,glass,sides[0],fine)
