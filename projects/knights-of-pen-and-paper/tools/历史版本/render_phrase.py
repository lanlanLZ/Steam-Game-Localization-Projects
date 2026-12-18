import struct
from PIL import Image, ImageDraw
import numpy as np
# glyph table from old UIFont (hardcode parse)
raw=open('old_uifont_raw.bin','rb').read() if __import__('os').path.exists('old_uifont_raw.bin') else None
import UnityPy
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.type.name=='MonoBehaviour' and o.path_id==2274:
        raw=o.get_raw_data()
        open('old_uifont_raw.bin','wb').write(raw)
off=84
cnt=struct.unpack_from('<i',raw,80)[0]
glyphs={}
for i in range(cnt):
    v=struct.unpack_from('<8i',raw,off); off+=32
    glyphs[v[0]]=v
print("glyphs",len(glyphs),"of 2034; sample idx",min(glyphs),max(glyphs))
atlas=Image.open("old_interface_exact.png").convert("RGBA")
def render(text):
    cells=[]
    x=0
    for ch in text:
        g=glyphs.get(ord(ch))
        if g is None:
            continue
        idx,gx,gy,w,h,ox,oy,adv=g
        cells.append((x+ox, oy, gx, gy, w, h))
        x += adv
    W=max(x,10)+10
    H=90
    canvas=Image.new("RGBA",(W,H),(30,30,30,255))
    for (dx,dy,gx,gy,w,h) in cells:
        crop=atlas.crop((1024+gx, gy, 1024+gx+w, gy+h))
        canvas.alpha_composite(crop,(dx,30+dy))
    return canvas
im=render("增 加 幸 运 忘 记 密 码")
im.save("phrase_test.png")
print("saved",im.size)
