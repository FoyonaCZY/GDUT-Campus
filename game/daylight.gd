extends WorldEnvironment
var sun:=DirectionalLight3D.new()
var high=true
var evening=false
var night=false
var lamps=PackedVector3Array()
var interior=PackedVector3Array()
var door_lamps={}
var in_hall=false
var lights=[]
var bounce=[]
const TIMES=["晴天","傍晚","夜景"]
const EMISSION={
    "橱窗灯箱":["ffeece",.637,1.28],"展示柜玻璃":["fff5e4",.367,.783],
    "图书馆采光顶":["f0f7ff",1.7,.53],"馆内灯带":["ebf5fb",1.8,2.8],"门厅暖光":["ffdda3",1.97,2.7],
    "图书馆穿孔遮阳屏":["e1f6ff",.102,1.64],"图书馆内窗":["f3faf4",.22,1.89],
    "西区廊灯":["e8f7ff",1.27,2.19],"西区暖光":["ffc974",1.17,2.14],
    "庭院灯罩":["fff1bf",1.93,4.32],
    "西三落地窗":["fff9ed",.417,.716],
    "玻璃幕墙":["fffcf4",.247,.654],"教室窗":["fffbea",.51,1.186],
    "宿舍窗及空调机":["ffefd4",.433,.912]
}
func period():
    return 2 if night else (1 if evening else 0)
func cycle():
    var next=(period()+1)%3
    set_sunset(next!=0,next==2)

var timer=0.0
var shadow_band=-1
var sky_day=preload("res://Skylight.res")
var sky_sunset=preload("res://Evening.res")
var emissive={}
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
    e.ssao_radius=1.033
    e.ssao_intensity=1.48
    e.ssao_power=1.097
    e.ssao_detail=.52
    e.ssao_light_affect=.2
    e.ssil_radius=2.618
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
    e.glow_hdr_threshold=1.63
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
    var lit=campus.get_meta('lit_finishes',{})
    var neutral=campus.get_meta('white_signs',[])
    var red=campus.get_meta('red_signs',[])
    door_lamps=campus.get_meta('door_lamps',{})
    for p in campus.get_meta("campus_lamps",PackedVector3Array()):
        if p.x>199. and p.x<259. and p.z>125. and p.z<160.:
            interior.append(p)
        else:lamps.append(p)
    for layer in campus.get_children():
        for obj in layer.get_children():
            if obj is MeshInstance3D or obj is MultiMeshInstance3D:
                var mesh=obj.mesh if obj is MeshInstance3D else obj.multimesh.mesh
                for idx in mesh.get_surface_count():
                    var mt=mesh.surface_get_material(idx)
                    if not mt:continue
                    var title=mt.resource_name
                    if mt is StandardMaterial3D and mt.emission_on_uv2 and mt.emission_texture:
                        var dark=title in ["草地","草坪与落叶","校园沥青","细粒沥青"]
                        emissive[mt]=["fff7ee",.037 if dark else .063,.098 if dark else .159]
                    elif title in EMISSION:emissive[mt]=EMISSION[title]
                    elif title in lit:emissive[mt]=lit[title]
                    elif title in neutral:emissive[mt]=["fff6e9",1.02,1.823]
                    elif title in red:emissive[mt]=["ff2312",1.08,1.931]
    for j in range(18):
        var o=SpotLight3D.new()
        o.rotation_degrees=Vector3(-90.,0.,0.)
        o.spot_angle=74.
        o.spot_angle_attenuation=.38
        o.visible=false
        o.light_color=Color("ffcf95")
        o.spot_range=14
        o.spot_attenuation=1.29
        o.light_energy=5.8
        o.light_specular=.58
        o.light_size=.35
        add_child(o)
        lights.append(o)
        # Diffuse bounce under unshadowed eaves stays below the slab.
        if j<12:
            var fill=OmniLight3D.new()
            fill.visible=false
            fill.light_specular=.18
            fill.omni_range=6.43
            fill.omni_attenuation=1.19
            add_child(fill)
            bounce.append(fill)
    set_sunset(false)
    print("lamps ",lamps.size()," surfaces ",emissive.size())

func set_sunset(on,at_night=false):
    shadow_band=-1
    evening=on
    night=on and at_night
    var e=environment
    var sunset=on and not night
    var az=deg_to_rad(-119. if sunset else 133.)
    var alt=deg_to_rad(6.1 if sunset else 47.8)
    sun.look_at(-Vector3(sin(az)*cos(alt),sin(alt),-cos(az)*cos(alt)),Vector3.UP)
    sun.light_energy=2.03 if on else 1.64
    sun.light_color=Color("ffb167" if on else "fff0dc")
    sun.shadow_blur=1.27 if on else 1.12
    e.ambient_light_color=Color("aeccdf" if on else "d3e1f2")
    e.ambient_light_energy=.313 if on else .471
    e.fog_density=.00084 if on else .00024
    e.fog_sun_scatter=.19 if on else .046
    e.fog_light_color=Color("dea782" if on else "bbd2eb")
    e.fog_light_energy=.52 if on else .58
    e.ssil_intensity=.551 if on else .349
    e.tonemap_exposure=.997 if on else .852
    e.glow_intensity=.174 if on else .052
    e.glow_bloom=.064 if on else .006
    if night:
        sun.light_color=Color("b8d4ff")
        sun.light_energy=.118
        e.ambient_light_color=Color("a3bbdb")
        e.ambient_light_energy=.139
        e.tonemap_exposure=1.018
        e.ssil_intensity=.673
        e.fog_sun_scatter=.011
        e.fog_light_energy=.185
        e.fog_light_color=Color("6785aa")
        e.fog_density=.00124
        e.glow_intensity=.224
        e.glow_bloom=.019
    shader_sky.set_shader_parameter("skytex",sky_sunset if sunset else sky_day)
    shader_sky.set_shader_parameter("offset_az",(.59961 if sunset else .59473)-az/TAU)
    shader_sky.set_shader_parameter("power",[1.2,.68,.092][period()])
    shader_sky.set_shader_parameter("haze",[Vector3(.69,.79,.93),Vector3(.85,.46,.22),Vector3(.072,.1,.172)][period()])
    shader_sky.set_shader_parameter("tint",[Vector3(1.,1.05,1.09),Vector3(1.1,.8,.67),Vector3(.65,.82,1.1)][period()])
    for mat in emissive:
        var inside=mat.resource_name in ["图书馆采光顶","馆内灯带","门厅暖光"]
        mat.emission_enabled=on or inside
        if on or inside:
            var spec=emissive[mat]
            if not mat.emission_texture:mat.emission_texture=mat.albedo_texture
            mat.emission_operator=BaseMaterial3D.EMISSION_OP_MULTIPLY if mat.emission_texture else BaseMaterial3D.EMISSION_OP_ADD
            mat.emission=Color(spec[0])
            mat.emission_energy_multiplier=spec[period()] if on else (2.51 if mat.resource_name=="图书馆采光顶" else 1.25)
    if not on:
        for light in lights+bounce:light.visible=false
    timer=1.

func _process(dt):
    var cam=get_viewport().get_camera_3d()
    if not cam:return
    # A drone sees the courtyard floors from well beyond walking shadow range.
    # Quantise by height so movement at eye level never reallocates cascades.
    var alt=cam.global_position.y
    var band=0 if alt<28. else (1 if alt<65. else (2 if alt<165. else 3))
    if band!=shadow_band:
        shadow_band=band
        sun.directional_shadow_max_distance=([215.,392.,685.,1375.] if high else [110.,187.,318.,749.])[band]
        sun.directional_shadow_split_1=.075 if band==0 else .183
        sun.directional_shadow_split_2=.201 if band==0 else .361
        sun.directional_shadow_split_3=.463 if band==0 else .632
        environment.fog_density=([.00024,.00084,.00109][period()])*(1. if band==0 else .613)
    var c=cam.global_position
    var visit=abs(c.x-224.)<54. and abs(c.z-142.)<34. and c.y<49.
    if in_hall!=visit:
        in_hall=visit
        timer=1.
        for o in lights+bounce:o.visible=false
    if not evening and not visit and door_lamps.is_empty():return
    timer+=dt
    if timer<.36:return
    timer=0.
    var nearby=[]
    for p in door_lamps:
        if c.distance_squared_to(p)<34.*34.:nearby.append(p)
    if evening:
        for p in lamps:
            if c.distance_squared_to(p)<75*75:nearby.append(p)
    if visit:
        for p in interior:
            if c.distance_squared_to(p)<32*32:nearby.append(p)
    # Prefer lights visible down the gallery when standing in a dense bank
    # of shop lamps. Near lights behind the player still illuminate the floor.
    var look=-cam.global_transform.basis.z
    var ahead=c+Vector3(look.x,0.,look.z)*2.74
    nearby.sort_custom(func(a,b):return a.distance_squared_to(ahead)<b.distance_squared_to(ahead))
    for j in lights.size():
        var light=lights[j]
        light.visible=j<nearby.size()
        if j<bounce.size():bounce[j].visible=false
        if light.visible:
            var p=nearby[j]
            var indoor=p.x>199. and p.x<259. and p.z>125. and p.z<160.
            var spec=light_profile(p.y)
            if indoor:
                spec=["ffdaa8",8.6,8.9] if p.x>237. else ["e8f4ff",12.3,10.4]
            if p in door_lamps:
                # Low retail soffits illuminate the counter behind the glazing too.
                var low=p.y<2.4
                var wide=p.y>4.65
                spec=['ffe2bd' if door_lamps[p]=='warm' else 'f3f6ff',6.8 if wide else 4.1,
                      (2.52 if wide else (1.48 if low else 1.61)) if evening else (.983 if wide else .843)]
            light.global_position=p
            light.rotation_degrees.x=-134. if indoor and abs(p.x-244.8)<.03 else -90.
            light.light_specular=.087 if p in door_lamps else .58
            light.light_color=Color(spec[0])
            light.spot_range=spec[1]
            light.light_energy=spec[2]*(1. if night else .74)*(1.-smoothstep(44.,74.,c.distance_to(p)))

            if j<bounce.size() and (p.y<4.7 or indoor or p in door_lamps):
                var fill=bounce[j]
                fill.visible=true
                fill.global_position=p-Vector3(0,.70,0)
                fill.light_color=light.light_color
                fill.light_specular=.044 if p in door_lamps else .18
                var counter=p in door_lamps and p.y<2.4
                fill.omni_range=(3.274 if counter else 4.116) if p in door_lamps else 6.43
                fill.light_energy=light.light_energy*(.277 if indoor else (.224 if counter else .213))

# Heights are the authored lamp centres. Keep lights short-ranged near walls.
func light_profile(h):
    if h<2.35:return ["ffedba",5.8,1.73]
    if h<2.46:return ["ffdaa3",8.6,3.41]
    if h<3.:return ["eefffc",7.9,5.2]
    if h<3.61:return ["ffe7ca",9.6,7.7]
    if h<4.65:return ["e0f3ff",10.3,7.3]
    return ["ffe6c4",16.,17.6]

func set_quality(index):
    shadow_band=-1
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
