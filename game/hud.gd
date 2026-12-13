extends Control
# Lightweight native HUD. Map pixels use exactly the same origin as drawing coordinates.
var game
var state="load"
var font_main=SystemFont.new()
var font_bold=SystemFont.new()
var map_tex:Texture2D
var hits=[]
var accent=Color("efb35f")
var white=Color("fafbf7")
var dim=Color("c9d9dc")
var ink=Color("172b30")
var shadow=Color(0,0,0,.38)
var last_pos=Vector3.ZERO
var last_yaw=0.
var elapsed=0.
func _ready():
    set_anchors_and_offsets_preset(PRESET_FULL_RECT)
    mouse_filter=MOUSE_FILTER_STOP
    font_main.font_names=PackedStringArray(["Microsoft YaHei UI","Microsoft YaHei","SimHei"])
    font_bold.font_names=font_main.font_names
    font_bold.font_weight=700
    var image=Image.new()
    image.load_png_from_buffer(FileAccess.get_file_as_bytes("res://Plan.png"))
    image.generate_mipmaps()
    map_tex=ImageTexture.create_from_image(image)

func display(m):
    state=m
    visible=true
    mouse_default_cursor_shape=CURSOR_ARROW
    queue_redraw()
func _process(delta):
    if state=="walk":
        elapsed+=delta
        if elapsed>.04 and (last_pos!=game.walker.global_position or last_yaw!=game.walker.heading):
            elapsed=0
            queue_redraw()
func label(p,txt,sz,c,bold=false,center=false):
    var font=font_bold if bold else font_main
    if center:p.x-=font.get_string_size(txt,HORIZONTAL_ALIGNMENT_LEFT,-1,sz).x*.5
    draw_string(font,p,txt,HORIZONTAL_ALIGNMENT_LEFT,-1,sz,c)
func panel(r,color,corner=9,border=Color.TRANSPARENT):
    var box=StyleBoxFlat.new()
    box.set_corner_radius_all(corner)
    box.bg_color=color
    if border.a>0:
        box.set_border_width_all(1);box.border_color=border
    draw_style_box(box,r)
func button(r,txt,action,primary=false):
    var hover=r.has_point(get_local_mouse_position())
    var color=accent if primary else Color(.045,.1,.12,.78)
    panel(r,color.lightened(.18) if hover else color,9,Color(1.,1.,1.,.18))
    label(r.get_center()+Vector2(0,7),txt,20,ink if primary else white,true,true)
    hits.append([r,action])
func marker(p,r):
    var v=Vector2(sin(game.walker.heading),-cos(game.walker.heading))
    var w=v.orthogonal()
    draw_circle(p,r*1.45,Color(.04,.13,.13,.7))
    draw_colored_polygon(PackedVector2Array([p+v*r*1.25,p-v*r*.78-w*r*.86,p-v*r*.41,p-v*r*.78+w*r*.86]),accent)
func _draw():
    hits=[]
    var w=size.x
    var h=size.y
    if state=="load":
        draw_rect(Rect2(Vector2.ZERO,size),ink)
        label(size/2+Vector2(0,-6),"广东工业大学",35,white,true,true)
        label(size/2+Vector2(0,42),"正在载入大学城校区",18,dim,false,true)
        return
    if state=="walk":
        var q=game.walker.global_position
        last_pos=q
        last_yaw=game.walker.heading
        var p=Vector2(32,32)
        var card=Rect2(p,Vector2(194,184))
        panel(card.grow(4.),Color(.04,.1,.09,.62),9)
        draw_texture_rect_region(map_tex,card,Rect2((Vector2(q.x,q.z)+Vector2(1100,800))*2.-card.size*.86,card.size*1.72))
        panel(Rect2(p+Vector2(164,6),Vector2(24,26)),Color(.04,.09,.1,.78),5)
        label(p+Vector2(176,25),"N",15,white,true,true)
        marker(card.get_center(),10.)
        var title="大学城校区"
        var closest=122.
        for key in game.PLACES:
            var dest=game.PLACES[key]
            var distance0=Vector2(q.x-dest[0],q.z-dest[1]).length()
            if distance0<closest:
                closest=distance0
                title=key
        if closest>100.:
            if q.z<-240:title="生活东区" if q.x>-390 else "生活西区"
            elif q.x<-125:title="体育区"
            elif q.x>430 and q.z>80:title="科研区"
            elif q.x>99 and q.z<77:title="教学区"
            else:title="大学城校区"
        panel(Rect2(p+Vector2(-4,178),Vector2(202,41)),Color(.045,.105,.115,.84),5)
        label(p+Vector2(6,206),title,18,white,true)
        label(p+Vector2(127,205),"M  地图",15,dim)
        panel(Rect2(w-189,h-65,159,36),Color(.03,.07,.09,.56),8)
        label(Vector2(w-175,h-41),"H  隐藏   Esc  菜单",15,white)
        return
    if state=="map":
        draw_rect(Rect2(Vector2.ZERO,size),Color(.04,.11,.13,.92))
        var s=minf((w-450.)/2200.,(h-88.)/1600.)
        var r=Rect2(Vector2(31,h*.5-800*s),Vector2(2200,1600)*s)
        panel(r.grow(2),Color(.24,.33,.35,.81),6)
        draw_texture_rect(map_tex,r,false)
        var a=r.get_center()
        var used=[]
        var i=0
        for key in game.PLACES:
            var dest=game.PLACES[key]
            var pos=a+Vector2(dest[0],dest[1])*s
            var original=pos
            for k in 64:
                var empty=true
                for pt in used:
                    if pos.distance_to(pt)<38.:empty=false
                if empty:break
                pos=original+Vector2.from_angle(k*PI/4.)*(1.+floor(k/8.))*14.
            used.append(pos)
            draw_line(original,pos,ink,2)
            var box=Rect2(pos-Vector2(16,16),Vector2(32,32))
            var btn=Rect2(w-381+(i%2)*174,163.+floor(i/2.)*52,163,44)
            var hover=btn.has_point(get_local_mouse_position()) or box.has_point(get_local_mouse_position())
            draw_circle(pos,16,accent if hover else ink)
            label(pos+Vector2(0,6),str(i+1),16,ink if hover else white,true,true)
            panel(btn,accent if hover else Color(.12,.21,.23,.9),7)
            label(btn.position+Vector2(11,28),"%02d"%(i+1),15,ink if hover else accent,true)
            label(btn.position+Vector2(43,28),key,18,ink if hover else white)
            hits.append([box,key]);hits.append([btn,key])
            i+=1
        marker(a+Vector2(game.walker.global_position.x,game.walker.global_position.z)*s,6)
        label(Vector2(w-378,108),"选择起点",36,white,true)
        label(Vector2(w-377,140),"广东工业大学   /   大学城校区",17,dim)
        button(Rect2(w-381,702,337,55),"返回    M","back")
        return
    var paused=state=="pause"
    var gy=h-327
    if paused:draw_rect(Rect2(Vector2.ZERO,size),Color(.01,.04,.07,.37))
    var edge=Color(.01,.03,.04,0)
    var foot=Color(.006,.022,.027,.97)
    draw_polygon(PackedVector2Array([Vector2(0,gy-127),Vector2(w,gy-127),Vector2(w,h),Vector2(0,h)]),PackedColorArray([edge,edge,foot,foot]))
    var x=67.
    draw_rect(Rect2(x,gy+9,5,29),accent)
    label(Vector2(x+18,gy+32),"广东工业大学    /    大学城校区",21,white,true)
    label(Vector2(x-3,gy+109),"暂停漫游" if paused else "大学城漫游",57,white,true)
    label(Vector2(x+1,gy+154),"W A S D  移动      鼠标  环顾      Shift  快走      M  地图      R  回到起点      T  光照      F11  全屏",18,dim)
    button(Rect2(x,gy+189,191,60),"继续漫游" if paused else "开始漫游","enter",true)
    button(Rect2(x+204,gy+189,174,60),"选择起点","map")
    button(Rect2(x+391,gy+189,165,60),"画质   "+game.daylight.MODES[game.daylight.preset],"quality")
    button(Rect2(x+569,gy+189,159,60),"脚步声   "+("开" if game.walker.sound else "关"),"audio")
    button(Rect2(x+741,gy+189,151,60),"光照   "+game.daylight.TIMES[game.daylight.period()],"light")
    button(Rect2(w-173,gy+189,117,60),"退出","quit")
    label(Vector2(x,h-23),"实景参考  广东工业大学图库    ·    材质  Poly Haven    ·    校外轮廓  © OpenStreetMap contributors · Overture · Q. Shi et al.",13,Color(.78,.84,.85,.87))

func _gui_input(event):
    if state=="walk" or state=="load":return
    if event is InputEventMouseMotion:
        mouse_default_cursor_shape=CURSOR_ARROW
        for row in hits:
            if row[0].has_point(event.position):mouse_default_cursor_shape=CURSOR_POINTING_HAND
        queue_redraw()
    if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
        for row in hits:
            if not row[0].has_point(event.position):continue
            var k=row[1]
            match k:
                "enter":game.set_mode("walk")
                "quit":get_tree().quit()
                "map":game.set_mode("map")
                "back":game.set_mode(game.previous)
                "quality":game.daylight.set_quality((game.daylight.preset+1)%3)
                "light":game.daylight.cycle()
                "audio":game.walker.sound=not game.walker.sound
                _:game.travel(k)
            queue_redraw()
            return
