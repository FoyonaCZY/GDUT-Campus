"""Group neighbouring static collision shapes without changing the render mesh.

Read the same local triangle soups and transforms that Interchange uses.
A rail has a slight overhang at its ends. Use the module pitch and never
weld a gap between independent runs. This module needs only stdlib, also in
the embedded Python interpreter supplied with the editor.
"""
from collections import defaultdict
import json
import math
from pathlib import Path
import struct

LAYERS=('20','22')
MAX_RUN=16
PREFIX='GDUTStrip_'


def read_shapes(path,records):
    """Deduplicate shapes by vertex and index data, ignoring finish only."""
    with Path(path).open('rb') as stream:
        header=struct.unpack('<4sIII4s',stream.read(20))
        if header[:2]!=(b'glTF',2) or header[4]!=b'JSON':
            raise ValueError('Expected a GLB 2.0 library')
        doc=json.loads(stream.read(header[3]))
        base=28+header[3]

        def unpack(key):
            a=doc['accessors'][key]
            v=doc['bufferViews'][a['bufferView']]
            if v.get('byteStride') or 'sparse' in a:
                raise ValueError('Expected packed glTF attributes')
            fmt=struct.Struct('<'+{5123:'H',5125:'I',5126:'fff'}[a['componentType']])
            stream.seek(base+v.get('byteOffset',0)+a.get('byteOffset',0))
            raw=stream.read(a['count']*fmt.size)
            if len(raw)!=a['count']*fmt.size:raise ValueError('Short geometry buffer')
            return list(fmt.iter_unpack(raw))

        result={}
        shapes={}
        for rec in records:
            layer=rec['layer'][:2]
            if layer not in LAYERS:continue
            v=[];f=[]
            for prim in doc['meshes'][rec['id']]['primitives']:
                offset=len(v)
                v.extend(unpack(prim['attributes']['POSITION']))
                f.extend(offset+index for index, in unpack(prim['indices']))
            if not v or not f or len(f)%3 or max(f)>=len(v):raise ValueError('Empty collision geometry')
            a=min(p[0] for p in v);b=max(p[0] for p in v)
            if layer=='20':
                # Rails have 4 mm of bar beyond the right post grid.
                pitch=round((b-.004)*2,2)
                if pitch not in (1.12,2.41,5.23):raise ValueError('Unknown rail pitch')
            else:pitch=round(b-a,5)
            key=(tuple(v),tuple(f))
            if key not in shapes:shapes[key]=rec['id']
            result[rec['id']]=(shapes[key],pitch,v,f)
        return result


def direction(q):
    if q[0]!=0 or q[2]!=0 or abs(sum(x*x for x in q)-1)>.000001:
        raise ValueError('Expected a normalized upright instance')
    return (1-2*q[1]*q[1],-2*q[1]*q[3])


def layout(records,shapes):
    """Return every placed instance once. Only pack precise local X repeats."""
    lines=defaultdict(list)
    for m in records:
        layer=m['layer'][:2]
        if layer not in LAYERS:continue
        key,pitch,*_=shapes[m['id']]
        for i,(label,p,q,scale) in enumerate(m['placements']):
            c,s=direction(q)
            x,h,y=p
            if min(scale)<=0:raise ValueError('Degenerate physics transform')
            g=(layer,label,tuple(q),tuple(scale),pitch,h,round(c*y-s*x,2))
            lines[g].append((x*c+y*s,x,y,key,m['id'],i))
    for (layer,label,q,scale,pitch,h,_),items in lines.items():
        c,s=direction(q)
        step=pitch*scale[0]
        # The rail export rounds every centre independently to a millimetre.
        # The window export rounds it to ten micrometres.
        limit=.00143 if layer=='20' else .000015
        cols=sorted(items)
        i=0
        while i<len(cols):
            _,x,y,*_=cols[i]
            j=i+1
            while j<min(len(cols),i+MAX_RUN):
                d=(j-i)*step
                e=math.hypot(cols[j][1]-(x+c*d),cols[j][2]-(y+s*d))
                if e>limit:break
                j+=1
            # Balance quantization at both ends. Keep the source pitch, shift
            # only the centre by the midpoint of the rounding residuals.
            residual=[(t[1]-x-k*c*step,t[2]-y-k*s*step) for k,t in enumerate(cols[i:j])]
            rx,ry=((min(r)+max(r))*.5 for r in zip(*residual))
            deviation=max(math.hypot(u-rx,v-ry)for u,v in residual)
            x+=rx
            y+=ry
            offset=(j-i-1)*step*.5
            pose=[label,[x+c*offset,h,y+s*offset],q,scale]
            yield (layer,tuple(a[3] for a in cols[i:j])),pose,deviation,[a[4:] for a in cols[i:j]]
            i=j


def geometry(shapes,ids):
    pts=[];indices=[]
    for i,idx in enumerate(ids):
        _,pitch,v,f=shapes[idx]
        shift=(i-(len(ids)-1)*.5)*pitch
        n=len(pts)
        pts.extend((x+shift,h,y) for x,h,y in v)
        indices.extend(n+k for k in f)
    return pts,indices


def write_glb(target,meshes):
    data=bytearray()
    doc=dict(asset=dict(version='2.0',generator='GDUT static collision'),nodes=[],meshes=[],
             buffers=[],bufferViews=[],accessors=[],scenes=[dict(nodes=[])],scene=0)
    def add(values,fmt,component,kind):
        row=struct.Struct(fmt)
        length=len(values)*row.size
        start=len(data)
        data.extend(b'\0'*length)
        for i,point in enumerate(values):
            row.pack_into(data,start+row.size*i,*point)
        key=len(doc['bufferViews'])
        doc['bufferViews'].append(dict(buffer=0,byteOffset=start,byteLength=length))
        acc=dict(bufferView=key,componentType=component,type=kind,count=len(values))
        if kind=='VEC3':
            acc.update(min=[min(v) for v in zip(*values)],max=[max(v)for v in zip(*values)])
        doc['accessors'].append(acc)
        return key
    for name,pts,faces in meshes:
        pos=add(pts,'<fff',5126,'VEC3')
        ix=add([(n,) for n in faces],'<I',5125,'SCALAR')
        primitive=dict(attributes={'POSITION':pos},indices=ix,mode=4)
        idx=len(doc['meshes'])
        doc['meshes'].append(dict(name=name,primitives=[primitive]))
        doc['nodes'].append(dict(name=name,mesh=idx))
        doc['scenes'][0]['nodes'].append(idx)
    doc['buffers'].append(dict(byteLength=len(data)))
    meta=json.dumps(doc,separators=(',',':')).encode('ascii')
    meta+=b' '*(-len(meta)%4)
    with Path(target).open('wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(data),len(meta),b'JSON'))
        f.write(meta)
        f.write(struct.pack('<I4s',len(data),b'BIN\0'))
        f.write(data)


def compile_runs(art,records,target):
    shapes=read_shapes(Path(art)/'Library.glb',records)
    groups=defaultdict(list)
    errors={k:0. for k in LAYERS}
    counts={k:0 for k in LAYERS}
    cells=set()
    for key,pose,e,source in layout(records,shapes):
        groups[key].append(pose)
        layer=key[0]
        errors[layer]=max(e,errors[layer])
        counts[layer]+=len(source)
        cells.update(source)
    total=sum(len(m['placements']) for m in records if m['layer'][:2] in LAYERS)
    if len(cells)!=total or sum(counts.values())!=total:raise ValueError('Dropped or repeated collider')
    meshes=[];batches={}
    for index,((layer,ids),rows) in enumerate(sorted(groups.items())):
        name=PREFIX+str(index).zfill(3)
        meshes.append((name,*geometry(shapes,ids)))
        batches[name]=dict(layer=layer,width=len(ids),rows=rows)
    write_glb(target,meshes)
    return batches,dict(modules=counts,max_error_mm={k:round(e*1000,5) for k,e in errors.items()},
                        shapes=len(meshes),bodies=sum(len(rows) for rows in groups.values()),
                        members={n:[g['layer'],g['width'],len(g['rows'])]for n,g in batches.items()})

def install(root,records,trace=None):
    """Rebuild invisible, triangle-accurate collision in all three UE maps."""
    import re
    import unreal as u
    art=root/'SourceArt'
    work=root/'Intermediate'/'CampusPhysics'
    work.mkdir(parents=True,exist_ok=True)
    dest='/Game/GDUT/CollisionRuns'
    target=work/'CampusCollision.glb'
    groups,review=compile_runs(art,records,target)
    if review['bodies']>=sum(review['modules'].values())*.45:
        raise ValueError('Unexpectedly few matching wall runs')
    if trace:trace('Compiled batches')
    status=json.loads((root/'Saved'/'GDUT-import.json').read_bytes())
    axes=status['axes']
    unit=status['centimetres_per_metre']
    def pose(row):
        _,p,q,s=row
        yaw=math.degrees(2*math.atan2(q[1],q[3]))*(1 if axes[0][0]==2 else -1)*axes[0][1]*axes[1][1]
        return u.Transform(location=u.Vector(*[100*p[i]*d for i,d in axes]),
                           rotation=u.Rotator(roll=0,pitch=0,yaw=yaw),
                           scale=u.Vector(*[s[i]*100/unit for i,d in axes]))
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
    E=u.EditorAssetLibrary
    task=u.AssetImportTask()
    for k,v in [('filename',str(target)),('destination_path',dest),('save',True),('automated',True),
                ('replace_existing',True),('async_',False)]:
        task.set_editor_property(k,v)
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    task.get_objects()
    assets={}
    for f in E.list_assets(dest,recursive=True,include_folder=False):
        match=re.search(PREFIX+r'\d+',f)
        if not match or match[0] not in groups:continue
        mesh=E.load_asset(f)
        if not isinstance(mesh,u.StaticMesh):continue
        if match[0] in assets:raise ValueError('Duplicate strip '+match[0])
        body=mesh.get_editor_property('body_setup')
        if not body:raise ValueError('No collision data on '+match[0])
        body.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        # Rebuild from the indexed geometry after changing the BodySetup.
        # Without a rebuild Interchange may retain its generated simple body.
        # Partitions and rail skins must block queries from both directions.
        body.set_editor_property('double_sided_geometry',True)
        system=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
        options=system.get_lod_build_settings(mesh,0)
        for key,value in [('generate_lightmap_u_vs',False),('use_full_precision_u_vs',True),
                          ('recompute_normals',True)]:
            options.set_editor_property(key,value)
        system.set_lod_build_settings(mesh,0,options)
        nanite=system.get_nanite_settings(mesh)
        if nanite.get_editor_property('enabled'):
            nanite.set_editor_property('enabled',False)
            system.set_nanite_settings(mesh,nanite,True)
        E.save_loaded_asset(mesh,False)
        assets[match[0]]=mesh
    if assets.keys()!=groups.keys():raise ValueError('Incomplete physics assets '+str(groups.keys()-assets.keys()))
    poses={k:[pose(row)for row in g['rows']]for k,g in groups.items()}
    group=E.load_blueprint_class('/Game/GDUT/BP_Grove')
    if not group:raise ValueError('Missing HISM class')
    kind=u.HierarchicalInstancedStaticMeshComponent
    for name in ('Campus','CampusEvening','CampusNight'):
        if not levels.load_level('/Game/GDUT/'+name):raise ValueError(name)
        if trace:trace('Placing '+name)
        count={k:0 for k in LAYERS}
        for actor in actors.get_all_level_actors():
            if actor.get_actor_label().startswith(PREFIX):
                actors.destroy_actor(actor)
                continue
            comp=actor.get_component_by_class(u.StaticMeshComponent)
            if not comp:continue
            mesh=comp.get_editor_property('static_mesh')
            m=mesh and re.search(r'^CampusMesh_(\d+)',mesh.get_name())
            if not m:continue
            layer=records[int(m[1])]['layer'][:2]
            if layer not in LAYERS:continue
            count[layer]+=comp.get_instance_count() if isinstance(comp,kind) else 1
            actor.modify()
            comp.modify()
            comp.set_collision_profile_name('NoCollision')
        if count!=review['modules']:raise ValueError('Unexpected live module count '+str(count))
        for key,transforms in poses.items():
            actor=actors.spawn_actor_from_class(group,u.Vector(0,0,0))
            actor.set_actor_label(key)
            actor.set_folder_path('GDUT/碰撞')
            for prop in ('cast_shadow','affect_distance_field_lighting'):
                actor.get_component_by_class(kind).set_editor_property(prop,False)
            comp=actor.get_component_by_class(kind)
            comp.set_static_mesh(assets[key])
            comp.set_collision_profile_name('BlockAll')
            comp.set_visibility(False,True)
            comp.set_hidden_in_game(True)
            comp.add_instances(transforms,False,True,False)
            if comp.get_instance_count()!=len(transforms):raise RuntimeError(key)
        actors.clear_actor_selection_set()
        if not levels.save_current_level():raise RuntimeError(name)
    if trace:trace('All levels saved')
    return review
