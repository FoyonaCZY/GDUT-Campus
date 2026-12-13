extends SceneTree
# Compile the public GLB into a native, instanced campus. All geometry remains in metres.
var generated := 0
var total_bodies := 0
var tree_lod=preload('res://tools/tree_lod.gd').new()
var covered=0
var doc := GLTFDocument.new()
var state := GLTFState.new()

func _initialize() -> void:
    var err = doc.append_from_file(ProjectSettings.globalize_path("res://../model/GDUT.glb"),state)
    if err != OK:
        push_error(error_string(err))
        quit(1)
        return
    var world = doc.generate_scene(state)
    var coords=JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../data/lamps.json")))
    if not coords or coords.size()<1:
        push_error("Missing lamp centres")
        quit(1)
        return
    var lamps=PackedVector3Array()
    var doors={}
    for q in coords:
        var p0=Vector3(q[0],q[1],q[2])
        if q.size()==4:doors[p0]=q[3]
        else:lamps.append(p0)
    var grade=JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../source/west_street.json")))
    var bounds=grade.cut
    world.set_meta("arcade_floor",grade.lower)
    world.set_meta("arcade_bounds",Rect2(bounds[0],bounds[1],bounds[2]-bounds[0],bounds[3]-bounds[1]))
    world.set_meta("white_signs",grade.whiteSigns)
    world.set_meta("red_signs",grade.redSigns)
    world.set_meta("lit_finishes",grade.shades)
    world.set_meta("door_lamps",doors)
    world.set_meta("campus_lamps",lamps)
    var render_coat
    var render_frame
    for mat in state.materials:
        if mat is StandardMaterial3D:
            if mat.resource_name=="柱廊饰面":render_coat=mat
            if mat.resource_name=="立面与构件":render_frame=mat
            if mat.ao_enabled:
                mat.ao_light_affect=.72
                if mat.ao_on_uv2 and mat.emission_texture:
                    mat.emission_on_uv2=true
            mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
            if mat.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
                mat.alpha_scissor_threshold=.32
                mat.alpha_antialiasing_mode=BaseMaterial3D.ALPHA_ANTIALIASING_ALPHA_TO_COVERAGE
                mat.alpha_antialiasing_edge=.26
            if mat.resource_name=="小叶榕枝叶":
                mat.alpha_scissor_threshold=.49
            if mat.resource_name in ["小叶榕枝叶","紫风铃花序","树冠","灌木"]:
                mat.cull_mode=BaseMaterial3D.CULL_DISABLED
                mat.backlight_enabled=true
                mat.backlight=Color(.45,.48,.26)
            if mat.resource_name in ["幕墙玻璃","图书馆穿孔遮阳屏"]:
                mat.metallic=1. if mat.resource_name=="图书馆穿孔遮阳屏" else .28
                mat.roughness=.23 if mat.resource_name!="图书馆穿孔遮阳屏" else .978
            if mat.resource_name in ["柱廊饰面","花岗岩铺地","混凝土人行砖"]:
                mat.albedo_color=Color(1.21,1.31,1.43)
            if mat.resource_name=="天然花岗石":
                mat.albedo_color=Color(1.15,1.11,1.06)
                mat.normal_scale=1.12
            if mat.resource_name=="草坪与落叶":
                mat.albedo_color=Color(1.07,1.13,.92)
            if mat.resource_name in ["教室窗","宿舍窗及空调机","玻璃幕墙"]:
                mat.roughness=.974
                mat.metallic=1.
                mat.ao_light_affect=.31
            if mat.resource_name=="沿街清玻璃":
                mat.metallic_specular=.743
                mat.cull_mode=BaseMaterial3D.CULL_DISABLED
            if mat.resource_name=="湖水":
                mat.roughness=.11
                mat.metallic=.46
    # Use the shared plaster's high-frequency detail for the plain-colour
    # structures. Triplanar mapping follows a metre grid across separate meshes.
    if render_frame and render_coat:
        render_frame.uv1_triplanar=true
        render_frame.uv1_world_triplanar=true
        render_frame.uv1_scale=Vector3(.317,.317,.317)
        render_frame.normal_enabled=true
        render_frame.normal_texture=render_coat.normal_texture
        render_frame.normal_scale=.287
        render_frame.roughness_texture=render_coat.roughness_texture
        render_frame.roughness_texture_channel=render_coat.roughness_texture_channel
        render_frame.roughness=.944
    # Mesh transforms for repeated props go into spatially bounded MultiMeshes.
    for layer in world.get_children():
        if layer.name.begins_with("12 校外远景"):
            for obj in layer.get_children():
                if obj is MeshInstance3D:obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
            continue
        if layer.name.begins_with("12 街区乔木") or layer.name.begins_with("09") or layer.name.begins_with("10") or layer.name.begins_with("11") or layer.name.begins_with("15 "):
            combine(layer,world)
        else:
            for obj in layer.get_children():
                if obj is MeshInstance3D:
                    if layer.name.begins_with("14 "):
                        obj.visibility_range_end=208.+obj.get_aabb().size.length()*.53
                        obj.visibility_range_end_margin=38.
                        continue
                    if obj.name.contains("涌水面"):
                        obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
                        continue
                    if obj.name.contains("停车区") or obj.name.contains("楼前铺装"):
                        obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
                    var shape=obj.mesh.create_trimesh_shape()
                    if shape:
                        shape.backface_collision=true
                        attach(obj,shape,Vector3.ZERO,world)
    print('LOD covered ',covered,' native trees')
    own(world,world)
    var scene=PackedScene.new()
    err=scene.pack(world)
    if err==OK:err=ResourceSaver.save(scene,"res://CampusData.scn",ResourceSaver.FLAG_COMPRESS)
    print("Baked scene ",error_string(err)," batches ",generated," colliders ",total_bodies)
    var hdr=Image.new()
    err=hdr.load(ProjectSettings.globalize_path("res://../data/pbr/sky4k.hdr"))
    if err==OK:
        hdr.generate_mipmaps()
        err=ResourceSaver.save(ImageTexture.create_from_image(hdr),"res://Skylight.res",ResourceSaver.FLAG_COMPRESS)
    print("Skylight ",error_string(err))
    world.free()
    quit(0 if err==OK else 1)

func own(parent,world):
    for obj in parent.get_children():
        obj.owner=world
        own(obj,world)

func attach(parent,shape,offset,world):
    var solid=StaticBody3D.new()
    parent.add_child(solid)
    solid.position=offset
    var collider=CollisionShape3D.new()
    collider.shape=shape
    solid.add_child(collider)
    total_bodies+=1
    solid.owner=world
    collider.owner=world
    return solid

func combine(layer,world):
    var clusters={}
    var proxies={}
    for obj in layer.get_children():
        if not (obj is MeshInstance3D):continue
        var p=obj.position
        var key=str(floor(p.x/112),",",floor(p.z/112),"_",obj.mesh.get_instance_id())
        if not clusters.has(key):
            clusters[key]=[obj.mesh,[],str(obj.name)]
        clusters[key][1].append(obj.transform)
        if layer.name.begins_with("15 "):
            obj.free()
            continue
        var name0=str(obj.name)
        var trunk=layer.name.begins_with("09") and not name0.begins_with("灌木")
        var bench=name0.contains("长椅")
        var lamp=name0.contains("灯")
        var bike=name0.begins_with("单车") and not name0.contains("泊位")
        var car=name0.begins_with("停车") and not name0.contains("停车区")
        var bin_prop=name0.contains("垃圾箱")
        if trunk or bench or lamp or car or bike or bin_prop or name0.contains("指示牌"):
            var shape
            var tag="trunk" if trunk else ("bench" if bench else ("lamp" if lamp else ("bike" if bike else ("car" if car else ("bin" if bin_prop else name0)))))
            if proxies.has(tag):
                shape=proxies[tag]
            elif trunk or lamp:
                shape=CylinderShape3D.new()
                shape.radius=.27 if trunk else .115
                shape.height=3.3
            else:
                shape=BoxShape3D.new()
                if bench:shape.size=Vector3(1.82,.86,.61)
                elif car:shape.size=Vector3(4.47,1.48,1.82)
                elif bike:shape.size=Vector3(1.71,1,.4)
                elif bin_prop:shape.size=Vector3(1.02,1.06,.49)
                else:shape.size=obj.get_aabb().size
            proxies[tag]=shape
            var center=Vector3(0,1.65 if trunk or lamp else shape.size.y/2,0)
            if tag==name0:center=Vector3.ZERO
            var body=attach(layer,shape,p+center,world)
            body.rotation.y=obj.rotation.y
        obj.free()
    for key in clusters:
        var v=clusters[key]
        var mm=MultiMesh.new()
        mm.transform_format=MultiMesh.TRANSFORM_3D
        mm.mesh=v[0]
        mm.instance_count=v[1].size()
        for i in range(v[1].size()):mm.set_instance_transform(i,v[1][i])
        var obj=MultiMeshInstance3D.new()
        obj.multimesh=mm
        obj.name="区域"+str(generated)
        if layer.name.begins_with("12"):
            obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
            obj.visibility_range_end=720
            obj.visibility_range_end_margin=57
        elif layer.name.begins_with("15 "):
            obj.visibility_range_end=86.
            obj.visibility_range_end_margin=13.
        elif v[2].contains("灌木") or v[2].contains("单车") or v[2].contains("垃圾箱"):
            obj.visibility_range_end=230
            obj.visibility_range_end_margin=30
        elif layer.name.begins_with("09"):
            obj.visibility_range_end=695
            obj.visibility_range_end_margin=30
        layer.add_child(obj)
        if layer.name.begins_with('09 乔木'):
            covered+=tree_lod.install(layer,obj,mm)
        generated+=1
