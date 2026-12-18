import UnityPy,struct
from PIL import Image, ImageDraw
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.path_id==2274: raw=o.get_raw_data()
    if o.path_id==20:
        img=o.read().image
        print(img.mode,img.size)
recs={}
for k in range((len(raw)-84-24)//32):
    r=struct.unpack_from('<8i',raw,84+k*32)
    recs[r[0]]=r
chars=[65,72,97,0x4E2D,0x4F60,0x5B57]
mont=Image.new('RGBA',(len(chars)*190,240),(30,30,30,255))
dr=ImageDraw.Draw(mont)
for i,c in enumerate(chars):
    r=recs[c]; x,y,w,h=r[1],r[2],r[3],r[4]
    for row,flip in enumerate([False,True]):
        yy = 4096-y-h if flip else y
        crop=img.crop((x,yy,x+w,yy+h)).convert('RGBA').resize((180,100))
        mont.paste(crop,(i*190+4,30+row*110))
        dr.text((i*190+4,4+row*110),f"{chr(c)} flip={flip} {x},{y},{w},{h}",fill=(255,255,0,255))
mont.save("glyph_check2.png")
print("ok")
