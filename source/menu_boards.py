"""Modular sign faces. One photographic atlas, outlined type and real edge returns.

Placements are in frontage metres, measured from the visible bottom centre.
The letter outlines are generated locally so no font file ships with the game.
"""
from functools import lru_cache

import mapbox_earcut as ear
import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from shapely import Polygon, make_valid
from typefaces import choose

DISHES = (
    ('珍珠奶茶','773927','fff4de'), ('冰鲜柠檬水','1675a7','fff3ab'),
    ('原味冰淇淋','b82028','fff3e7'), ('鲜莓雪冰','c53044','fff3df'),
    ('杨枝甘露','efb533','703519'), ('冰拿铁','174540','fff1ce'),
    ('蜜汁叉烧饭','9d2924','fff2d7'), ('招牌牛肉面','33574f','fff3d5'),
    ('宫保鸡丁','f3e5cb','a82d24'),
)

class _Outline(BasePen):
    def __init__(self,glyphs):
        super().__init__(glyphs)
        self.loops=[]
    def _moveTo(self,p):
        self.loops.append([p])
    def _lineTo(self,p):
        self.loops[-1].append(p)
    def _curveToOne(self,b,c,d):
        a=self.loops[-1][-1]
        for t in (.25,.5,.75,1):
            s=1-t
            self._lineTo(tuple(s**3*x+3*s*s*t*y+3*s*t*t*z+t**3*w for x,y,z,w in zip(a,b,c,d)))
    def _qCurveToOne(self,b,c):
        a=self.loops[-1][-1]
        for t in (.333,.667,1):
            s=1-t
            self._lineTo(tuple(s*s*x+2*s*t*y+t*t*z for x,y,z in zip(a,b,c)))

@lru_cache
def _font():
    path,index=choose()
    font=TTFont(path,fontNumber=index,lazy=True)
    return font.getGlyphSet(),font.getBestCmap(),font['head'].unitsPerEm

def _polys(g):
    if g.geom_type=='Polygon' and not g.is_empty:
        yield g
    elif hasattr(g,'geoms'):
        for p in g.geoms:
            yield from _polys(p)

@lru_cache
def _letter(ch):
    glyphs,cmap,em=_font()
    glyph=glyphs[cmap[ord(ch)]]
    pen=_Outline(glyphs)
    glyph.draw(pen)
    face=Polygon()
    for r in pen.loops:
        if len(r)<3:continue
        for pg in _polys(make_valid(Polygon(r))):
            face=face.symmetric_difference(pg)
    verts=[];tris=[]
    for pg in _polys(face.simplify(.009*em)):
        rings=[np.array(r.coords[:-1]) for r in (pg.exterior,*pg.interiors)]
        points=np.vstack(rings)
        idx=ear.triangulate_float64(points,np.cumsum([len(r) for r in rings],dtype=np.uint32))
        # Front's right/up plane faces the viewer when traversed clockwise.
        tris.extend((idx[::-1]+len(verts)).tolist())
        verts.extend(points)
    return np.asarray(verts,dtype=float)/em,tris,glyph.width/em

def lettering(f,label,u,v,z,width,height,ink):
    """Independent vector inlay on a single vertical plane. No alpha cards."""
    pts=[];indices=[];x=0.
    for ch in label:
        if ch.isspace():
            x+=.46
            continue
        p,ix,advance=_letter(ch)
        indices.extend(len(pts)+i for i in ix)
        pts.extend(p+[x,0.])
        x+=advance+.042
    if not pts:return
    a=np.asarray(pts)
    a=(a-a.min(0))/np.maximum(np.ptp(a,0),.001)
    f.d.batches['base'].add([f.point(u+width*(du-.5),v,z+height*dz) for du,dz in a],indices,ink,None)

def still(f,u,v,z,w,h,item):
    # The contact sheet has optically sized rows. Inset the crop to avoid
    # bleeding between dishes at oblique angles with trilinear filtering.
    j,i=divmod(item,3)
    a,b=(0.,.3334,.6668,1.)[i:i+2]
    c,d=(0.,.3328,.6531,1.)[j:j+2]
    pad=.0042
    f.d.wall(f.p(u+w*.5,v),f.p(u-w*.5,v),f.h+z,h,'ffffff','display',
             a-b+2*pad,d-c-2*pad,b-pad,c+pad)

def board(f,u,v,z,w,h,item,*,caption=True,border=False):
    title,paper,ink=DISHES[item]
    if border:
        f.block(u,v-.033,z-.014,w+.028,.054,h+.028,'353d40')
    if not caption:
        still(f,u,v,z,w,h,item)
        return
    f.block(u,v-.006,z,w,.009,h,paper)
    if w>1.48*h:
        a=h*.937
        still(f,u-(w-a)*.5+.02*h,v,z+.031*h,a,a,item)
        x=u+a*.5
        lettering(f,title,x,v+.002,z+.432*h,min(w-a-.116*h,.19*h*len(title)),.203*h,ink)
        f.block(x,v+.0005,z+.311*h,(w-a)*.68,.003,.007*h,ink)
        return
    size=min(w*.958,h*.778)
    gap=h-size
    still(f,u,v,z+.19*gap,size,size,item)
    t=min(gap*.52,w/(len(title)+.7))
    lettering(f,title,u,v+.002,z+size+.19*gap+(.81*gap-t)*.5,
              min(w*.858,t*len(title)),t,ink)
    if gap>.58*w:
        # Narrow freestanding placards carry a contrasting footer.
        f.block(u,v-.0005,z+.014*w,w*.965,.004,gap*.149,ink)
        lettering(f,'校园食堂' if item>=6 else '清凉一夏',u,v+.004,z+.032*w,w*.547,
                  min(gap*.095,w*.104),paper)


def snow(f,u,v,z,h):
    """An enamel store emblem traced as layered shapes from the corner photo."""
    from math import cos,sin,pi
    ink='423a47';white='fff9f2'
    def patch(path,layer,tone):
        a=np.asarray(path,dtype=float)
        ids=ear.triangulate_float64(a,np.array([len(a)],dtype=np.uint32))[::-1].tolist()
        f.d.batches['base'].add([f.point(u+x*h,v+layer*.006*h,z+y*h) for x,y in a],ids,tone,None)
    def oval(x,y,w,d,layer,tone):
        patch([(x+w*cos(j*pi/16),y+d*sin(j*pi/16)) for j in range(32)],layer,tone)
    for x,y,w,d in [(0,-.155,.26,.281),(.239,-.089,.051,.116),(-.24,-.095,.053,.113)]:
        oval(x,y,w,d,0,ink)
        oval(x,y,w-.015,d-.014,1,white)
    patch([(-.207,.036),(.203,.035),(.173,-.02),(-.136,-.043),(-.18,-.134),(-.217,-.126)],2,'a61b2b')
    oval(.011,.155,.225,.193,3,ink)
    oval(.011,.155,.208,.18,4,white)
    for x in (-.082,.088):
        oval(x,.169,.021,.049,5,ink)
        oval(x*1.53,.114,.033,.016,5,'f7b191')
    oval(-.003,.119,.032,.021,5,'fd9425')
    patch([(-.042,.082),(-.009,.069),(.051,.085),(.022,.041),(-.018,.04)],6,ink)
    patch([(-.089,.328),(-.129,.448),(-.051,.397),(-.009,.488),(.064,.395),(.132,.454),(.098,.31)],5,ink)
    patch([(-.073,.335),(-.105,.416),(-.045,.373),(-.003,.449),(.061,.372),(.113,.423),(.086,.331)],6,white)
    for x,y in [(-.124,.45),(-.009,.488),(.132,.454)]:oval(x,y,.021,.021,6,white)
    patch([(-.273,-.27),(-.304,.212),(-.289,.212),(-.257,-.27)],6,ink)
    patch([(-.296,.138),(-.371,.304),(-.24,.304)],7,'fdb23b')
    for i in range(3):oval(-.306,.311+.037*i,.064-.016*i,.031,8,white)
