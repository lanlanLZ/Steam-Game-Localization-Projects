from PIL import Image
import numpy as np
img=Image.open("old_interface_exact.png").convert('RGBA')
a=np.asarray(img).astype(np.int16)
h,w,_=a.shape
print("size",w,h)
# ink = pixels that are not near-white opaque and not fully transparent
rgb=a[:,:,:3]; al=a[:,:,3]
nonwhite=((rgb<250).any(axis=2))
print("alpha unique sample", np.unique(al)[:10], np.unique(al)[-10:])
colink=nonwhite.sum(axis=0)
rowink=nonwhite.sum(axis=1)
# find columns with high ink density (glyph grid)
th=h*0.05
runs=[]
inr=False
for x in range(w):
    if colink[x]>th and not inr: st=x; inr=True
    elif colink[x]<=th and inr: runs.append((st,x)); inr=False
if inr: runs.append((st,w))
print("ink col runs >5%:",runs[:20], "count",len(runs))
print("row ink peaks", [(y,int(rowink[y])) for y in range(0,h,256)])
