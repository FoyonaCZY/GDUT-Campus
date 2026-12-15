"""Run by UnrealEditor -ExecutePythonScript. No external Python packages required."""
from pathlib import Path
import json,math,re,traceback,sys,os
import unreal as ue

ROOT=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
ART=ROOT/'SourceArt'
sys.path.insert(0,str(ROOT/'Tools'))
import Surfaces
import NativeGeometry
import World as campus_world
STATUS=ROOT/'Saved'/'GDUT-import.json'
LEVEL='/Game/GDUT/Campus'
LIB='/Game/GDUT/Library'
E=ue.EditorAssetLibrary
A=ue.get_editor_subsystem(ue.EditorActorSubsystem)
L=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
TOOL=ue.AssetToolsHelpers.get_asset_tools()
report={'completed':False,'stage':'start','instances':0,'batches':0,'warnings':[]}
def note(phase):
    STATUS.parent.mkdir(exist_ok=True)
    report['stage']=phase
    STATUS.write_text(json.dumps(report,indent=1,ensure_ascii=False),encoding='utf8')
    ue.log('GDUT '+phase)
def warning(txt):
    report['warnings'].append(txt)
    ue.log_warning('GDUT '+txt)
def opt(obj,key,val):
    try:obj.set_editor_property(key,val);return True
    except Exception:return False

def import_library():
    found={}
    def scan():
        for path in E.list_assets(LIB,recursive=True,include_folder=False):
            m=re.search(r'CampusMesh_(\d+)|CampusAxisProbe',path)
            if not m:continue
            obj=E.load_asset(path)
            if isinstance(obj,ue.StaticMesh):
                found[int(m.group(1)) if m.group(1) else -1]=obj
    if E.does_directory_exist(LIB):scan()
    if len(found)!=len(records)+1:
        task=ue.AssetImportTask()
        for key,value in [('filename',str(ART/'Library.glb')),('destination_path',LIB),('automated',True),('replace_existing',True),('save',True),('async_',False)]:
            opt(task,key,value)
        TOOL.import_asset_tasks([task])
        task.get_objects()
        scan()
    if len(found)!=len(records)+1:
        raise RuntimeError('Expected separate glTF meshes. Loaded '+str(len(found))+' in '+LIB+'. Check Interchange naming and combine settings.')
    return found

def converter(probe):
    # The axis probe has a nonzero, asymmetric centre and exactly 2 m edges.
    bounds=probe.get_bounds()
    xyz=lambda v:[v.x,v.y,v.z]
    unit=sum(xyz(bounds.box_extent))/3
    source=[7,13,23]
    axes=[]
    for v in xyz(bounds.origin):
        j=min(range(3),key=lambda i:abs(abs(v)/unit-source[i]))
        if abs(abs(v)/unit-source[j])>.08:raise RuntimeError('Probe pivot not preserved by Interchange.')
        axes.append((j,1 if v>=0 else -1))
    if axes[2]!=(1,1) or len({i for i,s in axes})!=3:raise RuntimeError('Unexpected up axis '+repr(axes))
    report.update(centimetres_per_metre=unit,axes=axes)
    def position(p):return ue.Vector(*[100.0*p[i]*sign for i,sign in axes])
    def xform(place):
        _,p,rot,scale=place
        theta=2*math.atan2(rot[1],rot[3])
        yaw=math.degrees(theta)*(1 if axes[0][0]==2 else -1)*axes[0][1]*axes[1][1]
        return ue.Transform(location=position(p),rotation=ue.Rotator(roll=0,pitch=0,yaw=yaw),scale=ue.Vector(*[scale[i]*100./unit for i,s in axes]))
    return position,xform

def prepare_mesh(mesh,rec):
    layer=rec['layer'][:2]
    assigned,total=Surfaces.assign(mesh,rec,surfaces)
    report['slots']+=total
    report['assigned']+=assigned
    b=mesh.get_editor_property('body_setup')
    if b is not None:
        b.set_editor_property('collision_trace_flag',ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    if layer in ('00','08','01','02','03','04','05','06','07'):
        try:
            sysmesh=ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
            bs=sysmesh.get_lod_build_settings(mesh,0)
            opt(bs,'use_full_precision_u_vs',True)
            opt(bs,'use_high_precision_tangent_basis',True)
            opt(bs,'generate_lightmap_u_vs',False)
            opt(bs,'recompute_normals',False)
            opt(bs,'build_reversed_index_buffer',False)
            opt(bs,'max_lumen_mesh_cards',32 if layer in ('01','02','03','04') else 16)
            sysmesh.set_lod_build_settings(mesh,0,bs)
        except Exception as ex:
            if not report.get('precision_notice'):
                report['precision_notice']=True
                warning('Precision settings: '+repr(ex))
    NativeGeometry.settings(mesh,layer)
    E.save_loaded_asset(mesh,False)

def instance_actor_class():
    path='/Game/GDUT/BP_Grove'
    if E.does_asset_exist(path):return E.load_blueprint_class(path)
    factory=ue.BlueprintFactory()
    factory.set_editor_property('parent_class',ue.Actor)
    bp=TOOL.create_asset('BP_Grove','/Game/GDUT',ue.Blueprint,factory)
    sub=ue.get_engine_subsystem(ue.SubobjectDataSubsystem)
    root=sub.k2_gather_subobject_data_for_blueprint(bp)[0]
    desc=ue.AddNewSubobjectParams()
    desc.set_editor_property('parent_handle',root)
    desc.set_editor_property('new_class',ue.HierarchicalInstancedStaticMeshComponent)
    desc.set_editor_property('blueprint_context',bp)
    handle,why=sub.add_new_subobject(desc)
    ue.BlueprintEditorLibrary.compile_blueprint(bp)
    E.save_loaded_asset(bp,False)
    return E.load_blueprint_class(path)
def mark(actor,text,layer):
    actor.set_actor_label(text)
    actor.set_folder_path('GDUT/'+layer)
    return actor
def populate(rec,mesh):
    global cluster
    prepare_mesh(mesh,rec)
    name=rec['name']
    group=rec['layer']
    rows=rec['placements']
    water='河涌水面' in name
    if cluster and len(rows)>1:
        a=None
        try:
            a=A.spawn_actor_from_class(cluster,ue.Vector(0,0,0))
            comp=a.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
            if not comp:raise RuntimeError('Instanced static mesh component not found.')
            comp.set_static_mesh(mesh)
            comp.set_collision_profile_name("NoCollision" if group.startswith(('09 灌木','12 ','14 ','15 ','18 ','19 ','21 ','23 ','24 ')) else 'BlockAll')
            # Distances are centimetres. The camera can see complete crowns
            # along the avenue while fine fittings leave the view much sooner.
            if group[:2] in ('15','19','20','21'):
                distance={'15':(6120,8420),'19':(2600,4220),'20':(27100,36000),'21':(8450,12300)}
                comp.set_cull_distances(*distance[group[:2]])
            elif group.startswith('23 '):
                comp.set_cull_distances(7700,10900)
            elif group.startswith('24 '):
                comp.set_cull_distances(5100,7900)
                comp.set_cast_shadow(False)
            elif group.startswith('11 ') and name=='自行车':
                comp.set_cull_distances(12400,18000)
            comp.add_instances([xform(place) for place in rows],False,True,False)
            mark(a,name,group)
            report['instances']+=len(rows);report['batches']+=1
            return
        except Exception as err:
            if a:A.destroy_actor(a)
            # A silently expanded group of tens of thousands of rail modules
            # is not a viable substitute for instances in a packaged game.
            if len(rows)>200:raise RuntimeError('Failed to batch '+name) from err
            warning('HISM fallback: '+repr(err))
    for row in rows:
        trans=xform(row)
        a=A.spawn_actor_from_object(mesh,trans.translation)
        a.set_actor_transform(trans,False,True)
        comp=a.static_mesh_component
        comp.set_collision_profile_name("NoCollision" if water or group.startswith(('09 灌木','12 ','14 ','15 ','18 ','19 ','21 ','23 ','24 ')) else "BlockAll")
        mark(a,row[0],group)
        report['instances']+=1
try:
    records=json.loads((ART/'placements.json').read_text(encoding='utf8'))['meshes']
    if any(E.does_asset_exist(LEVEL+suffix) for suffix in ('','Evening','Night')):
        raise RuntimeError('Existing level left intact. Please use a fresh project or inspect the previous import status.')
    note('Importing mesh library')
    meshes=import_library()
    if os.environ.get('GDUT_MESH_PASS')=='1':
        # End the RHI process once Interchange has flushed its bulk data.
        # Let the OS return its staging and source buffers before rebuilding
        # Nanite meshes, distance fields and all three lighting levels.
        report.update(completed=True,mesh_count=len(records))
        note('Library saved')
    else:
        position,xform=converter(meshes[-1])
        import Pace
        report['movement']=Pace.install()
        note('Creating campus surface materials')
        report.update(assigned=0,slots=0)
        try:surfaces=Surfaces.create(ART,warning)
        except Exception:
            warning('Material pass: '+traceback.format_exc())
            surfaces={}
        report['surfaces']=len(surfaces)
        try:cluster=instance_actor_class()
        except Exception as ex:warning('HISM unavailable '+repr(ex));cluster=None
        if not cluster and len(records)>0:raise RuntimeError('Missing instancing support')
        note('Building campus')
        world=ue.EditorLoadingAndSavingUtils.new_blank_map(False)
        if not world:raise RuntimeError('Blank map could not be created.')
        for r in records:
            populate(r,meshes[r['id']])
            if r['id']%10==0:note('Built '+str(r['id']+1)+' / '+str(len(records)))
        note('Setting up the light rig and player starts')
        campus_world.spawn_points(position)
        report['boundary_segments']=campus_world.invisible_limits(position,cluster)
        set_lighting=campus_world.lighting(position)
        report['reading_lamps']=campus_world.reading_lights(position)
        set_lighting(False)
        campus_world.balance(False)
        A.clear_actor_selection_set()
        if not ue.EditorLoadingAndSavingUtils.save_map(world,LEVEL):raise RuntimeError('Map save failed.')
        (ROOT/'Saved'/'GDUT-generated').write_text('Generated GDUT map',encoding='utf8')
        note('Saving evening map')
        set_lighting(True)
        report['night_lamps']=campus_world.evening_lights(position)
        report['dusk_slots']=campus_world.balance(True)['overrides']
        A.clear_actor_selection_set()
        if not ue.EditorLoadingAndSavingUtils.save_map(world,LEVEL+'Evening'):raise RuntimeError('Evening map save failed.')
        note('Saving night map')
        report['night_slots']=campus_world.balance(True,True)['overrides']
        A.clear_actor_selection_set()
        if not ue.EditorLoadingAndSavingUtils.save_map(world,LEVEL+'Night'):raise RuntimeError('Night map save failed.')
        report['completed']=True
        note('Completed')
except Exception as ex:
    report['trace']=traceback.format_exc()
    note('Failed')
    raise
