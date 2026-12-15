"""Reload native assets, audit placements, and trace the documented walking routes."""
import json,re,traceback,sys
from pathlib import Path
import unreal as u

folder=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(folder/'Tools'))
import NativeGeometry
import CollisionRuns
import Precinct
report=folder/'Saved'/'GDUT-validation.json'
source=json.loads((folder/'SourceArt'/'placements.json').read_text(encoding='utf8'))
state=json.loads((folder/'Saved'/'GDUT-import.json').read_text(encoding='utf8'))
wanted={m['id']:len(m['placements']) for m in source['meshes']}
axes=state['axes']
def xyz(p):return u.Vector(*[p[i]*s*100 for i,s in axes])
def point(v):return [round(v.x,2),round(v.y,2),round(v.z,2)]
summary={'native':[],'errors':[],'version':u.SystemLibrary.get_engine_version()}
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)

def trace(world,a,b,complex=False):
    return u.SystemLibrary.line_trace_single(world,xyz(a),xyz(b),u.TraceTypeQuery.TRACE_TYPE_QUERY1,complex,[],u.DrawDebugTrace.NONE,False)

def audit(name):
    if not levels.load_level('/Game/GDUT/'+name):
        raise RuntimeError("Map load failed "+name)
    objects=actors.get_all_level_actors()
    world=editor.get_editor_world()
    actual={};missing=[];checkpoints=[];sun=[];nanite=0;collisions=0;lamps=0;boundaries=0;assigned=0
    street={}
    hidden_proxies=0
    detail_file=folder/'Saved'/'GDUT-closeup.json'
    detail=json.loads(detail_file.read_bytes()) if detail_file.exists() else {}
    expected=detail.get('levels',{}).get(name)
    physics=detail.get('physics')
    strips={}
    scene=detail.get('precinct')
    precinct={}
    pieces={}
    if scene:
        manifest=json.loads((folder/'SourceArt'/'precinct.json').read_bytes())
        if manifest['sha256']!=source['sha256']:raise ValueError('Outdated precinct positions')
        pieces={m['name']:m for m in manifest['objects']}
    glows=set()
    note={'map':name,'actors':len(objects),'missing_materials':missing,'spawn':checkpoints,'sun':sun}
    summary['native'].append(note)
    for actor in objects:
        if isinstance(actor,u.PlayerStart):
            tag=str(actor.get_editor_property('player_start_tag'))
            pos=actor.get_actor_location()
            spawn_ok=False
            for cm in (0,15,-15):
                a=pos+u.Vector(cm,cm,-44)
                b=pos+u.Vector(cm,cm,-170)
                hit=u.SystemLibrary.line_trace_single(world,a,b,u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],u.DrawDebugTrace.NONE,False)
                if hit:
                    spawn_ok=True
                    break
            checkpoints.append({'id':tag,'location':point(pos),'floor':spawn_ok})
        if isinstance(actor,u.PointLight):lamps+=1
        if isinstance(actor,u.DirectionalLight):
            sun.append(str(actor.get_actor_rotation()))
        for comp in actor.get_components_by_class(u.StaticMeshComponent):
            mesh=comp.get_editor_property('static_mesh')
            if not mesh:continue
            if actor.get_actor_label().startswith(Precinct.PREFIX):
                key=actor.get_actor_label()[len(Precinct.PREFIX):]
                if key not in pieces:raise ValueError('Unexpected precinct mesh '+key)
                record=pieces[key]
                precinct[key]=comp.get_instance_count()
                expected_profile='BlockAll' if record['collision'] else 'NoCollision'
                if record['finish']=='Source':
                    idx=record['source']
                    if (mesh.get_name()!='CampusMesh_%03d'%idx or not comp.is_visible()
                            or str(comp.get_collision_profile_name())!=expected_profile
                            or precinct[key]!=len(record['poses'])):
                        summary['errors'].append([name,'invalid planting group',key])
                    continue
                surface='StreetDetail' if record['finish']=='Cycle' else Precinct.FINISHES[record['finish']]
                if (mesh.get_name()!=key or not comp.is_visible()
                        or str(comp.get_collision_profile_name())!=expected_profile
                        or precinct[key]!=len(record['poses'])
                        or comp.get_material(0).get_name()!='M_'+surface
                        or not u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_nanite_settings(mesh).get_editor_property('enabled')):
                    summary['errors'].append([name,'invalid precinct group',key])
                continue
            match=re.search(r'CampusMesh_(\d+)',mesh.get_name())
            if not match:
                if actor.get_actor_label().startswith(CollisionRuns.PREFIX):
                    key=actor.get_actor_label()
                    setup=mesh.get_editor_property('body_setup')
                    if (mesh.get_name()!=key or comp.is_visible() or str(comp.get_collision_profile_name())!='BlockAll'
                            or not setup or setup.get_editor_property('collision_trace_flag')!=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE):
                        summary['errors'].append([name,'invalid static collision run',key])
                    strips[key]=comp.get_instance_count()
                if actor.get_actor_label().startswith('StreetDetail_'):
                    key=actor.get_actor_label()[len('StreetDetail_'):]
                    street[key]=comp.get_instance_count()
                    if (not comp.is_visible() or str(comp.get_collision_profile_name())!='NoCollision'
                            or not u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_nanite_settings(mesh).get_editor_property('enabled')):
                        summary['errors'].append([name,'invalid street detail',key])
                if isinstance(comp,u.InstancedStaticMeshComponent) and actor.get_actor_label()=='湖岸与地图边缘':
                    boundaries+=comp.get_instance_count()
                continue
            idx=int(match[1])
            count=comp.get_instance_count() if isinstance(comp,u.InstancedStaticMeshComponent) else 1
            if expected and source['meshes'][idx]['name'] in ('自行车','木长椅','分类垃圾箱'):
                if comp.is_visible():summary['errors'].append([name,'visible collision proxy',idx])
                hidden_proxies+=count
            if idx not in actual:
                body=mesh.get_editor_property('body_setup')
                if body and body.get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:collisions+=1
                for j in range(comp.get_num_materials()):
                    mat=comp.get_material(j)
                    if not mat or '/Game/GDUT/Surfaces/' not in mat.get_path_name():missing.append([idx,j])
                    else:
                        assigned+=1
                        if mat.get_name().startswith(('MI_Night_','MI_Dusk_')):glows.add(mat.get_name())
                settings=u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_nanite_settings(mesh)
                layer=source['meshes'][idx]['layer'][:2]
                enabled=settings.get_editor_property('enabled')
                if enabled:nanite+=1
                if layer in NativeGeometry.WALKABLE and enabled:
                    if (settings.get_editor_property('fallback_target')!=u.NaniteFallbackTarget.PERCENT_TRIANGLES
                        or settings.get_editor_property('fallback_percent_triangles')<.9999):
                        summary['errors'].append([name,'incomplete walk geometry',idx])
                if layer=='23' and not enabled:
                    summary['errors'].append([name,'missing joinery Nanite',idx])
                if layer in ('16','24') and enabled:
                    summary['errors'].append([name,'unsupported translucent geometry',idx])
                if layer=='18' and (not enabled or settings.get_editor_property('shape_preservation')!=u.NaniteShapePreservation.PRESERVE_AREA):
                    summary['errors'].append([name,'invalid crown settings',idx])
            if scene and idx in scene.get('hidden',[]):
                if comp.is_visible() or str(comp.get_collision_profile_name())!='NoCollision':
                    summary['errors'].append([name,'unretired low tree',idx])
            actual[idx]=actual.get(idx,0)+count
            if mesh.get_name().startswith('CampusMesh_') and source['meshes'][idx]['layer'].startswith(('12 ','14 ','15 ','18 ','19 ','21 ','23 ','24 ')):
                if str(comp.get_collision_profile_name())!='NoCollision':summary['errors'].append([name,'scenery must not block',idx])
            if physics and source['meshes'][idx]['layer'][:2] in CollisionRuns.LAYERS:
                if not comp.is_visible() or str(comp.get_collision_profile_name())!='NoCollision':
                    summary['errors'].append([name,'duplicated physical module',idx])
    if scene:
        if precinct!=scene['levels'][name] or set(precinct)!=set(pieces):
            summary['errors'].append([name,'missing street assemblies'])
        note['precinct']={k:precinct[k] for k in sorted(precinct)}
    if physics:
        note['collision_runs']=sum(strips.values())
        if strips!={key:rec[2] for key,rec in physics['members'].items()}:
            summary['errors'].append([name,'incomplete static collision runs'])
        for layer in CollisionRuns.LAYERS:
            total=sum(c*w for k,w,c in physics['members'].values() if k==layer)
            source_count=sum(len(m['placements'])for m in source['meshes'] if m['layer'][:2]==layer)
            if total!=source_count:summary['errors'].append([name,'lost collision coverage',layer])
    if expected:
        note.update(street_details=street,hidden_proxies=hidden_proxies)
        if street!=expected or hidden_proxies!=sum(v for k,v in street.items() if k.startswith(('StreetCycle','StreetBench','StreetBins'))):
            summary['errors'].append([name,'detail counts do not match',street,hidden_proxies])
    note.update(meshes=len(actual),placements=sum(actual.values()),nanite_meshes=nanite,complex_colliders=collisions,lamps=lamps)
    note.update(boundary_segments=boundaries,surface_slots=assigned)
    if assigned!=state['slots']:summary['errors'].append([name,'material slots',assigned,state['slots']])
    if boundaries!=len(json.loads((folder/'SourceArt'/'limits.json').read_bytes())):summary['errors'].append([name,'limits',boundaries])
    if collisions!=len(wanted):summary['errors'].append([name,'missing mesh collision',collisions])
    if actual!=wanted:
        summary['errors'].append([name,'counts',[(k,n,actual.get(k,0)) for k,n in wanted.items() if actual.get(k,0)!=n][:25]])
    if {p['id'] for p in checkpoints}!={'Gate',*['Spot%02d'%i for i in range(2,1+len(json.loads((folder/'SourceArt'/'starts.json').read_bytes())))]}:
        summary['errors'].append([name,'missing start',len(checkpoints)])
    if missing:summary['errors'].append([name,'missing materials',missing[:10]])
    if not sun:summary['errors'].append([name,'no directional light'])
    note['glow_materials']=len(glows)
    if name!='Campus':
        prefix='MI_Night_' if name.endswith('Night') else 'MI_Dusk_'
        if not {prefix+n for n in ('Stacks','LibraryScreen','Canteen','DisplayRack','MenuBox','Garden')}.issubset(glows):
            summary['errors'].append([name,'missing light surfaces',sorted(glows)])
        if lamps<=state['reading_lamps']:summary['errors'].append([name,'no road lights'])
    elif glows or lamps!=state['reading_lamps']:summary['errors'].append([name,'day lighting'])
    fail=[c['id']for c in checkpoints if not c['floor']]
    if fail:summary['errors'].append([name,'floor',fail])
    hit_tests=[]
    extra=[
        ('图书馆服务台上方',[244.936,7.503,144.205],[244.936,7.503,146.282],False),
        ('图书馆运书车搁板',[241.108,6.723,144.922],[241.108,6.036,144.922],True),
        ('东一红柱基脚',[234.461,.361,-512.023],[234.461,.361,-512.671],True),
        ('还书机箱体',[255.32,7.10,137.354],[253.56,7.10,137.354],True),
        ('图书馆东门外走道',[256.94,7.14,133.41],[256.94,7.14,141.72],False),
        ('东一外花池',[246.069,1.12,-515.624],[246.069,.266,-515.624],True),
        ('东一花池前净空',[243.39,1.214,-516.982],[246.161,1.214,-520.56],False),
    ] if scene else []
    for label,a,b,block in extra+[
        ('南门第一处平台',[433.49,1.184,593.57],[433.49,.89,593.57],True),
        ('南门第二处平台',[433.49,2.774,585.03],[433.49,2.439,585.03],True),
        ('南门第三处平台',[433.49,4.37,576.98],[433.49,4.019,576.98],True),
        ('南门平台一净空',[433.49,1.266,595.39],[433.49,1.266,591.71],False),
        ('南门平台二净空',[433.49,2.87,587.07],[433.49,2.87,583.49],False),
        ('南门平台三净空',[433.49,4.241,578.77],[433.49,4.241,575.18],False),
        ('南门地坪',[447,1.68,628],[447,-.05,628],True),
        ('正门平台',[435,6.4,565],[435,4.2,565],True),
        ('图书馆门外铺装',[254.76,5.932,142.395],[254.76,5.391,142.395],True),
        ('图书馆门外通道',[258.03,6.815,140.77],[250.137,6.815,140.77],False),
        ('图书馆门外另一侧',[258.12,6.815,144.127],[250.137,6.815,144.127],False),
        ('图书馆平台',[256,6.3,140],[256,5.15,140],True),
        ('图书馆外墙',[277,1.6,126],[247,1.6,126],True),
        ('湖岸',[360,1.5,328],[325,1.5,328],True),
        ('图书馆西桥',[122,.95,219],[122,-.43,219],True),
        ('半岛步桥',[220.5,.95,272.5],[220.5,-.43,272.5],True),
        ('半岛游径',[265.9,.73,293.25],[265.9,.10,293.25],True),
        ('教六桥面',[131.7,9.33,-154],[131.7,8.01,-154],True),
        ('教六桥下净空',[153.,1.62,-154.],[121.,1.62,-154.],False),
        ('室内栏杆圆管',[207.31,6.6034,140.19],[207.69,6.6034,140.19],True),
        ('室内栏杆间隙',[207.31,6.462,140.19],[207.69,6.462,140.19],False),
        ('宿舍真窗洞',[366.88,11.36,-325.719],[366.88,11.36,-327.51],False),
        ('宿舍窗内侧屏墙',[366.88,11.36,-327.51],[366.88,11.36,-328.37],True),
        ('宿舍两处洞口间墙垛',[367.71,11.345,-326.02],[367.71,11.345,-326.891],True),
        ('教三真窗洞',[333.64,1.676,29.2],[333.64,1.676,27.702],False),
        ('教三窗内侧屏墙',[333.64,1.676,27.71],[333.64,1.676,26.32],True),
        ('东一食堂双重门厅',[208.48,1.774,-514.88],[208.48,1.774,-528.32],False),
        ('东一弧廊左侧上行',[227.214,2.665,-508.61],[227.214,2.665,-515.36],False),
        ('东一弧廊右侧上行',[230.881,2.665,-508.61],[230.881,2.665,-515.36],False),
        ('东一食堂弧廊上平台',[228.982,1.984,-514.612],[228.982,.97,-514.612],True),
        ('东一食堂弧廊中平台',[228.982,.963,-511.02],[228.982,.21,-511.02],True),
        ('东一食堂平台',[171.16,6.12,-534.3],[171.16,4.89,-534.3],True),
        ('临水连桥',[265,.95,526],[265,-.4,526],True),
        ('图书馆北梯平台',[268,4.1,123.02],[268,2.3,123.02],True),
        ('图书馆南梯平台',[268,4.1,161.77],[268,2.3,161.77],True),
        ('图书馆北侧净空',[268,4.1,113.6],[268,2.3,113.6],False),
        ('图书馆南侧净空',[268,4.1,172.1],[268,2.3,172.1],False),
        ('图书馆主梯下穿行',[263.03,1.73,133.2],[263.03,1.73,152.51],False),
        ('文活北侧平台',[31,3,-116.25],[31,1.65,-116.25],True),
        ('文活南侧平台',[31,3,-76.25],[31,1.65,-76.25],True),
        ('东二首休息平台',[-27.103,2.24,-356.705],[-27.103,1.78,-356.705],True),
        ('东二上休息平台',[-30.52,3.75,-360.652],[-30.52,3.42,-360.652],True),
        ('东二梯下径向净空',[-32.60,1.82,-360.002],[-24.401,1.82,-362.562],False),
        ('东二梯顶转入弧廊',[-30.423,6.68,-366.849],[-37.135,6.68,-363.616],False),
        ('东二旧直梯已移除',[-25.19,3.7,-356.30],[-25.19,1.62,-356.30],False),
        ('商业中心上层南廊',[119.72,5.85,-514.61],[127.03,5.85,-514.61],False),
        ('商业中心上层西翼',[119.73,5.85,-515.37],[112.01,5.85,-515.37],False),
        ('商业中心上层东翼',[127.03,5.85,-515.37],[134.77,5.85,-515.37],False),
        ('商业中心东侧转角',[127.03,5.85,-514.61],[127.03,5.85,-515.37],False),
        ('商业中心半层平台',[124.581,2.89,-520.04],[124.581,1.977,-520.04],True),
        ('商业中心楼梯上空',[124.597,5.97,-518.79],[124.597,3.18,-518.79],False),
        ('东二二号门',[-29.68,2.21,-345.54],[-36.16,2.21,-345.54],False),
        ('东二入厅至取餐口',[-31.46,2.06,-345.54],[-50.12,2.06,-345.54],False),
        ('东二后排横向过道',[-47.8,1.94,-352.34],[-47.8,1.94,-338.74],False),
        ('东二内场地面',[-43.55,1.04,-345.54],[-43.55,.412,-345.54],True),
        ('东二档口柜台',[-48.95,1.23,-345.54],[-52.01,1.23,-345.54],True),
        ('西四玻璃门净空',[-938.86,3.07,-397.58],[-938.86,3.07,-392.66],False),
        ('西四转角挑台退让',[-938.9,4.44,-395.53],[-938.9,7.3,-395.53],False),
        ('西四转角二层',[-943.,5.71,-395.66],[-943.,4.99,-395.66],True),
        ('东二食堂外梯',[-31.46,6.1,-366.35],[-31.46,4.94,-366.35],True),
        ('图书馆进门',[258.,7.12,142.395],[233.21,7.12,142.395],False),
        ('馆内采光顶',[219.26,36.7,142.14],[219.26,34.,142.14],True),
        ('图书馆挑空',[219.26,34.02,142.14],[219.26,1.,142.14],False),
        ('教学楼中轴北段',[220.55,4.98,-12.35],[220.55,4.98,-52.6],False),
        ('白棚采光井',[219.21,5.34,-2.13],[219.21,.61,-2.13],False),
        ('采光井绿栏杆',[219.19,4.263,8.85],[219.19,4.263,4.21],True),
        ('白棚西线',[214.297,4.98,11.16],[214.297,4.98,-52.6],False),
        ('白棚东线',[224.21,4.98,11.16],[224.21,4.98,-52.6],False),
        ('教四教六露天庭院',[219.25,26.,-96.72],[219.25,3.64,-96.72],False),
        ('与咖啡店同层的草坪',[219.25,3.725,-96.72],[219.25,3.146,-96.72],True),
        ('融合中心门前',[236.41,4.92,-62.14],[236.41,4.92,-77.156],False),
        ('融合中心玻璃门',[236.41,4.76,-71.028],[240.157,4.76,-71.028],True),
        ('通往咖啡店的横廊',[236.41,4.92,-77.16],[202.13,4.92,-77.16],False),
        ('咖啡店玻璃门',[202.13,4.92,-77.16],[199.06,4.92,-77.16],True),
        ('店前右转到北侧廊道',[201.91,4.92,-77.16],[201.91,4.92,-110.087],False),
        ('教六玻璃栏杆外侧',[199.441,4.11,-95.25],[201.731,4.11,-95.25],True),
        ('教六玻璃栏杆',[201.731,4.11,-95.25],[199.441,4.11,-95.25],True),
        ('下沉花园上方',[190.16,5.512,-94.76],[190.16,1.325,-94.76],False),
        ('北口橙色隔栏通道',[214.632,4.812,-131.225],[214.632,4.812,-141.6],False),
        ('教三教五露天走道',[219.25,26.,-23.58],[219.25,4.23,-23.58],False),
        ('教六花径',[168.21,1.64,-36.8],[168.21,1.64,-70.8],False),
        ('西生活区东门',[-470.6,1.6,-406.5],[-581.,1.6,-406.5],False),
        ('西三绿棚坡面',[-495.61,3.717,-366.879],[-495.61,1.2,-366.879],True),
        ('西三坡道净空',[-495.241,2.292,-378.83],[-496.416,6.979,-339.298],False),
        ('创新科技楼桥下',[270.,1.61,-148.4],[454.,1.61,-148.4],False),
        ('环教北路反向',[454.,1.61,-151.431],[271.,1.61,-151.431],False),
        ('创新科技楼中庭',[357.837,1.61,-158.9],[357.837,1.61,-185.9],False),
        ('三饭上层环廊',[-495.84,6.924,-338.837],[-495.84,6.924,-322.837],False),
        ('西三沿街步道',[-489.07,1.618,-383.81],[-493.398,1.618,-347.069],False),
        ('三饭实拍北段',[-490.974,1.611,-380.156],[-489.6561,1.612,-356.794],False),
        ('三饭实拍弯道',[-489.6561,1.612,-356.794],[-491.775,1.612,-342.297],False),
        ('三饭实拍转角',[-491.775,1.612,-342.297],[-491.585,1.61,-330.429],False),
        ('西六台阶衔接',[-602.,.82,-399.474],[-602.,.56,-399.474],True),
        ('西六底面',[-617.27,.926,-394.524],[-617.27,-.93,-394.524],True),
        ('西六下沉商街',[-611.77,.76,-394.524],[-631.07,.76,-394.524],False),
        ('西六上层',[-607.5,2.143,-398.19],[-649.5,2.143,-398.19],False),
        ('西六挡墙',[-616.,.23,-394.524],[-616.,.23,-398.46],True),
        ('西区东门棚下',[-494.5,1.681,-408.22],[-481.5,1.681,-408.22],False),
        ('西区东门宽道',[-481.5,1.681,-405.3],[-494.5,1.681,-405.3],False),
        ('西区东门岗亭',[-492.,.63,-411.56],[-486.,.63,-411.56],True),
        ('西区东门隔栏',[-488.,1.109,-408.22],[-488.,1.109,-405.3],True),
        ('西区北行',[-581.35,1.51,-406.5],[-581.35,1.51,-502.],False),
        ('西三宿舍门廊',[-579.,1.4,-502.],[-478.,1.4,-502.],False),
        ('西四平接入口',[-922.42,1.64,-397.639],[-937.416,2.69,-397.639],False),
        ('西四平台顶面',[-937.4,1.86,-397.6],[-937.4,1.1,-397.6],True),
        ('西三穿堂',[-568.54,1.65,-506.],[-568.54,1.65,-526.686],False),
        ('西三首跑',[-564.204,1.615,-526.686],[-561.174,3.18,-526.686],False),
        ('西三半平台',[-560.44,1.95,-528.],[-560.44,1.55,-528.],True),
        ('西三顶层出口',[-561.174,19.409,-529.296],[-565.04,21.004,-529.296],False),
        ('西三上层楼廊',[-564.62,7.995,-524.441],[-527.63,7.995,-524.441],False),
        ('西三宿舍入口',[-568.,1.4,-502.],[-568.,1.4,-519.],False),
        ('东一食堂正门',[208.48,1.44,-506.71],[208.48,1.44,-514.72],False),
        ('体育馆天桥',[-313.83,7.21,-238.2],[-313.83,5.67,-238.2],True),
        ('篮球场A区通道',[-221.5,1.41,26.4],[-221.5,1.41,128.4],False),
        ('篮球场B区通道',[-334.5,1.41,5.65],[-334.5,1.41,107.65],False),
        ('湖西篮球场通道',[-24.87,1.41,115.8],[-24.87,1.41,212.8],False),
        ('湖西独立足球场',[16.4,1.42,97.66],[16.4,1.42,205.58],False),
        ('白棚花钵',[219.196,4.8,-17.37],[219.196,3.7,-17.37],True),
        ('排球场通道',[-443.535,1.48,34.51],[-443.535,1.48,91.51],False),
        ('排球场横道',[-461.86,1.42,61.473],[-410.86,1.42,61.473],False),
        ('排球场分隔网',[-453.34,1.42,60.8],[-453.34,1.42,65.5],True),
        ('生活东区东门',[292.275,1.51,-528.153],[271.81,1.51,-509.04],False),
        ('东苑三横路',[257.47,1.51,-503.02],[151.47,1.51,-503.02],False),
        ('生活东区西门',[-184.66,1.51,-406.5],[-118.66,1.51,-406.5],False),
        ('生活西区西门',[-1040.32,1.51,-406.5],[-972.32,1.51,-406.5],False),
        ('西门河道上方',[-1010.1,1.48,-406.5],[-1010.1,-.31,-406.5],True),
        ('生活西区北门',[-581.39,1.51,-611.87],[-581.39,1.51,-555.87],False),
        ('教学区东门',[842.,1.51,63.72],[798.,1.51,67.4],False),
        ('西北门',[-511.42,1.4,-214.23],[-508.,1.4,-194.53],False),
        ('环教西路',[-508.52,1.41,-193.88],[-508.52,1.41,-77.88],False),
        ('西区南缘绿地',[-567.,1.4,-255.],[-545.,1.4,-221.],True),
        ('西区健身带旁',[-565,1.4,-502],[-481,1.4,-502],False),
        ('田径场看台底层',[-253,1.4,-123],[-274,1.4,-123],False),
        ('广工通道',[96,1.42,-185],[96,1.42,-243],False),
        ('挑战路',[95.8,1.4,59],[95.8,1.4,-131],False),
        ('西区',[ -588,1.4,-406.5],[-756,1.4,-406.5],False),
        ('草坪球场',[-195,1.5,-38],[-195,1.5,-128],False)]:
        result=trace(world,a,b)
        hit_tests.append([label,result is not None,block])
        if (result is not None)!=block:summary['errors'].append([name,label,'unexpected collision state'])
    note['routes']=hit_tests
    report.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
try:
    mode=u.EditorAssetLibrary.load_blueprint_class('/Game/FirstPerson/Blueprints/BP_FirstPersonGameMode')
    pawn=u.get_default_object(mode).get_editor_property('default_pawn_class')
    summary['pawn']=pawn.get_path_name() if pawn else ''
    import Pace
    summary['movement']=Pace.validate()
    if 'BP_FirstPersonCharacter' not in summary['pawn']:summary['errors'].append('Missing walking character')
    audit('Campus');audit('CampusEvening');audit('CampusNight')
    summary['completed']=not summary['errors']
except Exception:
    summary['errors'].append(traceback.format_exc());summary['completed']=False
finally:
    report.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
    u.log('GDUT validation '+str(summary['completed']))
    if not summary['completed']:u.log_error('GDUT failed checks: '+str(summary['errors'][:3]))
