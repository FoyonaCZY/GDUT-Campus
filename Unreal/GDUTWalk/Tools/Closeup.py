"""Install a separate Nanite close-range pass on the generated campus maps."""
from pathlib import Path
import json, re, sys, traceback
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import Surfaces
E=u.EditorAssetLibrary
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
system=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
folder='/Game/GDUT/StreetDetails'
prefix='StreetDetail_'
report={'completed':False,'levels':{}}
status=root/'Saved'/'GDUT-closeup.json'
models=['StreetCycle%02d'%i for i in range(12)]
names=models+['StreetFlange','PathFlange','StreetBench','StreetBins','StreetGrate','WestFourFit']+['LeafDrift%d'%i for i in range(4)]
ranges={'StreetCycle':(10300,16000),'StreetBench':(8300,11200),'StreetBins':(7600,10000),
        'StreetGrate':(3100,4500),'LeafDrift':(1400,2200)}
def save_report():
    status.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')

def finish():
    s=Surfaces.Surface('StreetDetail',True)
    s.link(s.make('VertexColor'),'BASE_COLOR')
    uv=s.make('TextureCoordinate')
    for out,mask in [('ROUGHNESS',True),('METALLIC',False)]:
        ch=s.make('ComponentMask',r=mask,g=not mask,b=False,a=False)
        s.pipe(uv,ch,'')
        s.link(ch,out)
    for field in ('used_with_nanite','used_with_instanced_static_meshes'):
        s.m.set_editor_property(field,True)
    return s.save()

def library():
    task=u.AssetImportTask()
    for key,value in [('filename',str(root/'SourceArt'/'Closeup.glb')),('destination_path',folder),
                      ('automated',True),('replace_existing',True),('save',True),('async_',False)]:
        task.set_editor_property(key,value)
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    task.get_objects()
    mat=finish()
    result={}
    for path in E.list_assets(folder,recursive=True,include_folder=False):
        mesh=E.load_asset(path)
        if not isinstance(mesh,u.StaticMesh):continue
        tag=next((name for name in names if name in mesh.get_name()),None)
        if not tag:continue
        mesh.set_material(0,mat)
        opts=system.get_nanite_settings(mesh)
        opts.set_editor_property('enabled',True)
        opts.set_editor_property('fallback_target',u.NaniteFallbackTarget.PERCENT_TRIANGLES)
        opts.set_editor_property('fallback_percent_triangles',.11)
        opts.set_editor_property('explicit_tangents',True)
        system.set_nanite_settings(mesh,opts,True)
        E.save_loaded_asset(mesh,False)
        result[tag]=mesh
    if set(result)!=set(names):raise RuntimeError('Missing meshes '+str(set(names)-set(result)))
    for name in models:
        box=result[name].get_bounds()
        if not (73<box.box_extent.x<101 and 24<box.box_extent.y<40 and abs(box.origin.z-box.box_extent.z)<1):
            raise RuntimeError('Incorrect cycle pivot or scale '+name+str(box))
    return result

def add_group(name,rows,mesh,group):
    if not rows:return
    a=actors.spawn_actor_from_class(group,u.Vector(0,0,0))
    a.set_actor_label(prefix+name)
    a.set_folder_path('GDUT/22 Street details')
    c=a.get_component_by_class(u.HierarchicalInstancedStaticMeshComponent)
    c.set_static_mesh(mesh)
    c.set_collision_profile_name('NoCollision')
    c.set_cull_distances(*ranges.get(re.sub(r'\d+$','',name),(3800,5900)))
    if name.startswith('Leaf') or name=='StreetGrate':c.set_cast_shadow(False)
    c.add_instances(rows,False,True,False)
    if c.get_instance_count()!=len(rows):raise RuntimeError(name+' incomplete')

def stage(level,meshes,group,records,ground):
    if not levels.load_level('/Game/GDUT/'+level):raise RuntimeError('Cannot load '+level)
    buckets={key:[] for key in names}
    fleet=[(4,5,6,7),(8,9,10,11),(7,5,4,6),(0,1),(2,3)]
    cycle_ids=[r['id'] for r in records if r['name']=='自行车']
    ref_count=sum(len(records[i]['placements']) for i in cycle_ids)
    seen=0
    for actor in actors.get_all_level_actors():
        if actor.get_actor_label().startswith(prefix):
            actors.destroy_actor(actor);continue
        c=actor.get_component_by_class(u.HierarchicalInstancedStaticMeshComponent)
        if not c:continue
        obj=c.get_editor_property('static_mesh')
        if not obj:continue
        hit=re.search(r'CampusMesh_(\d+)',obj.get_name())
        if not hit:continue
        idx=int(hit.group(1))
        label=records[idx]['name']
        target={'双臂路灯':'StreetFlange','景观灯':'PathFlange','木长椅':'StreetBench','分类垃圾箱':'StreetBins'}.get(label)
        if not target and idx not in cycle_ids:continue
        if idx in cycle_ids or target in ('StreetBench','StreetBins'):
            # Keep the validated coarse collision geometry as a hidden proxy.
            # Rendering the replacement must not add new obstacles.
            actor.modify();c.modify()
            actor.set_actor_hidden_in_game(True)
            c.set_visibility(False,True)
        for i in range(c.get_instance_count()):
            tr=c.get_instance_transform(i,True)
            if idx in cycle_ids:
                options=fleet[cycle_ids.index(idx)]
                code=options[(i*17+i//7+idx)%len(options)]
                buckets[models[code]].append(tr)
                seen+=1
            if target:buckets[target].append(tr)
    buckets['WestFourFit'].append(u.Transform(location=u.Vector(-93886.2,-39487.3,169.6)))
    for name,x,y,z,yaw in ground:
        buckets[name].append(u.Transform(location=u.Vector(x,y,z),rotation=u.Rotator(roll=0,pitch=0,yaw=yaw)))
    if seen!=ref_count or not ground:raise RuntimeError('Incomplete anchors '+repr((seen,ref_count,len(ground))))
    for name,rows in buckets.items():add_group(name,rows,meshes[name],group)
    actors.clear_actor_selection_set()
    if not levels.save_current_level():raise RuntimeError('Cannot save '+level)
    report['levels'][level]={name:len(rows) for name,rows in buckets.items()}
    save_report()
try:
    if not (root/'Saved'/'GDUT-generated').is_file():raise RuntimeError('Expected generated GDUT project')
    state=json.loads((root/'Saved'/'GDUT-import.json').read_bytes())
    if state['axes']!=[[0,1],[2,1],[1,1]]:raise RuntimeError('Unknown source basis')
    meshes=library()
    report['templates']=len(meshes)
    save_report()
    records=json.loads((root/'SourceArt'/'placements.json').read_bytes())['meshes']
    group=E.load_blueprint_class('/Game/GDUT/BP_Grove')
    anchors=json.loads((root/'SourceArt'/'street-anchors.json').read_bytes())
    if anchors['sha256']!=json.loads((root/'SourceArt'/'placements.json').read_bytes())['sha256']:
        raise RuntimeError('Ground data and map differ')
    ground=anchors['placements']
    for level in ['Campus','CampusEvening','CampusNight']:
        stage(level,meshes,group,records,ground)
    report['completed']=True
    save_report()
except Exception:
    report['error']=traceback.format_exc()
    save_report()
    raise
