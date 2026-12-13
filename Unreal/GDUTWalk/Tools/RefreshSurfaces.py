"""Update the lake, turf and leaf graphs after the editor comparison pass."""
import json,sys,traceback
from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import Surfaces
if not (root/'Saved'/'GDUT-generated').is_file():raise RuntimeError('Expected a generated campus.')
art=root/'SourceArt'
status={'completed':False,'updated':[]}
try:
    rows=json.loads((art/'materials.json').read_bytes())
    by_title={row['title']:row for row in rows}
    textures=Surfaces.texture_set(art,rows)
    for name in ('湖水','草地','小叶榕枝叶'):
        row=by_title[name]
        key=Surfaces.KINDS[name]
        mat=Surfaces.build_master(row,textures,Surfaces.NAMES[key],by_title)
        mat.modify()
        mat.set_editor_property('used_with_nanite',True)
        if name=='小叶榕枝叶':mat.set_editor_property('used_with_instanced_static_meshes',True)
        u.MaterialEditingLibrary.recompile_material(mat)
        if not u.EditorAssetLibrary.save_loaded_asset(mat,False):
            raise RuntimeError('Save failed '+mat.get_name())
        status['updated'].append(mat.get_name())
    status['completed']=True
except Exception:
    status['trace']=traceback.format_exc()
    raise
finally:
    (root/'Saved'/'GDUT-surfaces.json').write_text(json.dumps(status,indent=2,ensure_ascii=False),encoding='utf8')
