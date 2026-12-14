extends Node3D
const Walker=preload("res://walker.gd")
const Daylight=preload("res://daylight.gd")
const HUD=preload("res://hud.gd")
# east, south, floor elevation, heading from north, vertical gaze
const PLACES={
    "南门":[447.,628.,.18,-18.,8.],
    "图书馆":[335.34,129.20,.182,-96.31,14.7],
    "团结湖":[343.4,310.,.19,-49.,6.],
    "教学楼":[231.24,56.74,.14,-31.,15.25],
    "工学馆":[389.,316.,.03,56.,9.],
    "实验楼":[609.,228.,.07,54.,8.],
    "中心田径场":[-165.,-85.,.22,-90.,3.],
    "体育馆":[-431.,-12.,.2,9.,8.],
    "板球场":[-653.,-3.,.2,-69.,3.],
    "文化活动中心":[65.,-97.,.13,-88.,8.],
    "生活东区":[96.,-250.,.07,0.,6.],
    "生活西区":[-470.6,-406.5,.066,-90.,4.],
    "东一食堂":[149.,-510.,.07,49.,5.],
    "西三食堂":[-518.6,-400.42,.192,-109.,6.],
    "广工通道":[95.7,-171.,.06,0.,2.],
    "求是科技楼":[551.,-148.,.07,-54.,11.],
    "西三宿舍":[-575.2,-502.,.081,90.,4.],
    "教六花径":[168.21,-38.76,.18,0.,12.],
    "东一正门":[203.95,-506.59,.13,33.,16.],
    "教六天桥":[129.77,-154.39,8.46,-90.86,-14.],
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
    walker.arcade_floor=map_model.get_meta("arcade_floor",-.1)
    walker.arcade_bounds=map_model.get_meta("arcade_bounds",Rect2())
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
    daylight.timer=1.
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
            daylight.cycle()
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
        ["南门平台北梯",[372.11,355.37,.14,180,0],24,5.55],
        ["图书馆台阶",[281,140,.18,-90,0],25,5.55],
        ["图书馆入口至中庭",[281,142.395,.18,-90,0],48,5.56],
        ["馆内北折梯",[212.17,132.708,5.58,90,0],15,11.86],
        ["馆内北梯折返",[226.81,135.24,11.873,-90,0],15,16.67],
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
        ["中轴白棚西线",[214.297,11.67,3.32,0,0],64,3.32],
        ["中轴白棚东线",[224.21,11.67,3.32,0,0],64,3.32],
        ["白棚以北同层穿行至北院",[220.55,-12.35,3.35,0,0],95,3.32],
        ["白棚采光井栏杆",[219.19,11.76,3.35,0,0],10,-1],
        ["白棚花钵边缘",[219.19,-11.7,3.35,0,0],10,-1],
        ["教四教六北桥",[201.91,-134.44,8.42,0,0],38,8.42],
        ["工大创谷东侧通廊",[225.13,54.57,.18,0,0],38,.17],
        ["创谷白棚西梯",[210.68,26.71,.17,0,0],15,3.32],
        ["创谷白棚东梯",[227.83,26.71,.17,0,0],15,3.32],
        ["教六紫风铃花径",[168.21,-36.8,.19,0,0],34,.17],
        ["东一饭堂正门",[208.48,-506.71,.13,0,0],8,.611],
        ["东一食堂外梯",[171.16,-515.4,.15,0,0],19,5.35],
        ["东二食堂外梯",[-17.95,-355.3,.17,-90,0],14,5.29],
        ["广工一路转进东区",[292.275,-528.153,.07,-133.0444,0],28,.06],
        ["东苑三横路",[257.47,-503.02,.07,-90,0],106,.06],
        ["东区西门",[-184.66,-406.5,.07,90,0],66,.06],
        ["西区西门过桥",[-1040.32,-406.5,.07,90,0],68,.06],
        ["教学西北门",[-511.42,-214.23,.066,170.15,0],20,.061],
        ["环教西路",[-508.52,-193.88,.066,180,0],116,.061],
        ["西区南缘阻挡",[-567,-255.,.07,147.09,0],41,-1],
        ["西区北门",[-581.39,-611.87,.07,180,0],56,.06],
        ["东门进入西区",[-470.6,-406.5,.07,-90,0],111,.06],
        ["西四平台",[-981.41,-396.36,.146,90,0],31,1.239],
        ["西四石球入口",[-922.42,-397.639,.16,-90,0],15,1.239],
        ["西四转角坡道",[-920.8,-390.853,.146,-90,0],12,1.204],
        ["三饭绿棚坡道",[-495.193,-389.217,.146,-178.298,0],51,5.322],
        ["三饭绿棚下行",[-496.416,-339.011,5.322,1.702,0],49,.23],
        ["创新科技楼桥下东行",[270.,-148.4,.061,90.,0.],184,.061],
        ["创新科技楼桥下西行",[454.,-151.431,.061,-90.,0.],183,.061],
        ["创新科技楼中庭",[357.837,-158.9,.155,0.,0.],27,.157],
        ["三饭上层环廊",[-495.84,-338.837,5.322,180.,0.],16,5.322],
        ["三饭东侧步道",[-489.07,-383.81,.17,-173.28,0],37,.094],
        ["三饭实拍北段",[-490.974,-380.156,.153,176.643,0.],23,.153],
        ["三饭实拍弯道",[-489.6561,-356.794,.153,-171.683,0.],14,.153],
        ["三饭实拍转角",[-491.775,-342.297,.153,179.118,0.],12,.153],
        ["西六全程西行",[-607.25,-394.524,.779,-90,0],33,.648],
        ["西六下行",[-607.25,-394.524,.779,-90,0],9,-.774],
        ["西六下行反向",[-638.271,-394.524,.648,90,0],11,-.774],
        ["西六返程",[-616.25,-394.524,-.774,90,0],9,.779],
        ["西六外侧",[-607.5,-398.19,.648,-90,0],42,.648],
        ["西苑一路北行",[-581.35,-406.5,.07,0,0],95,.07],
        ["西三栋门架",[-581.35,-502,.06,90,0],13,.06],
        ["西三内院",[-568.54,-505.83,.192,0,0],20.75,.192],
        ["西三内廊",[-564.63,-524.441,6.595,90,0],37,6.595],
        ["西区东门棚下",[-494.5,-408.22,.061,90,0],13,.061],
        ["西区东门宽道",[-481.5,-405.3,.061,-90,0],13,.061],
        ["西三门廊",[-568,-502.,.07,0,0],17,.17],
        ["西区健身带旁",[-565,-502,.08,90,0],84,.06],
        ["体育馆北侧天桥",[-313.8,-175.59,5.46,0,0],91,6.4],
        ["天桥北端梯段",[-290.22,-267.39,.16,-90,0],23,6.4],
        ["排球场主通道",[-443.535,34.51,.146,180,0],57,.174],
        ["排球场横道",[-461.86,61.473,.168,90,0],51,.168],
        ["篮球场A区通道",[-221.5,26.4,.16,180,0],102,.164],
        ["篮球场B区通道",[-334.5,5.65,.16,180,0],102,.165],
        ["湖西篮球场",[-24.87,115.8,.16,180,0],97,.171],
        ["湖西独立足球场",[16.4,97.6,.155,180,0],108,.2],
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
    for i in range(6):
        var z0:float=.192 if i==0 else i*3.26+.069
        var z1:float=(i+1)*3.26+.069
        var mid:float=(z0+z1)*.5
        paths.append(["西三上行 %dA"%(i+1),[-565.325,-526.686,z0,90,0],5.02,mid])
        paths.append(["西三转身 %d"%(i+1),[-560.4,-526.686,mid,0,0],2.61,mid])
        paths.append(["西三上行 %dB"%(i+1),[-560.4,-529.296,mid,-90,0],4.51,z1])
        paths.append(["西三下行 %dB"%(i+1),[-564.91,-529.296,z1,90,0],4.51,mid])
        paths.append(["西三下行 %dA"%(i+1),[-560.4,-526.686,mid,-90,0],4.9,z0])
    for item in paths:
        walker.set_point(item[1])
        var start=walker.global_position
        for i in range(item[2]*20):walker.walk(Vector2(0,3.),false,1./60.)
        var end=walker.global_position
        var ok=abs(end.y-item[3])<.39 and end.distance_to(start)>item[2]-.6 if item[3]!=-1 else end.distance_to(start)<item[2]-2
        print(item[0]," ",start," -> ",end," ",ok)
        if not ok:bad+=1
    # Keep one capsule throughout the recorded walk. Teleports between
    # buildings would miss railings, gaps and unintended floor transitions.
    var route56=[
        [238,32.275,0.177],[240.34,32.275,0.18],[246.18,32.275,1.754],[246.18,35.081,1.754],
        [239.2,35.081,3.32],[237,34.92,3.32],[237,21.349,3.32],[236.851,12.93,3.32],
        [236.5,5,3.32],[235.88,5.89,3.32],[227.37,5.84,3.32],[224.26,3.71,3.32],
        [224.21,-19.04,3.32],[228.764,-19.04,3.32],[231.391,-21.36,3.32],[231.491,-32.255,3.32],
        [236.818,-32.255,3.32],[236.822,-38.383,3.32],[236.41,-57.1,3.32],[236.41,-64.8,3.32],
        [236.41,-76.48,3.32],[226.4,-77.158,3.32],[212.5,-77.16,3.32],[202.13,-77.16,3.32],
        [201.74,-84.78,3.32],[201.91,-98.43,3.32],[201.91,-110.087,3.32],[202.31,-116.03,3.32],
        [216,-116.08,3.32],[217,-129.41,3.32],[214.632,-134.21,3.32],[214.62,-137.85,3.32],
        [219.3,-141.25,3.32]]
    walker.set_point([route56[0][0],route56[0][1],route56[0][2],0.,0.])
    for k56 in range(1,route56.size()):
        var stop56=route56[k56]
        var target56=Vector2(stop56[0],stop56[1])
        var delta56=target56-Vector2(walker.global_position.x,walker.global_position.z)
        var ticks56=maxi(1,ceili(delta56.length()/.046))
        var dir56=Vector2(delta56.x,-delta56.y)*60./ticks56
        var low56=walker.global_position.y
        var high56=low56
        for step56 in ticks56:
            walker.walk(dir56,false,1./60.)
            low56=minf(low56,walker.global_position.y)
            high56=maxf(high56,walker.global_position.y)
        var pose56=walker.global_position
        if Vector2(pose56.x,pose56.z).distance_to(target56)>.21 or abs(pose56.y-stop56[2])>.14 or (k56>4 and (low56<3.22 or high56>3.48)):
            print("教五教六路线中断 ",k56," ",pose56," → ",stop56," 高差 ",low56," ",high56)
            bad+=1
            break
    print("教五教六连续走测 ",walker.global_position)
    print("failed=",bad)
    get_tree().quit(0 if bad==0 else 1)

func snapshots(args):
    var dir=OS.get_environment("GDUT_CAPTURE")
    for name0 in args.slice(1):
        if name0 in ["DAY","SUNSET","NIGHT"]:
            daylight.set_sunset(name0!="DAY",name0=="NIGHT")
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
        daylight.timer=1.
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
