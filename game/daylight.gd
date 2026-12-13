extends WorldEnvironment
var sun:=DirectionalLight3D.new()
var high=true
var evening=false
var lamps=[]
var lights=[]
var timer=0.0
var sky_day=preload("res://Skylight.res")
var sky_sunset=preload("res://Evening.res")
var glass_mats=[]
var lamp_mat
var shader_sky:ShaderMaterial
var preset=1
const MODES=["流畅","高清","极致"]
func _ready():
    var e=Environment.new()
    e.background_mode=Environment.BG_SKY
    var sh=Shader.new()
    sh.code="""shader_type sky;
uniform sampler2D skytex : filter_linear_mipmap,repeat_enable;
uniform float offset_az;
uniform float power;
uniform vec3 tint;
uniform vec3 haze;
void sky(){
    vec3 d=normalize(EYEDIR);
    float angle=atan(d.x,-d.z);
    vec2 uv=vec2(fract(angle/TAU+offset_az),acos(clamp(d.y,-1.,1.))/PI);
    vec3 sky=textureLod(skytex,uv,0.).rgb*power*tint;
    sky=mix(haze,sky,smoothstep(-.045,.064,d.y));
    if(AT_CUBEMAP_PASS){
        sky=min(vec3(2.5),sky)*.73;
    }
    COLOR=sky;
}"""
    shader_sky=ShaderMaterial.new()
    shader_sky.shader=sh
    e.sky=Sky.new()
    e.sky.sky_material=shader_sky
    e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    e.ambient_light_sky_contribution=.0
    e.ambient_light_energy=.42
    e.ambient_light_color=Color(.7,.8,.96)
    e.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
    e.tonemap_mode=Environment.TONE_MAPPER_ACES
    e.tonemap_exposure=.98
    e.tonemap_white=5.5
    e.ssao_enabled=true
    e.ssao_radius=1.9
    e.ssao_intensity=2.3
    e.ssao_power=1.28
    e.ssao_detail=.86
    e.ssao_light_affect=.2
    e.ssil_radius=4.2
    e.ssil_intensity=.7
    e.ssr_max_steps=96
    e.ssr_depth_tolerance=.32
    e.fog_enabled=true
    e.fog_light_color=Color(.72,.81,.88)
    e.fog_density=.00048
    e.fog_sky_affect=.11
    e.fog_sun_scatter=.05
    e.fog_aerial_perspective=.28
    e.glow_enabled=true
    e.glow_intensity=.085
    e.glow_bloom=.025
    e.glow_hdr_threshold=1.42
    e.adjustment_enabled=true
    e.adjustment_contrast=1.032
    e.adjustment_saturation=1.03
    environment=e
    sun.name="冬日暖阳"
    sun.rotation_degrees=Vector3(-47,-41,0)
    sun.light_energy=1.84
    sun.light_color=Color("fff0d8")
    sun.shadow_enabled=true
    sun.shadow_bias=.038
    sun.shadow_normal_bias=1.1
    sun.shadow_blur=1.13
    sun.directional_shadow_blend_splits=true
    sun.directional_shadow_split_1=.075
    sun.directional_shadow_split_2=.201
    sun.directional_shadow_split_3=.463
    add_child(sun)
    set_quality(1)
    set_sunset(false)

func collect_lighting(campus):
    var mats={}
    for layer in campus.get_children():
        for obj in layer.get_children():
            if obj is MultiMeshInstance3D and obj.has_meta("pole"):
                for j in obj.multimesh.instance_count:
                    var pose=obj.multimesh.get_instance_transform(j)
                    lamps.append(pose*Vector3(1.52,7.22,0))
            if obj is MeshInstance3D:
                for idx in obj.mesh.get_surface_count():
                    var mt=obj.mesh.surface_get_material(idx)
                    if mt and mt.resource_name in ["玻璃幕墙","教室窗","宿舍窗及空调机"]:
                        mats[mt]=true
    glass_mats=mats.keys()
    for j in range(12):
        var o=OmniLight3D.new()
        o.visible=false
        o.light_color=Color("ffcf95")
        o.omni_range=14
        o.omni_attenuation=1.57
        o.light_energy=5.8
        o.light_specular=.58
        o.light_size=.35
        add_child(o)
        lights.append(o)
    print("lamps ",lamps.size())

func set_sunset(on):
    evening=on
    var e=environment
    var az=deg_to_rad(-119. if on else 133.)
    var alt=deg_to_rad(6.1 if on else 47.8)
    sun.look_at(-Vector3(sin(az)*cos(alt),sin(alt),-cos(az)*cos(alt)),Vector3.UP)
    sun.light_energy=2.03 if on else 1.64
    sun.light_color=Color("ffb167" if on else "fff0dc")
    sun.shadow_blur=1.27 if on else 1.12
    e.ambient_light_color=Color("a6bbdc" if on else "c5d9f4")
    e.ambient_light_energy=.32 if on else .455
    e.fog_density=.00084 if on else .00024
    e.fog_sun_scatter=.19 if on else .046
    e.fog_light_color=Color("dea782" if on else "bbd2eb")
    e.fog_light_energy=.52 if on else .58
    e.ssil_intensity=1.0 if on else .78
    e.tonemap_exposure=1.04 if on else .887
    e.glow_intensity=.28 if on else .047
    e.glow_bloom=.064 if on else .006
    shader_sky.set_shader_parameter("skytex",sky_sunset if on else sky_day)
    shader_sky.set_shader_parameter("offset_az",(.59961 if on else .59473)-az/TAU)
    shader_sky.set_shader_parameter("power",.68 if on else 1.2)
    shader_sky.set_shader_parameter("haze",Vector3(.85,.46,.22) if on else Vector3(.69,.79,.93))
    shader_sky.set_shader_parameter("tint",Vector3(1.1,.8,.67) if on else Vector3(1.,1.05,1.09))
    for mat in glass_mats:
        mat.emission_enabled=on
        if on:
            mat.emission_texture=mat.albedo_texture
            mat.emission_operator=BaseMaterial3D.EMISSION_OP_MULTIPLY
            mat.emission=Color("f2b572")
            mat.emission_energy_multiplier=.145 if mat.resource_name=="玻璃幕墙" else .063
    if not on:
        for light in lights:light.visible=false
    timer=1.

func _process(dt):
    if not evening:return
    timer+=dt
    if timer<.36:return
    timer=0.
    var cam=get_viewport().get_camera_3d()
    if not cam:return
    var c=cam.global_position
    var nearby=[]
    for p in lamps:
        if c.distance_squared_to(p)<75*75:nearby.append(p)
    nearby.sort_custom(func(a,b):return a.distance_squared_to(c)<b.distance_squared_to(c))
    for j in lights.size():
        var light=lights[j]
        light.visible=j<nearby.size()
        if light.visible:
            light.global_position=nearby[j]
            light.light_energy=57.0*(1.-smoothstep(47.,74.,c.distance_to(nearby[j])))

func set_quality(index):
    preset=index
    var on=index>0
    high=on
    environment.ssr_enabled=on
    environment.ssil_enabled=on
    sun.directional_shadow_max_distance=215 if on else 110
    sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if on else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
    var vp=get_viewport()
    vp.scaling_3d_mode=Viewport.SCALING_3D_MODE_BILINEAR
    vp.scaling_3d_scale=[1.,1.,1.5][index]
    vp.msaa_3d=[Viewport.MSAA_DISABLED,Viewport.MSAA_4X,Viewport.MSAA_4X][index]
    vp.use_taa=true
    vp.texture_mipmap_bias=-.22 if on else .0
    print("Render: ",vp.size," × ",vp.scaling_3d_scale," TAA=",vp.use_taa," MSAA=",1<<vp.msaa_3d)

func lake_material():
    var mat=ShaderMaterial.new()
    var sh=Shader.new()
    sh.code="""shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
varying vec3 pos;
void vertex(){pos = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;}
void fragment(){
    vec2 q=pos.xz;
    float t=TIME*.61;
    float a=sin(dot(q,vec2(1.9,3.8))+t);
    float b=sin(dot(q,vec2(3.7,8.1))+t*1.57+a*.86);
    float c=sin(dot(q,vec2(-8.1,4.2))+t*.88+b*.6);
    float d=sin(dot(q,vec2(5.0,22.6))+t*1.8+1.7*c);
    vec2 u=vec2(a*.009+b*.014+c*.009,b*.011+d*.009+a*.012);
    NORMAL=normalize((VIEW_MATRIX * vec4(normalize(vec3(u.x,1.,u.y)),0.)).xyz);
    ALBEDO=vec3(.047,.109,.089)*(.92+.07*b+.035*c);
    ROUGHNESS=.155+.028*b;
    METALLIC=.21;
    SPECULAR=.77;
}"""
    mat.shader=sh
    return mat
