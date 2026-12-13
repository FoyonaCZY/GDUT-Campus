extends SceneTree
# Fixed day/evening views, slight camera rotation. The same script runs
# against archived builds; command line arguments keep interactive mode off.
var scene
func _initialize():
    scene=load("res://Campus.tscn").instantiate()
    root.add_child(scene)
    call_deferred("sample")

func sample():
    while not scene.live:await process_frame
    scene.set_mode("walk")
    scene.walker.active=false
    scene.ui.visible=false
    scene.daylight.set_quality(1)
    var table={}
    for entry in [["gate",446.,630.,.18,-18.,8.],["lane",95.8,-64.,.1,-28.,3.],
            ["west",-565.,-502.,.08,88.,2.],["lake",343.4,310.,.2,-49.,6.],
            ["evening",319.,142.3,.18,-90.,13.]]:
        scene.daylight.set_sunset(entry[0]=="evening")
        var w=scene.walker
        w.set_point(entry.slice(1))
        var stats=[]
        var start=0
        for k in range(129):
            w.heading=deg_to_rad(entry[4]+10.*sin(float(k)*.035))
            w.sync_camera(.025)
            await RenderingServer.frame_post_draw
            var now=Time.get_ticks_usec()
            if k>=33: stats.append(float(now-start)/1000.)
            start=now
        stats.sort()
        var med=stats[48]
        table[entry[0]]={"median":med,"p95":stats[91],"fps":1000./med,
            "draws":Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
            "vram":Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)}
        print(entry[0]," median=",med," p95=",stats[91]," fps=",1000./med)
    var file=FileAccess.open(OS.get_environment("GDUT_TIMINGS"),FileAccess.WRITE)
    if file:
        file.store_string(JSON.stringify(table,"\t"))
        file.close()
    quit()
