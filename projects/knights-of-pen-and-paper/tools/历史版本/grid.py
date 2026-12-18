from PIL import Image
import numpy as np
im=Image.open("old_interface_exact.png").convert("RGBA")
a=np.array(im)[:,:,3]
print(a.shape, a.dtype, a.max(), (a>128).sum())
reg=a[:,1024:2048]
rows=(reg>128).sum(axis=1)
cols=(reg>128).sum(axis=0)
# find empty row bands
empty=np.where(rows==0)[0]
print("empty rows count",len(empty))
# print first 60 integers of rows
print("rows[:80]",rows[:80].tolist())
print("rows[-80:]",rows[-80:].tolist())
print("cols[:60]",cols[:60].tolist())
print("cols[-20:]",cols[-20:].tolist())
