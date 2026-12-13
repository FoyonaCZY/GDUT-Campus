extends SceneTree
func _initialize():
    for pair in [["sky4k","Skylight"],["sunset4k","Evening"]]:
        var im=Image.new()
        var err=im.load(ProjectSettings.globalize_path("res://../data/pbr/"+pair[0]+".hdr"))
        if err!=OK:quit(1);return
        var maxloc=Vector2()
        var high=0.
        var lum=0.
        var avg=Color.BLACK
        for i in range(0,im.get_width(),4):
            for j in range(0,im.get_height()/2,4):
                var c=im.get_pixel(i,j)
                var l=c.get_luminance()
                lum+=min(l,4.)
                if l<5:avg+=c
                if l>high:
                    maxloc=Vector2(float(i)/im.get_width(),float(j)/im.get_height())
                    high=l
        var factor=32./im.get_width()/im.get_height()
        print(pair[0]," ",maxloc," peak ",high," avg ",lum*factor," ",avg*factor)
        im.generate_mipmaps()
        err=ResourceSaver.save(ImageTexture.create_from_image(im),"res://"+pair[1]+".res",ResourceSaver.FLAG_COMPRESS)
        if err!=OK:quit(1);return
    quit()
