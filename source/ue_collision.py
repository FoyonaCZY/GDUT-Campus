"""Walk limits along the outer model edge and water, with bridge passages."""
import json,math
from pathlib import Path
from layout import base,water,roads,parts,rect,union,LineString,path
from shapely import segmentize
from shapely.geometry import Point,Polygon
from shapely.ops import unary_union
from shapely import get_parts

bridges=[((151,202),(134,264)),((178,273),(213,222)),((231,526),(285,526)),((277,602),(364,602))]
openings=union([LineString([a,b]).buffer(2.14) for a,b in bridges]+
               [l.buffer(w*.5+2.1) for _,w,l,k in roads if l.intersects(water)]+
               [rect(271,398,352,545),rect(348,373,375,536)])
def chains(shape):
    if shape.geom_type in ['LineString','LinearRing']:yield shape
    elif hasattr(shape,'geoms'):
        for child in shape.geoms:yield from chains(child)
out=[]
for chain in list(chains(base.boundary))+list(chains(water.boundary-openings)):
    line=chain.simplify(.18)
    coords=list(line.coords)
    for a,b in zip(coords,coords[1:]):
        length=math.dist(a,b)
        if length<.028:continue
        # Unit cube is one metre in engine coordinates. Keep its centre
        # at 1m; the bottom extends below the water surface.
        out.append([round((a[0]+b[0])/2,3),round((a[1]+b[1])/2,3),round(length+.08,3),round(math.atan2(b[1]-a[1],b[0]-a[0]),7)])
root=Path('Unreal/GDUTWalk/SourceArt')
(root/'limits.json').write_text(json.dumps(out,separators=(',',':')))
print(len(out),'guard segments')
assert len(out)>150
