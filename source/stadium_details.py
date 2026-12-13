"""Small-scale sports-field features derived from references 083–088."""
from architecture import *
from textures import folder,materials,font
from PIL import Image,ImageDraw

def seats():
    if 'chairs' in materials:return
    im=Image.new('RGB',(1024,128),'#777777')
    draw=ImageDraw.Draw(im)
    for j in range(16):
        u=j*64
        draw.rectangle([u,3,u+63,126],'#8f8f8f')
        draw.rounded_rectangle([u+1,5,u+62,103],9,'#c2c2c2')
        draw.rounded_rectangle([u+2,6,u+61,54],7,'#ebebeb')
        draw.rounded_rectangle([u+4,12,u+59,62],8,'#cdcdcd')
        draw.rounded_rectangle([u+4,70,u+60,95],6,'#f1f1f1')
        draw.line([(u+8,76),(u+54,76)],'#ffffff',3)
        draw.line([(u+16,97),(u+16,119)],'#a6a6a6',3)
        draw.line([(u+49,97),(u+49,119)],'#a6a6a6',3)
    im.save(folder/'stands.png',optimize=True)
    materials['chairs']=dict(name='看台座椅',tex='stands.png',rough=.69)

def race_numbers(m,x,y,r,half):
    # Keep the start and finish blocks legible from either direction.
    for s in [-1,1]:
        sy=y+half*s
        for lane in range(8):
            name='lane_'+str(lane+1)
            if name not in materials:
                image=Image.new('RGBA',(96,128),(255,255,255,0))
                ImageDraw.Draw(image).text((48,56),str(lane+1),fill='white',font=font(103),anchor='mm')
                image.save(folder/(name+'.png'),optimize=True)
                materials[name]=dict(name='跑道数字'+str(lane+1),cut=True,tex=name+'.png')
            cx=x+s*(r+1.22*(lane+.5));cy=sy-s*1.28
            m.face([(cx-s*.401,cy+s*.79,.234),(cx-s*.401,cy-s*.79,.234),
                    (cx+s*.401,cy-s*.79,.234),(cx+s*.401,cy+s*.79,.234)],'faf1dc',name,
                   [(0,1),(0,0),(1,0),(1,1)])
            for yy in (-35,-17,9,24):
                m.box(cx,y+s*yy,.208,.52,.095,.013,'e7be61' if yy<1 else 'c2ced5')
            # Staggered breaks on the two bends.
            angle=.1+.071*lane
            for dy in (0,.012):
                pts=[(x+s*(r+1.22*(lane+delta))*cos(angle+dy),
                      sy+s*(r+1.22*(lane+delta))*sin(angle+dy)) for delta in (0.,1.)]
                m.stroke(pts,.215,.10,'ede4db')
        m.stroke([(x+s*r,sy),(x+s*(r+9.76),sy)],.231,.16,'fcf4e5')
        for yy in (-39,-33,-26,26,33,39):
            sx=x+s*r
            m.box(sx,y+yy,.193,.215,2.,.077,'dddacf')
        # Low corner flag and a padded base plate at each side of the pitch.
        for side in [-1,1]:
            px=x+side*34.2;py=y+s*52.85
            m.pole(px,py,.204,.026,1.59,'f3f1da',7)
            m.face([(px,py,1.83),(px+side*.49,py+.09,1.66),(px,py,1.5)],'e8cc47','fabric')

def trim_stand(m,x,cy):
    # White broken ring and angular motif inside the red middle section.
    # This is a reduced seating pattern seen at distance, not a logo texture.
    def pos(u,v):
        n=10.+v
        return (x-.87*n+.53,cy-u,3.65+.52*n)
    def stroke(poly):
        for a,b in zip(poly,poly[1:]):m.rod(pos(*a),pos(*b),.109,'ebe9d8',6)
    for t in [0.,pi]:
        stroke([(5.91*cos(a),5.53*sin(a))for a in seq(t+.12,t+pi-.11,18)])
    for sign1 in (-1,1):
        stroke([(sign1*3.56,-.61),(sign1*3.56,1.6),(sign1*1.36,3.53),(sign1*.39,2.45),
                (sign1*2.02,1.32),(sign1*2.02,-.3),(sign1*.59,-2.85),(sign1*.24,-1.82)])
    for yy in (cy-14.1,cy+14.1):
        for i in range(20):
            p=(x-i*.87,yy,3.12+i*.52)
            if i%3==0:m.pole(p[0],p[1],p[2]-.1,.047,1.14,'c5c5bc',6)
        m.rod((x,yy,4.1),(x-19*.87,yy,4.1+19*.52),.067,'eeece7')
