"""Commit the checked lighting variant to the three generated campus maps."""
import sys,json,traceback
from pathlib import Path
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
if not (root/'Saved'/'GDUT-generated').is_file():
    raise RuntimeError('Unrecognised map source.')
sys.path.insert(0,str(root/'Tools'))
import World
asset=u.EditorAssetLibrary
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
status={'completed':False,'levels':{},'nanite':[],'instanced':[],'issues':[]}
report=root/'Saved'/'GDUT-polish.json'
def log():
    report.write_text(json.dumps(status,indent=2,ensure_ascii=False),encoding='utf8')
def save_usage():
    # Ensure packaged rendering is identical to the renderer in the editor,
    # which can otherwise set usage flags at run time and leave them unsaved.
    instanced=set()
    for a in actors.get_all_level_actors():
        for c in a.get_components_by_class(u.InstancedStaticMeshComponent):
            for i in range(c.get_num_materials()):
                m=c.get_material(i)
                if m and isinstance(m,u.Material):instanced.add(m.get_name())
    for path in asset.list_assets('/Game/GDUT/Surfaces',recursive=False,include_folder=False):
        mat=asset.load_asset(path)
        if not isinstance(mat,u.Material):continue
        for field,k in [('used_with_nanite','nanite'),('used_with_instanced_static_meshes','instanced')]:
            if k=='instanced' and mat.get_name() not in instanced:continue
            if k=='nanite' and mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT:continue
            try:
                if not mat.get_editor_property(field):
                    mat.set_editor_property(field,True)
                if mat.get_editor_property(field):status[k].append(mat.get_name())
            except Exception as e:
                if len(status['issues'])<3:status['issues'].append(str(e))
        # UE may infer these flags when opening a map without dirtying the
        # package. Explicitly persist them so the cooked permutations exist.
        mat.modify()
        u.MaterialEditingLibrary.recompile_material(mat)
        if not asset.save_loaded_asset(mat,False):
            raise RuntimeError('Cannot persist '+mat.get_name())
    if not asset.save_directory('/Game/GDUT/Surfaces',False,False):
        raise RuntimeError('Cannot save the surface library')
try:
    for level in ('Campus','CampusEvening','CampusNight'):
        if not levels.load_level('/Game/GDUT/'+level):raise RuntimeError(level)
        status['levels'][level]=World.balance(level!='Campus',level.endswith('Night'))
        if level=='Campus':save_usage()
        actors.clear_actor_selection_set()
        if not levels.save_current_level():raise RuntimeError('Cannot save '+level)
        log()
    status['completed']=True
except Exception:
    status['trace']=traceback.format_exc()
    raise
finally:log()
