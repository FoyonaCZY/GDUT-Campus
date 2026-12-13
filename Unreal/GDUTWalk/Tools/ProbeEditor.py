"""Check first person content and editor features before running the GLB importer."""
import unreal as u
import json
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
info={}
for k in ['BP_FirstPersonGameMode','BP_FirstPersonPlayerController','BP_FirstPersonCharacter']:
    cls=u.EditorAssetLibrary.load_blueprint_class('/Game/FirstPerson/Blueprints/'+k)
    info[k]=cls.get_path_name() if cls else None
    if k=='BP_FirstPersonCharacter' and cls:
        c=u.get_default_object(cls)
        info['walk']=c.character_movement.max_walk_speed
        info['height']=c.capsule_component.get_scaled_capsule_half_height()
for k in ['SubobjectDataSubsystem','MaterialEditingLibrary','EditorActorSubsystem','EditorLoadingAndSavingUtils','StaticMeshEditorSubsystem','AssetImportTask']:
    info[k]=bool(getattr(u,k,None))
for k in ['IMC_Default','IMC_MouseLook']:
    info[k]=u.EditorAssetLibrary.does_asset_exist('/Game/Input/'+k)
(root/'Saved'/'GDUT-probe.json').write_text(json.dumps(info,indent=2),encoding='utf8')
u.log('GDUT Probe '+repr(info))
