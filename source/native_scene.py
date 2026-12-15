"""Build the Unreal branch of the campus as a separate, inspectable glTF.

All native geometry additions occur after the browser / portable client source
has been compiled. Keep the same metre coordinates, axes and start points.
"""
from pathlib import Path
from collections import Counter
import hashlib
import json
import math
import random
import struct
import numpy as np
from geometry import Scene, Mesh, materials, tint
from frontage import prepare
import native_foliage as flora
import native_assets

SOURCE=Path('model/GDUT.glb')
OUTPUT=Path('model/GDUT-UE.glb')
STEMS='17 乔木干枝'
LEAVES='18 枝叶与灌木'
GRASS='19 近景地被'
RAILS='20 实体护栏'
DETAIL='21 实体细部'

def restore(path):
    sc=Scene()
    raw=path.read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    sc.g=json.loads(raw[20:20+n])
    sc.data=bytearray(memoryview(raw)[28+n:])
    sc.ntri=sum(sc.g['accessors'][p['indices']]['count']//3
                for m in sc.g['meshes'] for p in m['primitives'])
    sc.groups={sc.g['nodes'][i]['name']:i for i in sc.g['scenes'][0]['nodes']}
    sc.g['asset']['extras']={'detail':'unreal','commonSHA256':hashlib.sha256(raw).hexdigest()}
    prepare()
    titles={m['name']:i for i,m in enumerate(sc.g['materials'])}
    for key,mat in materials.items():
        title=mat.get('name',key)
        if title in titles:sc.mats[key]=titles[title]
    return sc

def data(sc,i):
    a=sc.g['accessors'][i];v=sc.g['bufferViews'][a['bufferView']]
    d={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    width={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4}[a['type']]
    # Copy: the native compiler appends buffers and may relocate the array.
    return np.frombuffer(sc.data,offset=v.get('byteOffset',0)+a.get('byteOffset',0),
        dtype=d,count=a['count']*width).reshape(-1,width).copy()

def rail_shape(sc,span,tone,rank):
    """Five real round bars, posts, welds and plated feet per module."""
    m=Mesh(RAILS,'栏杆型材'+str(rank))
    left,right=-span/2,span/2
    steps=2 if span>=3.9 else 1
    for z,radius in ((.073,.013),(.283,.013),(.494,.013),(.718,.014),(.975,.024)):
        m.rod((left-.004,0,z),(right+.004,0,z),radius,tone,8 if z>.9 else 5)
    for i in range(steps):
        x=left+span*i/steps+.018
        m.pole(x,0,.006,.031,.97,tint(tone,.91),7)
        m.box(x,0,.002,.103,.104,.027,tint(tone,.774))
        m.pole(x,0,.93,.035,.053,tone,8)
    m.batches['extrusion']=m.batches.pop('base')
    return sc.finish(m,True)

def upgrade_rails(sc):
    """Replace the large area opacity strips; never leave a second face
    to shimmer between the new tubes. Do not alter authored open spans."""
    nodes={n['mesh']:n for n in sc.g['nodes'] if 'mesh' in n}
    by_kind={};length=0.;count=0
    for j,mesh in enumerate(list(sc.g['meshes'])):
        for pr in list(mesh['primitives']):
            if sc.g['materials'][pr['material']]['name']!='金属横栏':continue
            parent=nodes[j]
            if 'rotation' in parent or 'scale' in parent:raise ValueError('Expected fixed rail section')
            pts=data(sc,pr['attributes']['POSITION']).reshape(-1,4,3)+np.float64(parent['translation'])
            if (np.abs(pts[:,0]-pts[:,1])[:,1]>.001).any():raise ValueError('Non-horizontal railing')
            colors=data(sc,pr['attributes']['COLOR_0'])[::4,:3]
            for (a,b,_,q),color in zip(pts,colors):
                x,h,y=(a+b)*.5
                size=math.hypot(b[2]-a[2],b[0]-a[0])
                if size<.18:continue
                angle=math.atan2(b[2]-a[2],b[0]-a[0])
                step=5.23 if size>3.76 else 2.41 if size>1.54 else 1.12
                modules=max(1,round(size/step))
                factor=size/(modules*step)
                green=color[1]>int(color[0])*1.38
                key=(step,green)
                if key not in by_kind:
                    tone='527771' if green else 'a5afaf'
                    by_kind[key]=rail_shape(sc,step,tone,len(by_kind))
                for k in range(modules):
                    delta=(k+.5)/modules-.5
                    sc.place(by_kind[key],RAILS,'铝合金栏杆',x+delta*(b[0]-a[0]),y+delta*(b[2]-a[2]),
                             h,angle,factor,q[1]-a[1])
                length+=size;count+=modules
            mesh['primitives'].remove(pr)
            sc.ntri-=sc.g['accessors'][pr['indices']]['count']//3
            if not mesh['primitives']:raise ValueError('Railing-only mesh')
    return {'modules':count,'span':round(length,2),'prototypes':len(by_kind)}

def priority(x,y):
    # Areas frequently seen at eye level or deliberately sampled on foot.
    return ((-996.<x<-460. and -430.<y<-381.) or (-594.<x<-475. and -560.<y<-300.) or
            (91.<x<448. and -170.<y<231.) or (120.<x<584. and 419.<y<628.) or
            (-68.<x<314. and -539.<y<-257.) or (-366.<x<108. and -199.<y<196.) or
            (323.<x<481. and 86.<y<494.) or (416.<x<776. and 111.<y<469.) or
            (-679.<x<-285. and -278.<y<-154.))

def streetside(x,y):
    # Close to the paths photographed at walking height, even a single
    # simplified crown silhouettes against the soffit of the next shop.
    return ((-979.2<x<-482. and -419.35<y<-395.6) or
            (-592.<x<-571.7 and -559.<y<-419.35) or
            (-496.5<x<-482. and -389.4<y<-319.8) or
            (204.<x<261. and -116.8<y<-74.6))

def enrich_greenery(sc,folder):
    lib=flora.Nursery(sc)
    trees=[flora.tree(lib,folder,key)for key in flora.CULTIVARS]
    shrubs=[flora.shrub(lib,folder,i)for i in (0,2)]
    fan=flora.fan(lib,folder);grass=flora.grass_strip(lib,folder)
    rng=random.Random(672881)
    stats=Counter()
    # Preserve the exact surveyed planting pivots. Only the source geometry
    # and the reach of the individual crowns change.
    for group in ('09 乔木','09 灌木'):
        row=sc.g['nodes'][sc.groups[group]]
        keep=[]
        for node in row['children']:
            item=sc.g['nodes'][node]
            x,z,y=item['translation']
            scale=item['scale'][0];h=item['scale'][1]
            angle=-2.*math.atan2(item['rotation'][1],item['rotation'][3])
            near=priority(x,y)
            chosen=item['name']=='常绿乔木' and rng.random() < (.679 if near else .047)
            if chosen or (item['name']=='常绿乔木' and streetside(x,y)):
                # Extra trees use a separate seed so the silhouettes and
                # understory away from this street do not all change.
                species=rng if chosen else random.Random(round(x*1009)+round(y*43517))
                # Shorter tree forms at the banks, larger ones in the avenues.
                avenue=abs(y+406.5)<13.3 or abs(y-67.1)<17.3 or abs(y+148.4)<16.
                k=species.choices([0,1,2],[.55,.39,.06] if avenue else [.24,.49,.27])[0]
                stem,leaves=trees[k]
                t=.934 if k==0 else 1.047 if k==1 else 1.225
                factor=[scale*t,h*species.uniform(.972,1.102)*(1.23 if k==2 else 1.004),scale*t]
                item.update(mesh=stem,name='树干',scale=factor)
                sc.node(STEMS,'树干',mesh=stem,translation=item['translation'],scale=factor,rotation=item['rotation'])
                sc.node(LEAVES,'树叶',mesh=leaves,translation=item['translation'],scale=factor,rotation=item['rotation'])
                stats[['broad','oval','bank'][k]]+=1
            elif item['name']=='灌木' and rng.random()<(.666 if near else .098):
                item.update(mesh=rng.choice(shrubs),name='绿篱')
                sc.node(LEAVES,'绿篱',mesh=item['mesh'],translation=item['translation'],scale=item['scale'],rotation=item['rotation'])
                stats['hedges']+=1
                if near:
                    for s in (-1,1):
                        a=angle+.832*s
                        sc.place(fan,GRASS,'低灌',x+.343*scale*math.cos(a),y+.343*scale*math.sin(a),
                                 z,a,rng.uniform(.91,1.34)*scale)
                        stats['understory']+=1
            else:
                keep.append(node);continue
        row['children']=keep
    stats['grass']=scatter_grass(sc,grass,rng)
    return dict(stats)

def compact_nodes(sc):
    # Strip former placements which were replaced, keeping deterministic IDs.
    nodes=sc.g['nodes'];roots=sc.g['scenes'][0]['nodes']
    used=sorted(set(roots).union(i for group in roots for i in nodes[group]['children']))
    index={k:i for i,k in enumerate(used)}
    sc.g['nodes']=[nodes[k]for k in used]
    for k in roots:
        nodes[k]['children']=[index[j]for j in nodes[k]['children']]
    sc.g['scenes'][0]['nodes']=[index[k]for k in roots]
    sc.groups={k:index[j]for k,j in sc.groups.items()}
    if len({n['mesh']for n in sc.g['nodes'] if 'mesh'in n})!=len(sc.g['meshes']):
        raise ValueError('Unplaced native prototype')

def scatter_grass(sc,grass,rng):
    """Intersect measured planting polygons with the final road and plaza cut.
    Draw sparse clumps along true lawn margins, never through the pavement."""
    from PIL import Image, ImageDraw, ImageFilter
    size=(6912,5184)
    soil=Image.new('L',size);block=Image.new('L',size)
    bed=ImageDraw.Draw(soil);hard=ImageDraw.Draw(block)
    for node in sc.g['nodes']:
        if 'mesh' not in node or 'rotation'in node:continue
        for p in sc.g['meshes'][node['mesh']]['primitives']:
            name=sc.g['materials'][p['material']]['name']
            lawn=name=='草坪与落叶'
            if not lawn and name not in ('混凝土人行砖','花岗岩铺地','西苑红砖','架空层小方砖','步道砖',
                    '细粒沥青','广场花岗岩','校园沥青','湖水','深灰步道砖','立面与构件','草地','混凝土'):
                continue
            v=data(sc,p['attributes']['POSITION'])+node['translation']
            i=data(sc,p['indices']).reshape(-1,3)
            y=v[:,1][i]
            if lawn:
                sel=np.max(np.abs(y-.021),axis=1)<.002
            else:sel=(y.min(1)<.72)&(y.max(1)>-.06)
            tri=v[:,[0,2]][i[sel]]
            a,b,c=tri.transpose((1,0,2))
            tri=tri[np.abs(np.cross(b-a,c-a))>.007]
            draw=bed if lawn else hard
            for t in np.rint(tri*3.+np.array(size)*.5).astype('i4').reshape(-1,6).tolist():
                draw.polygon(t,fill=255)
    soil.paste(0,mask=block)
    border=np.asarray(soil.filter(ImageFilter.MinFilter(5)))>0
    border&=np.asarray(soil.filter(ImageFilter.MinFilter(9)))==0
    v,u=np.nonzero(border)
    which=list(range(len(v)));rng.shuffle(which)
    groups=set();placed=0
    for i in which:
        x=(int(u[i])-size[0]/2)/3;z=(int(v[i])-size[1]/2)/3
        if not priority(x,z):continue
        cell=(math.floor(x/6),math.floor(z/6))
        if cell in groups:continue
        angle=rng.random()*math.tau
        groups.add(cell)
        for j in range(6):
            a=angle+j*1.0472
            sx=x+.838*math.cos(a);sz=z+.838*math.sin(a)
            if j==0:sx,sz=x,z
            if not soil.getpixel((round(sx*3+size[0]/2),round(sz*3+size[1]/2))):continue
            if any(soil.getpixel((round(sx*3+size[0]/2)+du,round(sz*3+size[1]/2)+dv))==0
                   for du,dv in ((-2,0),(0,-2),(2,0),(0,2))):continue
            sc.place(grass,GRASS,'草丛',sx,sz,.021,a,rng.uniform(.923,1.239),rng.uniform(.85,1.22))
            placed+=1
        if placed>4200:break
    return placed

def compile_native():
    folder=native_assets.prepare()
    sc=restore(SOURCE)
    before=sc.ntri
    stats={'sharedTriangles':before,'commonSHA256':sc.g['asset']['extras']['commonSHA256']}
    from native_exchange import replace_landmarks
    stats['sculpted']=replace_landmarks(sc)
    import native_bikes
    stats["bicycles"]=native_bikes.upgrade(sc)
    import native_letters
    stats['raisedSigns']=native_letters.make(sc,data)
    stats['rail']=upgrade_rails(sc)
    stats['greenery']=enrich_greenery(sc,folder)
    import native_bays
    stats['apertures']=native_bays.upgrade(sc,data)
    compact_nodes(sc)
    stats['nativeTriangles']=sc.ntri
    stats['nativePlacements']=sum('mesh'in n for n in sc.g['nodes'])
    sc.save(OUTPUT)
    stats['nativeSHA256']=hashlib.sha256(OUTPUT.read_bytes()).hexdigest()
    Path('data/native-detail.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
    print(json.dumps(stats,indent=1))

if __name__=='__main__':compile_native()
