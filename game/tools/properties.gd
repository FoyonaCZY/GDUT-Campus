extends SceneTree
func _initialize():
    for obj in [Environment.new(),DirectionalLight3D.new(),PanoramaSkyMaterial.new(),CameraAttributesPractical.new()]:
        print(obj.get_class())
        var p=[]
        for a in obj.get_property_list():
            p.append(a.name)
        print(p)
        if obj is Node:obj.free()
    var sky=load('res://Skylight.res').get_image()
    var high=-1
    var pos=Vector2()
    var mean=0.
    for x in range(0,sky.get_width(),7):
        for y in range(0,sky.get_height()/2,7):
            var l=sky.get_pixel(x,y).get_luminance()
            mean+=min(l,5.)
            if l>high:
                high=l;pos=Vector2(float(x)/sky.get_width(),float(y)/sky.get_height())
    print("SKY avg ",mean*98/sky.get_width()/sky.get_height()," max ",high," ",pos)
    quit()
