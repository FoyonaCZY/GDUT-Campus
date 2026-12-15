"""Native street assemblies. All position data is local to the campus."""
import re
import hashlib
import json
import unreal as u

PREFIX='Precinct_'
FINISHES={'Plain':'StreetDetail','Hall':'HallDetail','Mineral':'ExteriorTrim'}


def install(root,source_sha,trace=None):
    art=root/'SourceArt'
    doc=json.loads((art/'precinct.json').read_bytes())
    if doc['sha256']!=source_sha:raise ValueError('Different campus revision')
    file=art/'Precinct.glb'
    revision=hashlib.sha256(file.read_bytes()).hexdigest()
    dest='/Game/GDUT/Precincts/P'+revision[:10]
    E=u.EditorAssetLibrary
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
    system=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    objects=doc['objects']
    if trace:trace('Importing '+str(len(objects))+' groups')
    if not E.does_directory_exist(dest):
        task=u.AssetImportTask()
        for key,value in [('filename',str(file)),('destination_path',dest),('save',True),
                          ('automated',True),('replace_existing',True),('async_',False)]:
            task.set_editor_property(key,value)
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        task.get_objects()
    def lookup(path):
        return {f.rsplit('.',1)[-1]:f for f in E.list_assets(path,recursive=True,include_folder=False)}
    pool=lookup(dest)
    bikes=lookup('/Game/GDUT/StreetDetails')
    surfaces={k:E.load_asset('/Game/GDUT/Surfaces/M_'+v)for k,v in FINISHES.items()}
    if not all(surfaces.values()):raise ValueError('Finish library requires street details')
    meshes={}
    hidden=set(doc.get('hidden',[]))
    for obj in objects:
        name=obj['name']
        if obj['finish']=='Source':continue
        if obj['finish']=='Cycle':
            meshes[name]=E.load_asset(bikes[name])
            continue
        asset=E.load_asset(pool[name])
        if not isinstance(asset,u.StaticMesh):raise ValueError('Missing '+name)
        asset.set_material(0,surfaces[obj['finish']])
        if obj['collision']:
            body=asset.get_editor_property('body_setup')
            body.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            body.set_editor_property('double_sided_geometry',True)
        opts=system.get_nanite_settings(asset)
        opts.set_editor_property('enabled',True)
        opts.set_editor_property('fallback_target',u.NaniteFallbackTarget.PERCENT_TRIANGLES)
        opts.set_editor_property('fallback_percent_triangles',1. if obj['collision'] else .074)
        if obj['collision']:opts.set_editor_property('fallback_relative_error',0.)
        opts.set_editor_property('explicit_tangents',True)
        if obj.get('foliage') or name in ('Camellia','Pennisetum'):
            opts.set_editor_property('shape_preservation',u.NaniteShapePreservation.PRESERVE_AREA)
        system.set_nanite_settings(asset,opts,True)
        E.save_loaded_asset(asset,False)
        meshes[name]=asset
    def pose(row):
        x,y,z,*a=row
        return u.Transform(location=u.Vector(x*100,y*100,z*100),
            rotation=u.Rotator(roll=0,pitch=0,yaw=a[0] if a else 0.),
            scale=u.Vector(*a[1:]) if len(a)==4 else u.Vector(1.,1.,1.))
    group=E.load_blueprint_class('/Game/GDUT/BP_Grove')
    kind=u.HierarchicalInstancedStaticMeshComponent
    report={'sha256':revision,'levels':{}}
    for name in ['Campus','CampusEvening','CampusNight']:
        if not levels.load_level('/Game/GDUT/'+name):raise ValueError(name)
        if trace:trace('Placing in '+name)
        core={}
        for actor in actors.get_all_level_actors():
            if actor.get_actor_label().startswith(PREFIX):
                actors.destroy_actor(actor)
                continue
            inst=actor.get_component_by_class(kind)
            if not inst:continue
            static=inst.get_editor_property('static_mesh')
            found=static and re.match(r'^CampusMesh_(\d+)',static.get_name())
            if not found:continue
            idx=int(found[1])
            core[idx]=static
            # Keep stable geometry ids in the map for re-import. Only the
            # original tree proxies are retired. The new trunks block walking.
            if idx in hidden:
                actor.modify()
                inst.modify()
                actor.set_actor_hidden_in_game(True)
                inst.set_visibility(False,True)
                inst.set_collision_profile_name('NoCollision')
        if not hidden.issubset(core):raise ValueError('Missing original tree instances')
        report['hidden']=sorted(hidden)
        for obj in objects:
            if obj['finish']=='Source':meshes[obj['name']]=core[obj['source']]
        placed={}
        for obj in objects:
            key=obj['name']
            actor=actors.spawn_actor_from_class(group,u.Vector(0,0,0))
            actor.set_actor_label(PREFIX+key)
            actor.set_folder_path('GDUT/23 Precinct')
            if obj['range']>0:
                actor.get_component_by_class(kind).set_editor_property('affect_distance_field_lighting',False)
            c=actor.get_component_by_class(kind)
            c.set_static_mesh(meshes[key])
            c.set_collision_profile_name('BlockAll' if obj['collision'] else 'NoCollision')
            c.set_cast_shadow(obj['cast'])
            if obj['range']>0:c.set_cull_distances(round(obj['range']*80),round(obj['range']*100))
            poses=[pose(r) for r in obj['poses']]
            c.add_instances(poses,False,True,False)
            if c.get_instance_count()!=len(poses):raise ValueError('Missing instance '+key)
            placed[key]=len(poses)
        actors.clear_actor_selection_set()
        if not levels.save_current_level():raise ValueError('Saving '+name)
        report['levels'][name]=placed
    return report
