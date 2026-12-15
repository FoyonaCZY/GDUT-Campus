"""Cut the continuous classroom and residence walls in the native scene.

Conversion is a replacement, not a second façade. Keep ground and neighbouring
CAD objects untouched. The far shell, joinery and clear panes share a common
local frame, so window corners agree even on nonstandard widths and slopes.
"""
import math
from collections import Counter,defaultdict
from functools import lru_cache

import numpy as np
from geometry import Mesh
from bay_joinery import core,windows,DORM_W,STUDIO_W
from bay_rooms import curtain,classroom,private_room

SHELL='22 实体窗墙'
SASH='23 窗扇与室内'
PANE='24 窗扇玻璃'
LABEL={'res':'居住','study':'教学','lab':'科研'}
FITTED={'近景件 · dorm','近景件 · classroom','近景件 · fanlight'}


def inst(sc,id,group,name,x,y,z,angle,sx,sz):
    # Do not scale through the wall. All reveals keep their actual depth.
    sc.node(group,name,mesh=id,translation=[round(x,5),round(z,5),round(y,5)],
            rotation=[0,-math.sin(angle*.5),0,math.cos(angle*.5)],scale=[sx,sz,1.])


def remove_unused(sc,centres):
    """Discard only obsolete profiles on openings which were actually cut."""
    g=sc.g;nodes=g['nodes']
    removed=0
    for gi in g['scenes'][0]['nodes']:
        group=nodes[gi]
        if not group['name'].startswith('15 '):continue
        keep=[]
        for index in group['children']:
            node=nodes[index]
            if g['meshes'][node['mesh']]['name'] in FITTED:
                x,z,y=node['translation']
                key=(math.floor(x/2),math.floor(y/2),round(z*10))
                if any((cx-x)**2+(cy-y)**2<.78**2
                    for u in (-1,0,1) for v in (-1,0,1)
                    for cx,cy in centres.get((key[0]+u,key[1]+v,key[2]),())):
                    removed+=1;continue
            keep.append(index)
        group['children']=keep
    used={nodes[i]['mesh'] for gi in g['scenes'][0]['nodes'] for i in nodes[gi]['children']}
    remap={key:i for i,key in enumerate(sorted(used))}
    for node in nodes:
        if 'mesh' in node:
            old=node.pop('mesh')
            if old in remap:node['mesh']=remap[old]
    g['meshes']=[g['meshes'][i] for i in sorted(used)]
    sc.ntri=sum(g['accessors'][pr['indices']]['count']//3 for m in g['meshes']for pr in m['primitives'])
    return removed


def cut_eligible(sc,rec,pr,data):
    """Yield a continuous strip as full, equal bays, never truncated doors."""
    title=sc.g['materials'][pr['material']]['name']
    if title not in ('教室窗','宿舍窗及空调机'):return
    attrs=pr['attributes'];coords=data(sc,attrs['POSITION'])
    if len(coords)%4:return
    verts=(coords+rec['translation']).reshape(-1,4,3)
    uv=data(sc,attrs['TEXCOORD_0']).reshape(-1,4,2)
    colour=data(sc,attrs['COLOR_0']).reshape(-1,4,4)
    ix=data(sc,pr['indices']).reshape(-1,6)
    if len(ix)!=len(verts) or not np.all(ix//4==np.arange(len(ix))[:,None]):return
    typ='res' if title.startswith('宿舍') else 'lab' if rec['name'].startswith(('工学','理学','实验','立德','创新','结构')) else 'study'
    for j,(p,tc,paint)in enumerate(zip(verts,uv,colour)):
        a,b,c,d=p;dx,dz,dy=b-a
        if abs(dz)>.002 or abs(c[1]-d[1])>.002:continue
        if np.linalg.norm((d-a)[[0,2]])>.002 or np.linalg.norm((c-b)[[0,2]])>.002:continue
        span=math.hypot(dx,dy);du=tc[1,0]-tc[0,0];dv=tc[0,1]-tc[2,1]
        if du<=0 or dv<.99 or abs(dv-round(dv))>.008:continue
        floors=round(dv);width=round(float(du)*4)
        fh=(d[1]-a[1])/floors
        if width<1 or width>96 or not 2.73<span/width<4.88:continue
        if typ=='res' and not 3.08<fh<3.92:continue
        if typ!='res' and not 3.57<fh<4.78:continue
        if a[1]<-.005:continue
        if span<2.83 or not np.isfinite(p).all():continue
        tint=tuple(min(255,round(255*(v/255.)**(1/2.2))) for v in paint[0,:3])
        yield j,typ,a,dx,dy,span,fh,width,floors,tint


def upgrade(sc,data):
    g=sc.g
    @lru_cache(None)
    def structure(kind,finish,corner):
        label=LABEL[kind]+(' · 边跨' if corner else ' · 标准跨')
        m=Mesh(SHELL,label)
        core(m,kind,finish,corner)
        return sc.finish(m,True)

    @lru_cache(None)
    def room(kind,variation,corner):
        label=LABEL[kind]+(' · 端部'if corner else ' · 室内')+str(variation)
        m=Mesh(SASH,label);glass=Mesh('16 玻璃隔断',LABEL[kind]+' · 玻璃'+str(variation))
        windows(m,glass,kind,variation)
        curtain(m,kind,variation,corner)
        if not corner:
            if kind=='res':private_room(m,variation)
            else:classroom(m,variation,kind=='lab')
        return sc.finish(m,True),sc.finish(glass,True)

    def accessory(name,kind,dx,span,i,row,n,seed,z):
        if kind=='res':
            if not name.startswith(('东区','西区'))or not name.endswith('栋') or name=='西区3栋':return ''
            if n<4 or abs(dx)<.94*span:return ''
            if (i+row)%9==1 and z>5.5:return 'WashBasin'
            if name.startswith('东区')and i%3==1:return 'DormLouvre'
            if row>=2 and seed%7<2:return 'ClothesLine' if seed%2 else 'HangingLinen'
        if name.startswith(('教学','工学','实验','理学')) and n>=3 and abs(dx)>.86*span:
            return 'GalleryTray'
        return ''

    block={};centres=defaultdict(list);total=Counter();items=Counter();cut_count=0
    jobs=[]
    for gi in list(g['scenes'][0]['nodes']):
        group=g['nodes'][gi]
        if group['name'][:2] not in ('01','02','03','04','05','06'):continue
        for ni in group['children']:
            rec=g['nodes'][ni]
            if 'rotation' in rec or 'scale' in rec:continue
            mesh=g['meshes'][rec['mesh']]
            for pr in list(mesh['primitives']):
                strips=list(cut_eligible(sc,rec,pr,data))
                if not strips:continue
                old=data(sc,pr['indices']).reshape(-1,6)
                keep=np.ones(len(old),dtype=bool)
                for line in strips:
                    keep[line[0]]=False
                    jobs.append((rec['name'],*line))
                # Retain irregular walls with different data, unchanged.
                if not keep.any():mesh['primitives'].remove(pr)
                else:
                    after=old[keep].ravel()
                    pr['indices']=sc.acc(after,g['accessors'][pr['indices']]['componentType'],'SCALAR')
                if not mesh['primitives']:raise ValueError('Empty building '+mesh['name'])
    for name,j,kind,a,dx,dy,span,fh,n,floors,finish in jobs:
        angle=math.atan2(dy,dx)
        sx=span/n/(DORM_W if kind=='res' else STUDIO_W)
        sz=fh/(3.32 if kind=='res' else 4.15)
        ax,h,ay=a
        cut_count+=1
        block[name]=block.get(name,0)+n*floors
        for level in range(floors):
            z=h+level*fh
            for i in range(n):
                f=(i+.5)/n;x=ax+f*dx;y=ay+f*dy
                seed=abs(round(x*41+y*29+z*43))
                attach=accessory(name,kind,dx,span,i,round(z/fh)-1,n,seed,z)
                corner=i==0 or i==n-1
                # No tilted vent through a solar screen. The two adjacent
                # façades at each outside corner use shallow reveal boxes.
                v=0 if corner or attach=='DormLouvre' else ((seed*7+3*i+round(z))%17)%4
                shell=structure(kind,finish,corner)
                trim,glass=room(kind,v,corner)
                inst(sc,shell,SHELL,name,x,y,z,angle,sx,sz)
                inst(sc,trim,SASH,name+('|'+attach if attach else ''),x,y,z,angle,sx,sz)
                inst(sc,glass,PANE,name,x,y,z,angle,sx,sz)
                if attach:items[attach]+=1
                centres[math.floor(x/2),math.floor(y/2),round(z*10)].append((x,y))
                total[kind]+=1
    removed=remove_unused(sc,centres)
    count=sum(total.values())
    if count<30000 or len(block)<60:raise ValueError('Check source wall layout '+str(total))
    info=dict(bays=count,byType=total,buildings=block,accessories=items,replacedStrips=cut_count,
              retiredFittings=removed,wallTemplates=structure.cache_info().currsize,roomTemplates=room.cache_info().currsize)
    g['asset']['extras']['builtBays']=count
    return info
