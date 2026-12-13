"""Blender 4.5: editable, linked meshes, original layers, HDR environment, useful camera bookmarks."""
from pathlib import Path
from math import sin,cos,pi
import bpy,json,sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name="广东工业大学 · 大学城校区"
scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='METERS'
scene.render.engine='CYCLES';scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.render.resolution_x=2560;scene.render.resolution_y=1440;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
def collection(name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
def load_glb(name):
    was=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(Path("model/"+name+".glb").resolve()),import_pack_images=True,import_shading='FLAT',merge_vertices=False,import_select_created_objects=False,loglevel=30)
    added=set(bpy.data.objects)-was
    groups=[ob for ob in added if ob.type=='EMPTY' and ob.parent is None]
    for parent in sorted(groups,key=lambda o:o.name):
        c=collection(parent.name)
        children=list(parent.children)
        for o in children:
            trans=o.matrix_world.copy()
            o.parent=None;o.matrix_world=trans
            for prev in list(o.users_collection):prev.objects.unlink(o)
            c.objects.link(o)
        if name=='Planning':c.hide_viewport=True;c.hide_render=True
        bpy.data.objects.remove(parent,do_unlink=True)
    print('loaded',name,len(added),'items, layers',len(groups),flush=True)
load_glb("GDUT")
load_glb("Planning")
scene.world=bpy.data.worlds.new("广州 · 晴日")
world=scene.world
world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
env=world.node_tree.nodes.new('ShaderNodeTexEnvironment')
env.image=bpy.data.images.load(str(Path('data/pbr/sky4k.hdr').resolve()))
env.image.pack();env.location=(-600,150)
bg.inputs["Strength"].default_value=.67
world.node_tree.links.new(env.outputs["Color"],bg.inputs["Color"])
cams=collection("80 摄像机")
def camera(name,x,y,h,dist,az,el):
    data=bpy.data.cameras.new(name);cam=bpy.data.objects.new(name,data)
    cams.objects.link(cam)
    target=Vector((x,-y,h))
    cam.location=target+Vector((dist*cos(el)*sin(az),-dist*cos(el)*cos(az),dist*sin(el)))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    data.lens=29;data.clip_start=.15;data.clip_end=7500;data.display_size=4
    return cam
scene.camera=camera("全校",-10,54,0,2250,-.164,.97)
camera("团结湖东岸",220,172,15,186,.735,-.073)
camera("北路过街天桥",133,-155,6.5,65,-1.91,.25)
camera("半岛与步桥",253,240,5,127,.135,.29)
for p in json.loads(Path('data/locations.json').read_text(encoding='utf8')):
    if p['name'] in ['图书馆','南门','教学一号楼','中心田径场','文化活动中心','工学一号馆','东区4栋','西区5栋','团结湖']:
        camera(p['name']+' · 视点',p['x'],p['y'],p['h'],p['r']*1.17,p['az'],p['el'])
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        view=area.spaces.active
        view.clip_start=.1;view.clip_end=10000
        view.region_3d.view_distance=1310;view.region_3d.view_location=Vector((-15,-24,8))
        view.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
        view.shading.light='STUDIO';view.shading.color_type='VERTEX'
        view.overlay.show_floor=False;view.overlay.show_axis_x=False;view.overlay.show_axis_y=False;view.overlay.show_extras=False
        view.overlay.show_relationship_lines=False;view.overlay.show_cursor=False
for mat in bpy.data.materials:
    n=mat.node_tree.nodes.get('Principled BSDF') if mat.node_tree else None
    if mat.name.startswith("湖水") and n:
        n.inputs['Roughness'].default_value=.14
        n.inputs['Metallic'].default_value=.42
for ob in bpy.context.selected_objects:ob.select_set(False)
scene['surroundings']='© OpenStreetMap contributors, Overture Maps, Q. Shi et al. / ODbL. github.com/FoyonaCZY/GDUT-Campus/blob/main/data/NOTICE.md'
scene['coordinates']='metres · +X east · +Y north · +Z up'
scene['source']='Guangzhou planning drawing 9930141, GDUT 2026 campus map. Indicative massing and reconstructed exterior details.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
path=str(Path("model/GDUT.blend").resolve())
bpy.ops.wm.save_as_mainfile(filepath=path,compress=True)
bpy.ops.wm.open_mainfile(filepath=path)
print("REOPEN",len(bpy.data.collections),len(bpy.data.meshes),len(bpy.data.objects),len(bpy.data.cameras),"external",[(i.name,i.filepath)for i in bpy.data.images if i.source=='FILE' and not i.packed_file][:6],flush=True)
assert bpy.data.objects.get('图书馆 · 校史馆')
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
