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
facades=['RoofFold','SlabDrip','PierReturn','CondenserFace','DormBay','StudioBay','CurtainBay','ClassVent','DormVent','LobbyVent','SunBlade','RainElbow']
gallery=['DormRecess','DormLouvre','WashBasin','ClothesLine','HangingLinen',
         'LabRecess','PleatedDrape','StudyCurtain','GalleryTray']
facades+=gallery
terrace=['WestFourFit','WestVestibule','WestFourLights']
dining=json.loads((root/'SourceArt'/'dining-anchors.json').read_bytes())
names=facades+models+list(dining)+['WestVestibule','WestFourLights']+['StreetFlange','PathFlange','StreetBench','StreetBins','StreetGrate','WestFourFit']+['LeafDrift%d'%i for i in range(4)]
ranges={'StreetCycle':(10300,16000),'StreetBench':(8300,11200),'StreetBins':(7600,10000),
        'StreetGrate':(3100,4500),'LeafDrift':(1400,2200)}
def save_report():
    status.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')

def finish(interior=False,aggregate=None):
    name='HallDetail' if interior else ('ExteriorTrim' if aggregate else 'StreetDetail')
    s=Surfaces.Surface(name,True)
    tint=s.make('VertexColor')
    if aggregate:
        # Project the same existing concrete survey in world space. The UV
        # axes are oblique to all three building axes to avoid smeared caps.
        # This costs a single sample only on mineral trim, never on the bikes.
        position=s.make('WorldPosition')
        def project(x,y,z):
            v=s.make('Constant3Vector',constant=u.LinearColor(x,y,z,1.))
            return s.op('DotProduct',position,v)
        uv=s.op('AppendVector',project(.0034,.0039,0.),project(.0011,-.0017,.0044))
        grain=s.sample('CementGrain',aggregate)
        s.pipe(uv,grain,'UVs')
        scale=s.op('Add',s.scalar('CementBase',.79),s.times(grain,s.scalar('CementVariation',1.12)))
        tint=s.times(tint,scale)
    s.link(tint,'BASE_COLOR')
    uv=s.make('TextureCoordinate')
    for out,mask in [('ROUGHNESS',True),('METALLIC',False)]:
        ch=s.make('ComponentMask',r=mask,g=not mask,b=False,a=False)
        s.pipe(uv,ch,'')
        if interior and mask:
            # Reserved negative U marks individual LED diffusers in the
            # canteen. No material changes or extra work on the other meshes.
            zero=s.make('Constant',r=0.)
            light=s.op('Max',zero,s.op('Subtract',zero,ch))
            s.link(s.times(tint,light),'EMISSIVE_COLOR')
            ch=s.op('Max',ch,s.make('Constant',r=.18))
        s.link(ch,out)
    for field in ('used_with_nanite','used_with_instanced_static_meshes'):
        s.m.set_editor_property(field,True)
    return s.save()

def architectural_finishes():
    # Existing UVs and window-light masks are retained in all time variants.
    rows=json.loads((root/'SourceArt'/'materials.json').read_bytes())
    bytitle={r['title']:r for r in rows}
    tex={}
    for folder_name in ['/Game/GDUT/Library',Surfaces.TEX]:
        if not E.does_directory_exist(folder_name):continue
        for path in E.list_assets(folder_name,recursive=True,include_folder=False):
            found=re.search(r'CampusTex_(\d+)',path)
            if found:tex[int(found.group(1))]=E.load_asset(path)
    report['facade_materials']=[]
    for title in ['图书馆内窗','玻璃幕墙','教室窗','宿舍窗及空调机','沿街清玻璃','立面与构件','柱廊饰面','浅石材挂板','幕墙玻璃']:
        if title not in bytitle:continue
        rec=bytitle[title]
        style=Surfaces.NAMES.get(Surfaces.KINDS.get(title,-1),'Tile_%03d'%rec['id'])
        if title in Surfaces.GLOW:style=Surfaces.GLOW[title][0]
        mat=Surfaces.build_master(rec,tex,style,bytitle,rooms=True)
        if rec.get('opacity') is None:mat.set_editor_property('used_with_nanite',True)
        mat.set_editor_property('used_with_instanced_static_meshes',True)
        E.save_loaded_asset(mat,False)
        report['facade_materials'].append(title)
    return tex[bytitle['柱廊饰面']['albedo']]

def light_material():
    s=Surfaces.Surface('TerraceLight',True)
    tint=s.make('VertexColor')
    s.link(tint,'BASE_COLOR')
    s.link(s.times(tint,s.scalar('PanelLuminance',.431)),'EMISSIVE_COLOR')
    s.link(s.scalar('Roughness',.43),'ROUGHNESS')
    for prop in ['used_with_nanite','used_with_instanced_static_meshes']:s.m.set_editor_property(prop,True)
    return s.save()

def dining_lights(level):
    # All area emitters face down or into the room. Limit overlap to the
    # nearby furniture and never put a shadow map on a small interior light.
    scale={'Campus':1.,'CampusEvening':.54,'CampusNight':.37}[level]
    def panel(name,x,y,z,width,height,power,radius,tint=(1.,.802,.565),pitch=-90.,yaw=0.):
        light=actors.spawn_actor_from_class(u.RectLight,u.Vector(x*100,y*100,z*100),
            u.Rotator(roll=0.,pitch=pitch,yaw=yaw))
        light.set_actor_label(prefix+name)
        light.set_folder_path('GDUT/22 Street details')
        c=light.get_component_by_class(u.RectLightComponent)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_light_color(u.LinearColor(*tint,1.))
        for k,v in [('source_width',width*100.),('source_height',height*100.),
                    ('attenuation_radius',radius*100.),('cast_shadows',False),
                    ('max_draw_distance',4600.),('max_distance_fade_range',1150.),
                    ('specular_scale',.087),('volumetric_scattering_intensity',0.),
                    ('indirect_lighting_intensity',.55)]:
            c.set_editor_property(k,v)
        c.set_intensity(power*scale)
    for i,depth in enumerate([1.48,5.26,8.96,12.6,16.23]):
        panel('HallCove%d'%i,-32.04-depth,-345.54,4.026,3.68,1.3,
              [7.6,13.6,14.82,14.82,12.6][i],6.76,(1.,.857,.674))
    for s in (-1,1):
        for i,depth in enumerate([9.51,13.74]):
            panel('HallWing%d_%d'%(s,i),-32.04-depth,-345.54+s*5.636,3.804,
                  1.624,2.32,9.67,5.54)
    for i in range(3):
        panel('HotCounter%d'%i,-47.92,-345.54+(i-1)*5.41,3.83,4.42,.59,
              9.47,4.56,(1.,.812,.577),-18.,180.)
    panel('DoorHeader',-30.18,-345.54,4.315,6.72,.433,3.12,2.84,
          (1.,.851,.635),-23.,180.)
    panel('TerraceFascia',-938.862,-396.69,4.813,5.13,.51,3.56,2.21,
          (1.,.928,.843),-19.,90.)
    panel('TeaPrep',-938.862,-392.991,3.823,3.384,.443,2.18,2.827,
          (1.,.836,.668),-68.,90.)
    panel('MarketStair',124.58,-514.455,3.799,2.56,.53,5.94,4.37,
          (1.,.91,.78),-64.,-90.)

def terrace_lights(level):
    if level=='Campus':return
    for label,(x,y,z),size,tint,power in [
        ('Sign',(-938.86,-395.54,4.32),460,(1.,.045,.081),252.),
        ('Counter',(-938.86,-395.15,3.805),420,(1.,.657,.344),275.),
        ('Lobby',(-944.16,-395.61,4.234),438,(.58,.784,1.),244.)]:
        actor=actors.spawn_actor_from_class(u.RectLight,u.Vector(x*100,y*100,z*100),u.Rotator(roll=0,pitch=-69,yaw=-90))
        actor.set_actor_label(prefix+label)
        actor.set_folder_path('GDUT/22 Street details')
        c=actor.get_component_by_class(u.RectLightComponent)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_light_color(u.LinearColor(*tint,1.))
        c.set_intensity(power*(.036 if level.endswith('Evening') else .059))
        for field,value in [('max_draw_distance',3800.),('max_distance_fade_range',990.),
                            ('volumetric_scattering_intensity',0.),('source_width',float(size)),('source_height',32.),('attenuation_radius',532.),('cast_shadows',False)]:
            c.set_editor_property(field,value)


def library(aggregate):
    task=u.AssetImportTask()
    for key,value in [('filename',str(root/'SourceArt'/'Closeup.glb')),('destination_path',folder),
                      ('automated',True),('replace_existing',True),('save',True),('async_',False)]:
        task.set_editor_property(key,value)
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    task.get_objects()
    mat=finish()
    light=light_material()
    hall=finish(True)
    stone=finish(aggregate=aggregate)
    result={}
    for path in E.list_assets(folder,recursive=True,include_folder=False):
        mesh=E.load_asset(path)
        if not isinstance(mesh,u.StaticMesh):continue
        tag=next((name for name in names if name in mesh.get_name()),None)
        if not tag:continue
        surface=mat
        if tag=='WestFourLights':surface=light
        elif tag=='EastTwoDoor':surface=hall
        elif tag in ('RoofFold','SlabDrip','PierReturn','DormRecess','LabRecess','WashBasin'):
            surface=stone
        mesh.set_material(0,surface)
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
    # The solid walls, slabs and full-size building shells already contribute
    # to the global distance field. Skip their duplicate thin trim in Lumen
    # while preserving raster coverage, specular response and cast shadows.
    if name in facades or name.startswith(('LeafDrift','StreetFlange','PathFlange','StreetGrate')):
        a.get_component_by_class(u.HierarchicalInstancedStaticMeshComponent).set_editor_property(
            'affect_distance_field_lighting',False)
    # A property edit on BP_Grove can recreate its component. Reacquire
    # the live component before applying the mesh, transforms and distances.
    c=a.get_component_by_class(u.HierarchicalInstancedStaticMeshComponent)
    c.set_static_mesh(mesh)
    c.set_collision_profile_name('NoCollision')
    c.set_cull_distances(*ranges.get(re.sub(r'\d+$','',name),(3800,5900)))
    if name in facades:c.set_cull_distances(7100,11000)
    if name in ('RainElbow','ClassVent','DormVent','LobbyVent'):c.set_cull_distances(4200,6700)
    if name in gallery:
        c.set_cull_distances(4500,7200)
    if name in ('PleatedDrape','StudyCurtain'):
        c.set_cast_shadow(False)
    if name in ('ClothesLine','HangingLinen','GalleryTray','WashBasin'):c.set_cull_distances(3500,5500)
    if name=='CondenserFace':c.set_cull_distances(2350,3800)
    if name in ('SlabDrip','PierReturn'):c.set_cull_distances(4300,6700)
    if name in ('ClassVent','DormVent','RainElbow','GalleryTray'):
        c.set_cull_distances(3250,5100)
    if name in dining:c.set_cull_distances(13500,18200)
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
        # The generic service entrance occupies the same space as the
        # photographed commercial centre. Remove only that old insert and
        # its door collision, retaining the structural walls and base floor.
        sm=actor.get_component_by_class(u.StaticMeshComponent)
        if sm:
            asset=sm.get_editor_property('static_mesh')
            key=re.search(r'CampusMesh_(\d+)',asset.get_name()) if asset else None
            if key and records[int(key.group(1))]['name'] in ('服务中心 · 入口构架','服务中心 · 雨棚与门窗'):
                actor.modify();sm.modify()
                actor.set_actor_hidden_in_game(True)
                sm.set_visibility(False,True)
                sm.set_collision_profile_name('NoCollision')
                continue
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
    for tag in terrace:buckets[tag].append(u.Transform(location=u.Vector(-93886.2,-39487.3,169.6)))
    for name,(x,y,z,yaw) in dining.items():
        buckets[name].append(u.Transform(location=u.Vector(x*100,y*100,z*100),
            rotation=u.Rotator(roll=0,pitch=0,yaw=yaw)))
    for name,x,y,z,yaw,*scale in ground:
        size=u.Vector(scale[0],scale[0] if name=='PierReturn' else 1.,scale[1]) if scale else u.Vector(1.,1.,1.)
        buckets[name].append(u.Transform(location=u.Vector(x,y,z),rotation=u.Rotator(roll=0,pitch=0,yaw=yaw),scale=size))
    if seen!=ref_count or not ground:raise RuntimeError('Incomplete anchors '+repr((seen,ref_count,len(ground))))
    for name,rows in buckets.items():add_group(name,rows,meshes[name],group)
    terrace_lights(level)
    dining_lights(level)
    actors.clear_actor_selection_set()
    if not levels.save_current_level():raise RuntimeError('Cannot save '+level)
    report['levels'][level]={name:len(rows) for name,rows in buckets.items() if rows}
    save_report()
try:
    if not (root/'Saved'/'GDUT-generated').is_file():raise RuntimeError('Expected generated GDUT project')
    state=json.loads((root/'Saved'/'GDUT-import.json').read_bytes())
    if state['axes']!=[[0,1],[2,1],[1,1]]:raise RuntimeError('Unknown source basis')
    meshes=library(architectural_finishes())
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
    import CollisionRuns
    report['physics']=CollisionRuns.install(root,records)
    import Precinct
    report['precinct']=Precinct.install(root,anchors['sha256'])
    report['completed']=True
    save_report()
except Exception:
    report['error']=traceback.format_exc()
    save_report()
    raise
