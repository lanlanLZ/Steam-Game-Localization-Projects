from PIL import Image
import numpy as np
img=Image.open("old_interface_exact.png").convert('RGBA')
a=np.asarray(img)
al=a[:,:,3]
mask=al>16
print("ink pixels",mask.sum(), "of",mask.size)
ys,xs=np.nonzero(mask)
print("bbox x",xs.min(),xs.max(),"y",ys.min(),ys.max())
# column profile in right half
colp=mask[:,1024:].sum(axis=0)
rows=mask.sum(axis=1)
# find gaps (columns with zero ink) to identify grid cells
zero_cols=np.where(colp==0)[0]
print("zero col count right half",len(zero_cols))
# show first 40 zero col positions
print([int(v) for v in zero_cols[:40]])
zero_rows=np.where(rows==0)[0]
print("zero rows",len(zero_rows),[int(v) for v in zero_rows[:20]])
