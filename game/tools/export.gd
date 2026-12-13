extends SceneTree
func _initialize():
    var p=PCKPacker.new()
    var out=ProjectSettings.globalize_path("res://../.work/GDUT.pck")
    var err=p.pck_start(out)
    if err!=OK:push_error(error_string(err));quit(1);return
    for name0 in ["project.godot",".godot/global_script_class_cache.cfg",".godot/uid_cache.bin","Campus.tscn","campus.gd","walker.gd","daylight.gd","lake.gd","lake.gdshader","hud.gd","Plan.png","Evening.res","Skylight.res","CampusData.scn"]:
        var file="res://"+name0
        err=p.add_file(file,ProjectSettings.globalize_path(file))
        if err!=OK:push_error(error_string(err));quit(1);return
    err=p.flush()
    print("PCK ",out," ",error_string(err))
    quit(0 if err==OK else 1)
