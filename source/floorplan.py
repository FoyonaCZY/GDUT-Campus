"""North-up vector plan rasterization for the offline game HUD."""
from PIL import Image,ImageDraw
from layout import *
def save_map():
    scale=2
    image=Image.new("RGB",(2200*scale,1600*scale),'#253b40')
    d=ImageDraw.Draw(image)
    def project(pt):return (round((pt[0]+1100)*scale),round((pt[1]+800)*scale))
    def poly(g,c):
        for part in parts(g):
            if part.area<8:continue
            d.polygon([project(q) for q in part.exterior.coords],fill=c)
    for x in range(0,2200*scale,200):d.line((x,0,x,3200),'#2b4348',2)
    for y in range(0,1600*scale,200):d.line((0,y,4400,y),'#2b4348',2)
    poly(base,'#adc6a2')
    poly(campus,'#cad5b6')
    for g in G:poly(g,'#a7c89d')
    poly(water,'#5d9da0')
    for name,w,line,k in roads:
        d.line([project(p) for p in line.coords], fill='#e5e4c5' if k=='walk' else '#fff9e6' if k not in ('outer','ring') else '#7e9792',width=max(2,round(w*scale)),joint='curve')
    from waterfront import waterside
    poly(waterside()[0],'#eadfc7')
    for a,b in footbridges:d.line((project(a),project(b)),fill='#fffaee',width=8)
    poly(rect(168,101,349,185),'#e8decb')
    poly(rect(366,370,470,632),'#ece1c9')
    for x,y in [(-192.6,-83.1),(-3,309)]:
        line=LineString([(x,y-42),(x,y+42)])
        poly(line.buffer(47),'#bd7c69');poly(line.buffer(36),'#79a874')
        d.line((project((x-33,y)),project((x+33,y))),'#ecedd4',3)
    poly(disk(-700,-11,85),'#719a70')
    poly(frame(disk(-700,-11,84),3),'#efe6d0')
    for x in [-372,-347,-322,-297,-271,-252,-233,-210,-191,-172,-153]:
        for y in ([25,57,89]if x<-286 else [46,78,110]):poly(rect(x-8,y-14,x+8,y+14),'#789192')
    from volleyball import PAD,ROWS,LANES,TREE,WALK
    poly(PAD,'#619aba')
    for u in ROWS:
        for v in LANES:poly(rect(u-4.52,v-9.,u+4.52,v+9.),'#df986b')
    poly(path(smooth(WALK,3),3.85),'#e9decb')
    poly(disk(*TREE,2.73),'#729760')
    poly(rect(-5.65,102.,61.75,205.34),'#6d9974')
    poly(frame(rect(-2.14,105.5,58.31,201.86),.71),'#eff7e9')
    poly(rect(-316.9,-269.73,-310.82,-177.88),'#ede8cf')
    for i,p in enumerate(B):
        if i in (48,51):continue
        if i in (2,14,16,45,52,107,119,124,126,135,136,137,138,139):continue
        poly(p,'#738184')
        poly(dil(p,-1.4),'#98a09e' if i not in [134,21,22,23,53,130] else '#c4785c')
        for part in parts(p):
            for hole in part.interiors:poly(Polygon(hole),'#b7cca8')
    from teaching_quads import map_shapes
    wings,links=map_shapes()
    for p in links:poly(p,'#98aa9e')
    for p in wings:
        poly(p,'#738184')
        poly(dil(p,-1.3),'#98a09e')
    poly(disk(219.4,45.46,5.),'#8eaf72')
    poly(rect(166.7,-65.,169.7,-35.),'#fbeae2')
    for x,y in [(17,-478),(36,-478),(55,-478),(74,-478),(17,-444),(36,-444),(55,-444),(74,-444)]:
        poly(rect(x-7,y-14,x+7,y+14),'#789192')
    image.save('game/Plan.png')
if __name__=='__main__':save_map()
