extends CharacterBody3D
# A ground-following capsule. Ground queries also run when tests or map jumps reposition it.
const HEIGHT=1.66
const STEP=.32
const DROP=.49
const RADIUS=.285
var arcade_floor:float=-.1
var arcade_bounds:=Rect2()
var view:Camera3D
var active=false
var pitch=0.0
var heading=0.0
var pace=Vector2.ZERO
var foot_phase=0.0
var bob=0.0
var eye_y=0.0
var total_distance=0.0
var motion_info=KinematicCollision3D.new()
var sound=true
var footsteps:AudioStreamPlayer
var steps=[]
var since=0.0
var floor_query=PhysicsRayQueryParameters3D.new()

func _ready():
    name="漫游视点"
    var hull=CollisionShape3D.new()
    var shape=CapsuleShape3D.new()
    shape.radius=RADIUS
    shape.height=1.81-STEP
    hull.shape=shape
    hull.position.y=(STEP+1.81)*.5
    add_child(hull)
    floor_query.exclude=[get_rid()]
    floor_query.hit_back_faces=true
    view=Camera3D.new()
    view.current=true
    view.near=.046
    view.far=4200
    view.fov=67.0
    add_child(view)
    footsteps=AudioStreamPlayer.new()
    footsteps.volume_db=-21.0
    add_child(footsteps)
    for i in 4:steps.append(foot_sample(311+i))

func foot_sample(seed0:int):
    var a=AudioStreamWAV.new()
    var rng=RandomNumberGenerator.new()
    rng.seed=seed0
    var rate=22050
    var size0=int(.23*rate)
    var frames=PackedByteArray()
    frames.resize(size0*2)
    var filtered=0.
    var f0=rng.randf_range(67,87)
    for i in size0:
        var t=float(i)/rate
        var env=min(t/.012,1.)*exp(-t*18.)
        var n=rng.randf_range(-1,1)
        filtered=lerp(filtered,n,.23)
        var sample=env*(.62*sin(TAU*(f0*t-37*t*t))+.65*filtered)+n*.12*exp(-abs(t-.061)*54.)
        frames.encode_s16(i*2,clampi(int(sample*27000),-32767,32767))
    a.data=frames
    a.mix_rate=rate
    a.format=AudioStreamWAV.FORMAT_16_BITS
    return a

func surface(x:float,z:float,top:float,low:float) -> float:
    floor_query.from=Vector3(x,top,z)
    floor_query.to=Vector3(x,low,z)
    var hit=get_world_3d().direct_space_state.intersect_ray(floor_query)
    var lowest=arcade_floor-.055 if arcade_bounds.has_point(Vector2(x,z)) else -.16
    if hit.is_empty() or hit.normal.y < .60 or hit.position.y<lowest:
        return -1000.
    return hit.position.y

func set_point(dest:Array):
    var y=surface(dest[0],dest[1],dest[2]+.47,minf(-.28,dest[2]-.52))
    if y<=-999.: y=dest[2]
    global_position=Vector3(dest[0],y,dest[1])
    pitch=deg_to_rad(dest[4])
    heading=deg_to_rad(dest[3])
    eye_y=y+HEIGHT
    pace=Vector2.ZERO
    bob=0.
    since=0.
    sync_camera(.001)

func look(relative:Vector2):
    heading+=relative.x*.0021
    pitch=clamp(pitch-relative.y*.0021,-1.5,1.5)

func step_toward(delta:Vector3) -> float:
    var p=global_position
    var d=delta
    if test_move(global_transform,d,motion_info,.0015):
        var n=motion_info.get_normal()
        n.y=0.
        if n.length_squared()>.00001:
            d=d.slide(n.normalized())
        if d.length_squared()<.00000001 or test_move(global_transform,d,null,.001):
            return 0.
    var to=p+d
    var floor_y=surface(to.x,to.z,p.y+STEP+.01,p.y-DROP)
    if floor_y<p.y-DROP or floor_y>p.y+STEP+.011:return 0.
    # Refuse unsupported edges and the banks of the lake.
    var dir=d.normalized()
    var ahead=to+dir*.18
    if surface(ahead.x,ahead.z,floor_y+STEP+.02,floor_y-DROP)<floor_y-DROP:return 0.
    if floor_y>p.y+.02:
        var lift=Vector3.UP*(floor_y-p.y)
        if test_move(global_transform,lift,null,.001):return 0.
    to.y=floor_y
    global_position=to
    return d.length()

func walk(input2:Vector2,sprint:bool,dt:float):
    var dir=Vector3(input2.x*cos(heading)+input2.y*sin(heading),0,input2.x*sin(heading)-input2.y*cos(heading))
    var length0=dir.length()*dt
    var ticks=maxi(1,ceili(length0/.075))
    var walked=0.
    for i in ticks:
        walked+=step_toward(dir*dt/ticks)
    total_distance+=walked
    since+=walked
    var stride=1.24 if sprint else .82
    foot_phase+=walked*PI/stride
    bob=lerp(bob,1. if walked>.0001 else 0.,1-exp(-dt*12))
    if since>stride:
        since=0.
        if sound and active:
            footsteps.stream=steps[randi()%4]
            footsteps.pitch_scale=randf_range(.93,1.08)
            footsteps.play()
    return walked

func _physics_process(dt):
    if not active:return
    var v=Input.get_vector("move_left","move_right","move_back","move_forward")
    var fast=Input.is_physical_key_pressed(KEY_SHIFT)
    var speed=5.85 if fast else 2.08
    pace=pace.move_toward(v*speed,dt*(16 if v.length_squared()>0 else 21))
    if pace.length_squared()>.00001:walk(pace,fast,dt)
    else:bob=lerp(bob,0.,1-exp(-dt*14))
    heading+=dt*1.59*(int(Input.is_physical_key_pressed(KEY_RIGHT))-int(Input.is_physical_key_pressed(KEY_LEFT)))
    pitch=clamp(pitch+dt*1.26*(int(Input.is_physical_key_pressed(KEY_UP))-int(Input.is_physical_key_pressed(KEY_DOWN))),-1.5,1.5)

func sync_camera(dt):
    eye_y=lerp(eye_y,global_position.y+HEIGHT,1-exp(-dt*16))
    view.global_position=Vector3(global_position.x,eye_y+sin(foot_phase*2)*bob*.018,global_position.z)
    view.rotation=Vector3(pitch,-heading,0.)
func _process(dt):
    if active:sync_camera(dt)
