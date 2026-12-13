extends SceneTree
func _initialize():
    var doc = GLTFDocument.new()
    var state = GLTFState.new()
    var err = doc.append_from_file(ProjectSettings.globalize_path("res://../model/GDUT.glb"),state)
    print("import ",error_string(err))
    if err != OK:
        quit(1)
        return
    var root3 = doc.generate_scene(state)
    print(root3, " ",root3.get_child_count()," objects ",state.nodes.size())
    for child in root3.get_children():
        print(child.name," ",child.get_child_count()," ",child.get_child(0).name)
    for mat in state.materials.slice(0,18):
        print(mat.resource_name," vert=",mat.vertex_color_use_as_albedo," srgb=",mat.vertex_color_is_srgb," alpha=",mat.transparency," shading=",mat.shading_mode," textures=",mat.albedo_texture)
    print("mesh0 ",root3.get_child(0).get_child(0).mesh.get_surface_count())
    for prop in PCKPacker.new().get_method_list():
        if prop.name in ["pck_start","add_file"]:print(prop)
    root3.free()
    quit()
