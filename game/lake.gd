extends Node
# One reflected camera serves every coplanar patch. Update only while a
# near-water view changes. Reproject the last pass into the moving camera.
const LEVEL=-.74
const PROBES=[
    Vector2(287,327),Vector2(301,277),Vector2(217,269),Vector2(155,245),
    Vector2(247,440),Vector2(270,492),Vector2(305,551),Vector2(303,599),
    Vector2(95,182),Vector2(-25,542),Vector2(48,587),Vector2(142,576),
    Vector2(-306,-393),Vector2(-277,-542),Vector2(-891,-210)]
var game
var pond:MeshInstance3D
var mat:ShaderMaterial
var pool:SubViewport
var lens:Camera3D
var previous=Transform3D.IDENTITY
var last_fov=0.
var since=1.
var active=false
var previous_dusk=-1
var previous_level=-1

func install(main,mesh):
    game=main
    pond=mesh
    if not pond or DisplayServer.get_name()=="headless":return
    pond.layers=2
    # The underground mirrored camera must not see the back of the terrain
    # or render its own water. The main camera still sees both normally.
    for layer in game.map_model.get_children():
        for item in layer.get_children():
            if not (item is GeometryInstance3D):continue
            if layer.name.begins_with("00") or layer.name.begins_with("12") or layer.name.begins_with("11") or layer.name.begins_with("10"):
                item.layers=2
            elif item.name.contains("人行道") or item.name.contains("楼前铺装"):
                item.layers=2
    mat=ShaderMaterial.new()
    mat.shader=load("res://lake.gdshader")
    pond.material_override=mat
    pool=SubViewport.new()
    pool.render_target_update_mode=SubViewport.UPDATE_DISABLED
    pool.size=Vector2i(768,432)
    pool.own_world_3d=false
    pool.world_3d=get_viewport().world_3d
    pool.positional_shadow_atlas_size=0
    pool.msaa_3d=Viewport.MSAA_DISABLED
    pool.use_taa=false
    pool.audio_listener_enable_3d=false
    add_child(pool)
    lens=Camera3D.new()
    lens.cull_mask=1
    lens.far=490.
    lens.near=.12
    pool.add_child(lens)
    lens.current=true
    mat.set_shader_parameter("mirror_map",pool.get_texture())
    process_priority=5

func configure(dusk,level):
    previous_dusk=dusk
    previous_level=level
    var e=game.daylight.environment.duplicate()
    e.ssr_enabled=false
    e.ssao_enabled=false
    e.ssil_enabled=false
    e.glow_enabled=false
    lens.environment=e
    mat.set_shader_parameter("dusk",1. if dusk==1 else 0.)
    mat.set_shader_parameter("moonlight",1. if dusk==2 else 0.)
    mat.set_shader_parameter("sun_dir",game.daylight.sun.global_basis.z.normalized())
    since=1.

func near_surface(cam,p):
    if p.y>150.:return false
    # From the forecourt the sight line runs into the library before the lake.
    if p.y<16. and p.x>220. and p.x<413. and p.z>92. and p.z<183. and abs(cam.global_basis.z.z)<.36:return false
    for pt in PROBES:
        var q=Vector3(pt.x,LEVEL,pt.y)
        var d=p.distance_squared_to(q)
        if d<63.*63. or (d<219.*219. and cam.is_position_in_frustum(q)):return true
    return false

func _process(delta):
    if not pool:return
    var cam=get_viewport().get_camera_3d()
    if not cam:return
    var level=game.daylight.preset
    var dusk=game.daylight.period()
    if previous_dusk!=dusk or previous_level!=level:configure(dusk,level)
    since+=delta
    var p=cam.global_position
    var use_reflection=level>0 and near_surface(cam,p)
    if use_reflection!=active:
        active=use_reflection
        since=1.
        mat.set_shader_parameter("projection_active",active)
    if not active:return
    var moving=p.distance_squared_to(previous.origin)>.035*.035 or previous.basis.z.dot(cam.global_basis.z)<.99992 or abs(cam.fov-last_fov)>.03
    if not moving and since<.8:return
    if since<(.039 if level==2 else .059) and p.distance_squared_to(previous.origin)<.28 and previous.basis.z.dot(cam.global_basis.z)>.994:return
    previous=cam.global_transform
    last_fov=cam.fov
    var screen=get_viewport().get_visible_rect().size
    var width=1088 if level==2 else 784
    var target=Vector2i(width,maxi(256,roundi(width*screen.y/screen.x)))
    if pool.size!=target:pool.size=target
    lens.fov=cam.fov
    var here=Vector3(p.x,2.*LEVEL-p.y,p.z)
    var dir=-cam.global_basis.z
    dir.y=-dir.y
    lens.look_at_from_position(here,here+dir,Vector3.UP)
    mat.set_shader_parameter("mirror_vp",lens.get_camera_projection()*Projection(lens.global_transform.affine_inverse()))
    pool.render_target_update_mode=SubViewport.UPDATE_ONCE
    since=0.
