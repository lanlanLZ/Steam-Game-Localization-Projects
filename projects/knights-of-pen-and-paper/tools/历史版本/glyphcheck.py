from PIL import Image
im=Image.open("old_interface_exact.png")
chars={'A':(990,2847,19,29),'中':(990,188,33,46),'你':(225,470,44,46),'的':(480,2679,39,46),'字':(945,1269,44,46)}
W=140
canvas=Image.new('RGBA',(W*len(chars),150),(255,255,255,255))
from PIL import ImageDraw
d=ImageDraw.Draw(canvas)
for i,(ch,(x,y,w,h)) in enumerate(chars.items()):
    ax=1024+x; ay=4096-(y+h)
    crop=im.crop((ax,ay,ax+w,ay+h)).resize((w*3,h*3),Image.NEAREST)
    canvas.paste(crop,(i*W+5,20),crop)
    d.text((i*W+5,2),"x+1024,yflip",fill=(0,0,0))
canvas.save("glyphcheck3.png")
print("saved")
