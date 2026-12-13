from PIL import Image,ImageDraw
im=Image.new("RGBA",(256,256))
d=ImageDraw.Draw(im)
d.rounded_rectangle((1,1,254,254),radius=52,fill="#143d40")
d.ellipse((159,31,208,80),fill="#f1b560")
for x in (40,67,94,162,189,216):
    d.line((x,95,x,180),fill="#f8f4e3",width=10)
d.line([(19,92),(128,65),(237,92)],fill="#fff6e7",width=11)
d.line((26,104,230,104),fill="#e2e3ce",width=8)
for i in range(3):
    d.line((98-i*7,165+i*15,158+i*7,165+i*15),fill="#efb25a",width=8)
d.line((30,195,68,195),fill="#c7d3ce",width=8)
d.line((188,195,226,195),fill="#c7d3ce",width=8)
im.save("source/campus.ico",sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
