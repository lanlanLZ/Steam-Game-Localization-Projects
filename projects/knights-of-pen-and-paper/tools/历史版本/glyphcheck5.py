from PIL import Image, ImageDraw
im=Image.open("old_interface_exact.png").convert("RGBA")
tests=[('中',990,188,33,46),('的',480,2679,39,46),('成',495,1739,44,46),('你',225,470,44,46),('A',990,2847,19,29)]
Z=6
W=300
canvas=Image.new('RGBA',(W*len(tests),340),(40,40,40,255))
d=ImageDraw.Draw(canvas)
for i,(ch,x,y,w,h) in enumerate(tests):
    px,py=1024+x,y
    box=(max(0,px-12),max(0,py-12),min(2048,px+w+12),min(4096,py+h+12))
    crop=im.crop(box)
    crop=crop.resize((crop.width*Z,crop.height*Z),Image.NEAREST)
    canvas.paste(crop,(i*W+10,40),crop)
    d.rectangle([i*W+10+12*Z,40+12*Z,i*W+10+(12+w)*Z,40+(12+h)*Z],outline=(255,0,0,255),width=2)
    d.text((i*W+10,10),f"{ch} rect {px},{py},{w},{h}",fill=(255,255,0))
canvas.save("glyphcheck5.png")
print("ok")
