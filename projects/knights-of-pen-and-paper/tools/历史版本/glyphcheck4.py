from PIL import Image, ImageDraw
im=Image.open("old_interface_exact.png")
W,H=im.size
print(W,H)
cases=[]
tests={'中':(990,188,33,46),'的':(480,2679,39,46),'成':(495,1739,44,46),'你':(225,470,44,46)}
canvas=Image.new('RGBA',(1200,600),(30,30,30,255))
d=ImageDraw.Draw(canvas)
row=0
for variant in ['flipx1024','noflipx1024','flipnoplus','noflipnoplus']:
    col=0
    for ch,(x,y,w,h) in tests.items():
        pad=6
        if variant in ('flipx1024','noflipx1024'): ax=1024+x
        else: ax=x
        if 'flip' in variant: ay=H-(y+h)
        else: ay=y
        crop=im.crop((max(0,ax-pad),max(0,ay-pad),min(W,ax+w+pad),min(H,ay+h+pad)))
        crop=crop.resize((crop.width*2,crop.height*2),Image.NEAREST)
        canvas.paste(crop,(col*280+10,row*140+20),crop)
        d.text((col*280+10,row*140+4),variant+" "+ch,fill=(255,255,0))
        col+=1
    row+=1
canvas.save("glyphcheck4.png")
print("ok")
