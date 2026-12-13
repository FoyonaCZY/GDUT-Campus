"""Native level elements shared by the day, evening and night maps."""
from pathlib import Path
from math import radians,cos,sin,atan2,degrees
import json
import unreal as u
api=u.get_editor_subsystem(u.EditorActorSubsystem)
ROOT=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
ART=ROOT/'SourceArt'

def prop(obj,key,value):
    try:obj.set_editor_property(key,value);return True
    except Exception:return False

def tag(actor,label,layer):
    actor.set_actor_label(label)
    actor.set_folder_path("GDUT/"+layer)
    return actor

def spawn_points(position):
    data=json.loads((ART/'starts.json').read_text(encoding='utf8'))
    for i,(label,(x,z,h,yaw,pitch)) in enumerate(data.items()):
        p=position([x,h+1.19,z])
        v=position([sin(radians(yaw)),0.,-cos(radians(yaw))])
        rotation=u.Rotator(roll=0.,pitch=0.,yaw=degrees(atan2(v.y,v.x)))
        actor=api.spawn_actor_from_class(u.PlayerStart,p,rotation)
        name='Gate' if i==0 else 'Spot%02d'%(i+1)
        tag(actor,label+' · '+name,'漫游起点')
        actor.set_editor_property('player_start_tag',u.Name(name))

def invisible_limits(position,group_class):
    """Retain free movement over the bridges and the promenade."""
    if not group_class:return 0
    segments=json.loads((ART/'limits.json').read_text(encoding='utf8'))
    cube=u.EditorAssetLibrary.load_asset('/Engine/BasicShapes/Cube.Cube')
    boundary=tag(api.spawn_actor_from_class(group_class,u.Vector(0,0,0)),'湖岸与地图边缘','步行边界')
    part=boundary.get_component_by_class(u.HierarchicalInstancedStaticMeshComponent)
    part.set_static_mesh(cube)
    part.set_collision_profile_name('BlockAll')
    poses=[]
    for x,z,d,a in segments:
        vec=position([cos(a),0,sin(a)])
        rot=u.Rotator(roll=0,pitch=0,yaw=degrees(atan2(vec.y,vec.x)))
        poses.append(u.Transform(location=position([x,1.,z]),rotation=rot,scale=u.Vector(d,.12,4.)))
    # Property edits can rerun a blueprint construction script. Reacquire
    # the live component before placing the non-rendered collision geometry.
    for name in ('cast_shadow','affect_distance_field_lighting'):
        prop(boundary.get_component_by_class(u.HierarchicalInstancedStaticMeshComponent),name,False)
    part=boundary.get_component_by_class(u.HierarchicalInstancedStaticMeshComponent)
    part.set_static_mesh(cube)
    part.set_collision_profile_name('BlockAll')
    part.set_visibility(False,True)
    part.set_hidden_in_game(True)
    part.add_instances(poses,False,True,False)
    return part.get_instance_count()

def lighting(position):
    def add(cls,label,p):
        return tag(api.spawn_actor_from_class(cls,position(p)),label,'光照')
    sun=add(u.DirectionalLight,'岭南日光',[0,160,0])
    c=sun.get_component_by_class(u.DirectionalLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    prop(c,'atmosphere_sun_light',True)
    prop(c,'light_source_angle',.85)
    prop(c,'cast_cloud_shadows',True)
    prop(c,'cloud_shadow_strength',.26)
    sky=add(u.SkyLight,'天光',[0,80,0])
    skylight=sky.get_component_by_class(u.SkyLightComponent)
    skylight.set_mobility(u.ComponentMobility.MOVABLE)
    prop(skylight,'real_time_capture',True)
    atmosphere=add(u.SkyAtmosphere,'大气',[0,0,0])
    fog=add(u.ExponentialHeightFog,'薄雾',[0,0,0])
    fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
    prop(fc,'start_distance',1880.)
    prop(fc,'enable_volumetric_fog',True)
    prop(fc,'volumetric_fog_distance',9800.)
    clouds=add(u.VolumetricCloud,'层云',[0,0,0])
    pv=add(u.PostProcessVolume,'漫游画质',[0,0,0])
    prop(pv,'unbound',True)
    p=pv.get_editor_property('settings')
    for k,v in [('motion_blur_amount',0.),('bloom_intensity',.19),('vignette_intensity',.16),
                ('lumen_scene_detail',1.65),('lumen_scene_lighting_quality',1.8),
                ('lumen_reflection_quality',1.7),('lumen_final_gather_quality',1.8),
                ('auto_exposure_min_brightness',-3.),('auto_exposure_max_brightness',15.)]:
        if prop(p,k,v):prop(p,'override_'+k,True)
    prop(pv,'settings',p)
    cam=position([447,1.86,628])
    direction=u.MathLibrary.find_look_at_rotation(cam,position([406,17,520]))
    subsys=u.get_editor_subsystem(u.UnrealEditorSubsystem)
    subsys.set_level_viewport_camera_info(cam,direction)
    for place,p0,p1 in [('图书馆',[315,1.85,175],[219,16,142]),('全校',[-250,1490,1230],[0,0,0]),
                        ('南门',[447,1.84,628],[400,14,528]),('中心田径场',[-165,1.9,-85],[-267,8,-83]),
                        ('广工通道',[95.8,1.73,-133.],[95.8,7,-313.]),('湖西步桥',[207,1.88,283.2],[235,7,170]),('团结湖东岸',[343.4,1.85,310.],[232.,16.,212.])]:
        tag(api.spawn_actor_from_class(u.CameraActor,position(p0),u.MathLibrary.find_look_at_rotation(position(p0),position(p1))),place,'视点')
    def set_mode(evening):
        az,alt=((-119.,9.) if evening else (133.,47.8))
        a=radians(az)
        v=position([sin(a),0,-cos(a)])
        sun.set_actor_rotation(u.Rotator(roll=0,pitch=-alt,yaw=degrees(atan2(-v.y,-v.x))),False)
        c.set_intensity(5.8 if evening else 9.5)
        c.set_light_color(u.LinearColor(1.,.72 if evening else .94,.47 if evening else .84,1.))
        prop(c,'light_source_angle',1.05 if evening else .72)
        skylight.set_intensity(.92 if evening else 1.)
        prop(fc,'fog_density',.012 if evening else .006)
        prop(fc,'fog_height_falloff',.24)
        prop(fc,'volumetric_fog_scattering_distribution',.37 if evening else .1)
        if hasattr(skylight,'recapture_sky'):skylight.recapture_sky()
    return set_mode

def is_reading(x,y,z):
    return 199.<x<259. and 125.<z<160.

def fixture(position,p,label,layer,radius,tint,reach,source):
    actor=tag(api.spawn_actor_from_class(u.PointLight,position(p)),label,layer)
    light=actor.get_component_by_class(u.PointLightComponent)
    light.set_mobility(u.ComponentMobility.MOVABLE)
    light.set_light_color(u.LinearColor(*tint,1.))
    light.set_intensity(8.)
    prop(light,'cast_shadows',False)
    prop(light,'attenuation_radius',radius*100.)
    prop(light,'source_radius',source)
    # These are fill sources below the actual strip lights. Keep point
    # highlights off the shopfront glass, especially the sliding doors.
    if label.startswith('檐下灯'):prop(light,'specular_scale',.10)
    prop(light,'max_draw_distance',reach*100.)
    prop(light,'max_distance_fade_range',reach*24.)
    return actor

def reading_lights(position):
    data=json.loads((ART/'lamps.json').read_text(encoding='utf8'))
    lamps=[p for p in data if len(p)==3 and is_reading(*p)]
    for i,(x,h,z) in enumerate(lamps):
        near=x>237.
        tint=(1.,.74,.49) if near else (.79,.91,1.)
        fixture(position,[x,h,z],'中庭灯 %03d'%i,'光照/馆内',7.4 if near else 9.,tint,72.,32.)
    doors=[p for p in data if len(p)==4]
    for i,(x,h,z,kind) in enumerate(doors):
        tint=(1.,.71,.4) if kind=='warm' else (.82,.93,1.)
        fixture(position,[x,h,z],'檐下灯 %03d'%i,'光照/门廊',5.64,tint,54.,22.)
    return len(lamps)+len(doors)

def evening_lights(position):
    # The room, street and garden lamps never create additional shadow maps.
    data=json.loads((ART/'lamps.json').read_text(encoding='utf8'))
    focus=[(96,-146),(96,67),(359,67),(359,145),(359,525),(-581,-407),
           (96,-337),(609,309),(-500,-85),(-79,315),(-378,121),(788,67),
           (96,0),(95,-245),(320,67),(456,554),(365,329),(-710,-407),
           (222,46),(199,-502),(234,266),(411,395)]
    general=[];marked=[];special=0
    for x,h,z,*traits in data:
        if traits or is_reading(x,h,z):continue
        if h>7.:
            general.append((x,h,z));continue
        if h<2.35:tone=(1.,.88,.62);radius=5.3
        elif h<2.46:tone=(1.,.72,.47);radius=7.1
        elif h<3.:tone=(.84,.94,1.);radius=7.6
        elif h<3.61:tone=(1.,.79,.56);radius=8.6
        elif h<4.65:tone=(.73,.91,1.);radius=8.8
        else:tone=(1.,.78,.56);radius=15.
        fixture(position,[x,h-.17,z],'庭院灯 %03d'%special,'晚照/门廊',radius,tone,85.,19.)
        special+=1
    distance=lambda p:min((p[0]-a)**2+(p[2]-b)**2 for a,b in focus)
    for x,h,z in sorted(general,key=distance):
        if distance((x,h,z))>85**2:break
        if any((x-a)**2+(z-b)**2<17**2 for a,b in marked):continue
        marked.append((x,z))
        fixture(position,[x,h-.12,z],'校道路灯 %03d'%len(marked),'晚照/路灯',15.9,(1.,.73,.43),124.,19.)
        if len(marked)>=151:break
    return len(marked)+special

def balance(evening,night=False):
    """Exposure and penumbra calibration for the shaded arcade and promenade."""
    import Surfaces
    stats={'evening':evening,'night':night,'unsupported':[],'lamps':0,'baseline':{}}
    stats['overrides']=Surfaces.apply_period(api.get_all_level_actors(),2 if night else int(evening))
    def setprop(obj,key,val):
        if not prop(obj,key,val):stats['unsupported'].append(key)
    for actor in api.get_all_level_actors():
        if isinstance(actor,u.DirectionalLight):
            light=actor.get_component_by_class(u.DirectionalLightComponent)
            light.set_intensity(5.1 if evening else 7.75)
            light.set_light_color(u.LinearColor(1.,.82 if evening else .965,.63 if evening else .89,1.))
            setprop(light,'light_source_angle',1.52 if evening else 1.15)
            if night:
                actor.set_actor_rotation(u.Rotator(roll=0.,pitch=-21.,yaw=118.),False)
                light.set_intensity(.386)
                light.set_light_color(u.LinearColor(.451,.641,1.,1.))
                setprop(light,'light_source_angle',1.72)
            setprop(light,'cloud_shadow_strength',.19)
            setprop(light,'indirect_lighting_intensity',1.18)
        elif isinstance(actor,u.SkyLight):
            sky=actor.get_component_by_class(u.SkyLightComponent)
            sky.set_intensity(1.361 if night else (2.336 if evening else 2.584))
            setprop(sky,'real_time_capture',True)
            setprop(sky,'lower_hemisphere_color',u.LinearColor(.036,.040,.045,1.) if evening else u.LinearColor(.055,.061,.059,1.))
            if night:setprop(sky,'lower_hemisphere_color',u.LinearColor(.026,.041,.075,1.))
            if hasattr(sky,'recapture_sky'):sky.recapture_sky()
        elif isinstance(actor,u.PointLight):
            lamp=actor.get_component_by_class(u.PointLightComponent)
            if not stats['lamps']:stats['units']=str(lamp.get_editor_property('intensity_units'))
            label=actor.get_actor_label()
            power=24.
            if label.startswith('中庭灯'):
                power=5.32 if night else 7.1
            elif label.startswith('庭院灯'):
                height=actor.get_actor_location().z/100.+.17
                power=2.27 if height<2.35 else (3.15 if height<3. else (7.5 if height<4.71 else 22.))
                if not night:power*=.82
            if label.startswith('檐下灯'):
                h=actor.get_actor_location().z/100.
                power=(2.067 if h<2.5 else 2.76 if h<4.21 else 4.614) if night else (2.035 if evening else 1.549)
                setprop(lamp,'specular_scale',.083)
            elif night and (label.startswith('校道路灯') or (label.startswith('庭院灯') and actor.get_actor_location().z>520.)):power=24.
            lamp.set_intensity(power)
            stats['lamps']+=1
        elif isinstance(actor,u.PostProcessVolume):
            p=actor.get_editor_property('settings')
            options={'auto_exposure_min_brightness':-1.45 if evening else .35,
                     'auto_exposure_max_brightness':3.55 if evening else 5.,
                     'auto_exposure_bias':.55 if evening else .49,
                     'auto_exposure_speed_up':2.87,'auto_exposure_speed_down':1.486,
                     'bloom_intensity':.076,'vignette_intensity':.15,
                     'local_exposure_highlight_contrast_scale':.76,
                     'local_exposure_shadow_contrast_scale':.67,
                     'local_exposure_detail_strength':1.02,
                     'motion_blur_amount':0.,
                     'color_saturation':u.Vector4(1.,1.,1.,.967)}
            if night:
                options.update(auto_exposure_min_brightness=-1.82,auto_exposure_max_brightness=2.49,
                               auto_exposure_bias=.157,bloom_intensity=.159,vignette_intensity=.124,
                               local_exposure_highlight_contrast_scale=.81,
                               local_exposure_shadow_contrast_scale=.648)
            for key,value in options.items():
                try:stats['baseline'][key]=str(p.get_editor_property(key))
                except Exception:pass
                setprop(p,key,value)
                setprop(p,'override_'+key,True)
            setprop(actor,'settings',p)
        elif isinstance(actor,u.CameraActor):
            cam=actor.get_component_by_class(u.CameraComponent)
            label=actor.get_actor_label()
            if label=='全校':
                cam.set_field_of_view(71.)
            elif label=='南门':
                cam.set_field_of_view(94.)
    return stats
