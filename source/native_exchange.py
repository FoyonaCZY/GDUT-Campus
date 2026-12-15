"""Swap the common landmark LOD for the high-detail structural generator.

Use the same footprint and floor elevations in both clients. Do not keep
the lower LOD as a second shell in the high resolution map.
"""
import json
from pathlib import Path
from shapely.geometry import shape


def replace(sc,m):
    g=sc.g
    old,=[i for i,mesh in enumerate(g['meshes']) if mesh['name']==m.name]
    origin,=[n for n in g['nodes'] if n.get('mesh')==old]
    before=sum(g['accessors'][p['indices']]['count']//3 for p in g['meshes'][old]['primitives'])
    size=len(g['nodes'])
    index=sc.finish(m)
    if index!=len(g['meshes'])-1 or len(g['nodes'])!=size+1:raise ValueError('Check component boundaries '+m.name)
    node=g['nodes'].pop()
    assert g['nodes'][sc.groups[m.layer]]['children'].pop()==size
    g['meshes'][old]=g['meshes'].pop()
    origin['translation']=node['translation']
    sc.ntri-=before
    after=sum(g['accessors'][p['indices']]['count']//3 for p in g['meshes'][old]['primitives'])
    return dict(web=before,native=after)


def replace_landmarks(sc):
    import library_sections
    from textures import materials
    # Ask the shared mesh compiler to emit the same tangent basis used by
    # the source library. The native scene reuses its existing material slot.
    materials['screen']['finish']='screen'
    materials['reading']={**materials['glazing'],'name':'图书馆内窗'}
    sc.mats['reading']=next(i for i,m in enumerate(sc.g['materials']) if m['name']=='图书馆内窗')
    data=json.loads(Path('data/areas.json').read_bytes())['buildings']
    stats={}
    for obj in library_sections.structure(shape(data[134]['geometry']).bounds,True):
        stats[obj.name]=replace(sc,obj)
    import east_one_wing
    for obj in east_one_wing.build(shape(data[62]['geometry']),True):
        stats[obj.name]=replace(sc,obj)
    return stats
