"""Read public CAD site plan. Coordinates in metres, +x east, +y south (drawing convention)."""
from pathlib import Path
import json
import pymupdf as fitz
from shapely.geometry import Polygon, mapping
from shapely import make_valid, set_precision
from shapely.ops import unary_union

FACTOR = 300/88.992  # 0–300 m scale bar between x 917.856 and 1006.848 pt
def xy(p):
    return [round((p[i]-(750,420)[i])*FACTOR,2) for i in (0,1)]
def lines(d):
    a = []
    for item in d['items']:
        if item[0]=='l':
            p,q = item[1:]
            if not a or a[-1]!=p:
                if a: yield list(map(xy,a))
                a=[p]
            a.append(q)
        else:
            if a: yield list(map(xy,a))
            a=[]
            if item[0]=='qu':
                p,q,s,r=item[1]
            elif item[0]=='re':
                x,y,X,Y=item[1]
                p,q,r,s=(x,y),(X,y),(X,Y),(x,Y)
            else: raise ValueError(item)
            yield list(map(xy,[p,q,r,s,p]))
    if a:yield list(map(xy,a))
def dump(name,data):
    Path('data/'+name+'.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding="utf8")
def run():
    page=fitz.open("reference/plan.pdf")[0]
    drawings=page.get_cdrawings(extended=True)
    areas={'buildings':[], 'landscape':[]}
    layers={}
    keep={'RIVER','ROAD-LYS','绿地界线','用地界线','ROAD-CENTER','ROAD-BOUND','规划道路','运动场地','连廊','平台','建筑轮廓','铺地','屋顶平面','硬质景观','WALL-PARAPET','天窗','ROOF','总图建筑','台阶','膜','绿化','体育设施','ld','LD-LP','0','S-环境','栏杆','GOU','场地','0_old','新景观','道路','用地线','1-景观','S-八涌堤线','S-7涌堤线','01现状河涌','09河涌管理范围线_20200428','车道','竖向','体育场','放坡线','内天井','STAIR','S_STAIR','一般线条','道路中线'}
    for i,d in enumerate(drawings):
        if not d.get('rect') or d['rect'][1]>650:continue
        fill=tuple(round(k*255) for k in (d.get('fill') or []))
        if fill in [(255,127,191),(0,255,63)]:
            arr=areas['buildings' if fill[0] else 'landscape']
            clip=drawings[i-1]
            assert clip['type']=='clip'
            paths=list(lines(clip))
            polygons=[make_valid(Polygon(ps)).buffer(0) for ps in paths if len(ps)>=3]
            shape=Polygon()
            for part in polygons:shape=shape.symmetric_difference(part)
            shape=set_precision(shape.buffer(0),.01)
            arr.append({'id':len(arr),'layer':d['layer'],'geometry':mapping(shape)})
        if d['layer'] in keep and d['type']=='s' and d['rect'][0]>420:
            layers.setdefault(d['layer'],[]).extend(lines(d))
    dump('areas',areas)
    dump('lines',layers)
    print(len(areas['buildings']),len(areas['landscape']),list(layers))
if __name__=='__main__':run()
