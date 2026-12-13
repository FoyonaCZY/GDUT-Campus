extends Node3D
const Walker=preload("res://walker.gd")
const Daylight=preload("res://daylight.gd")
const HUD=preload("res://hud.gd")
# east, south, floor elevation, heading from north, vertical gaze
const PLACES={
    "南门":[447.,628.,.18,-18.,8.],
    "图书馆":[319.,156.,.18,-82.,7.5],
    "团结湖":[343.4,310.,.19,-49.,6.],
    "教学楼":[199.,63.,.07,5.,9.],
    "工学馆":[389.,316.,.03,56.,9.],
    "实验楼":[609.,228.,.07,54.,8.],
    "中心田径场":[-165.,-85.,.22,-90.,3.],
    "体育馆":[-431.,-12.,.2,9.,8.],
    "板球场":[-653.,-3.,.2,-69.,3.],
    "文化活动中心":[65.,-97.,.13,-88.,8.],
    "生活东区":[96.,-250.,.07,0.,6.],
    "生活西区":[-582.,-407.,.07,-84.,5.],
    "东一食堂":[149.,-510.,.07,49.,5.],
    "西三食堂":[-583.1,-361.2,.06,84.,9.],
    "广工通道":[95.7,-171.,.06,0.,2.],
    "求是科技楼":[551.,-148.,.07,-54.,11.],
}
var walker=Walker.new()
var daylight=Daylight.new()
var ui=HUD.new()
var map_model:Node3D
var mode="start"
var previous="start"
var checkpoint="南门"
var automated=false
var live=false
func _ready():
    automated=OS.get_cmdline_user_args().size()>0
    if not automated:get_window().mode=Window.MODE_FULLSCREEN
    if automated and OS.has_environment('GDUT_CAPTURE'):
        get_window().borderless=true
        var dims=OS.get_environment('GDUT_SIZE').split('x')
        if dims.size()==2:get_window().size=Vector2i(int(dims[0]),int(dims[1]))
    for item in [["forward",KEY_W],["back",KEY_S],["left",KEY_A],["right",KEY_D]]:
        var action="move_"+item[0]
        if not InputMap.has_action(action):InputMap.add_action(action)
        var ev=InputEventKey.new()
        ev.physical_keycode=item[1]
        InputMap.action_add_event(action,ev)
    var stage=CanvasLayer.new()
    add_child(stage)
    ui.game=self
    stage.add_child(ui)
    ui.display("load")
    await get_tree().process_frame
    add_child(daylight)
    map_model=load("res://CampusData.scn").instantiate()
    add_child(map_model)
    var lake=map_model.get_node_or_null("00 地形水系/团结湖 · 河涌水面")
    if lake:
        var reflection=preload("res://lake.gd").new()
        add_child(reflection)
        reflection.install(self,lake)
    daylight.collect_lighting(map_model)
    add_child(walker)
    await get_tree().physics_frame
    await get_tree().physics_frame
    warp("南门")
    live=true
    set_mode("start")
    if automated:
        var args=OS.get_cmdline_user_args()
        if args.has("verify"):await probes()
        elif args.has("views"):await snapshots(args)
        elif args.has("verify_run"):await run_checks()

func set_mode(next):
    if next=="map":previous=mode
    mode=next
    walker.active=(mode=="walk")
    walker.pace=Vector2.ZERO
    if not automated:
        Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if walker.active else Input.MOUSE_MODE_VISIBLE
    ui.display(mode)
    walker.view.fov=68. if walker.active or mode=="map" else 60.

func warp(place):
    checkpoint=place
    walker.set_point(PLACES[place])

func travel(place):
    warp(place)
    set_mode("walk")

func _notification(what):
    if what==NOTIFICATION_APPLICATION_FOCUS_OUT and live and mode=="walk" and not automated:
        set_mode("pause")

func _input(e):
    if not live:return
    if e is InputEventMouseMotion and mode=="walk" and not automated:
        walker.look(e.screen_relative)
    if not (e is InputEventKey and e.pressed and not e.echo):return
    match e.physical_keycode:
        KEY_ESCAPE:
            if mode=="walk":set_mode("pause")
            elif mode=="map":set_mode(previous)
            elif mode=="pause":set_mode("walk")
        KEY_ENTER,KEY_KP_ENTER:
            if mode in ["pause","start"]:set_mode("walk")
        KEY_M:
            if mode=="map":set_mode(previous)
            else:set_mode("map")
        KEY_F11:
            if DisplayServer.window_get_mode()==DisplayServer.WINDOW_MODE_FULLSCREEN:
                DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
            else:DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
        KEY_H:
            if mode=="walk":ui.visible=not ui.visible
        KEY_R:
            if mode=="walk":warp(checkpoint)
        KEY_T:
            daylight.set_sunset(not daylight.evening)
            ui.queue_redraw()
        KEY_Q:
            if mode=="walk":walker.sound=not walker.sound
    if e.physical_keycode in [KEY_ESCAPE,KEY_ENTER,KEY_KP_ENTER,KEY_M,KEY_F11,KEY_R,KEY_H,KEY_Q]:
        get_viewport().set_input_as_handled()

func probes():
    var bad=0
    for key in PLACES:
        warp(key)
        var p=walker.global_position
        var y=walker.surface(p.x,p.z,p.y+.3,p.y-.4)
        for i in range(40):walker.walk(Vector2(0.,2.1),false,1./60.)
        var delta=walker.global_position.distance_to(p)
        print(key," y=",y," motion=",delta)
        if y<-1 or delta<.7:bad+=1
    var paths=[
        ["主门台阶",[435,601,.15,0,0],36,5.55],
        ["图书馆台阶",[281,140,.18,-90,0],25,5.55],
        ["图书馆北梯",[281,113.6,.18,-90,0],25,5.55],
        ["图书馆南梯",[281,172.1,.18,-90,0],25,5.55],
        ["文化中心南阶",[54,-76.25,.15,-90,0],23,2.19],
        ["文化中心北阶",[54,-116.25,.15,-90,0],23,2.19],
        ["教六过街天桥",[131.7,-168.,8.46,180,0],31,8.46],
        ["教六桥下",[153.,-154.,.07,-90,0],32,.06],
        ["教六桥北阶",[158.1,-173.15,.15,-90,0],26,8.46],
        ["教一外梯首跑",[671.687,-9.39,.15,180,0],11,2.255],
        ["教五外梯首跑",[129.747,-11.11,.15,180,0],11,2.255],
        ["教五转角平台",[127.993,-.31,2.255,0,0],11,4.36],
        ["东一食堂外梯",[171.16,-515.4,.15,0,0],19,5.35],
        ["东二食堂外梯",[-17.95,-355.3,.17,-90,0],14,5.29],
        ["西区健身带旁",[-565,-502,.08,90,0],84,.06],
        ["看台底层",[-253,-123,.14,-90,0],21,.12],
        ["桥下通道",[96,-185,.07,0,0],58,.06],
        ["教学区大道",[95.8,59,.07,0,0],190,.06],
        ["西苑路",[-588,-406.5,.07,-90,0],168,.06],
        ["操场",[-195,-38,.22,0,0],90,.22],
        ["湖岸阻挡",[360.,328.,.07,-90,0],38,-1],
        ["图书馆西桥",[105.,231.,.21,54.7824,0],41,.21],
        ["半岛步桥",[206.,284.,.21,51.5819,0],36,.21],
        ["湖面步桥",[230,526,.18,90,0],48,.21],
        ["立面阻挡",[278,126,.18,-90,0],50,-1]]
    for item in paths:
        walker.set_point(item[1])
        var start=walker.global_position
        for i in range(item[2]*20):walker.walk(Vector2(0,3.),false,1./60.)
        var end=walker.global_position
        var ok=abs(end.y-item[3])<.39 and end.distance_to(start)>item[2]-.6 if item[3]>-.1 else end.distance_to(start)<item[2]-2
        print(item[0]," ",start," -> ",end," ",ok)
        if not ok:bad+=1
    print("failed=",bad)
    get_tree().quit(0 if bad==0 else 1)

func snapshots(args):
    var dir=OS.get_environment("GDUT_CAPTURE")
    for name0 in args.slice(1):
        if name0 in ["DAY","SUNSET"]:
            daylight.set_sunset(name0=="SUNSET")
            continue
        if name0 in ["HD","ULTRA","PERF"]:
            daylight.set_quality({"HD":1,"ULTRA":2,"PERF":0}[name0])
            continue
        var p=name0.split("~")
        var k=p[0]
        if k=="menu":
            warp("南门")
            set_mode("start")
        elif k=="map":
            set_mode("map")
        else:
            set_mode("walk")
            if p.size()>1:
                var ds=[]
                for q in p[1].split(","):ds.append(q.to_float())
                walker.set_point(ds)
                if ds.size()>=6:
                    # A fixed survey camera for paired, repeatable render checks.
                    walker.global_position.y=ds[2]-1.66
                    walker.eye_y=ds[2]
                    walker.view.fov=ds[5]
                    walker.sync_camera(.001)
            else:warp(k)
            ui.visible=args[0]!="views" or k=="生活东区"
        for i in 26:await get_tree().process_frame
        await RenderingServer.frame_post_draw
        var frame=get_viewport().get_texture().get_image()
        var result=frame.save_png(dir+"/"+k+".png")
        print(k," ",walker.global_position," ",error_string(result)," ",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)," draws, ",Engine.get_frames_per_second()," fps")
    get_tree().quit()

func run_checks():
    travel("南门")
    for i in 120:
        walker.walk(Vector2(0,2.0),false,1./60.)
        await get_tree().physics_frame
    print("interactive check ",walker.global_position)
    get_tree().quit()
