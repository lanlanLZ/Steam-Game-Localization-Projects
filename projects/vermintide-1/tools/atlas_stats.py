import sys, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image
import numpy as np
p = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\ali213.d02"
im = Image.open(p)
print(im.mode, im.size)
im = im.convert("RGBA")
a = np.array(im)
print("shape", a.shape, "alpha min/max", a[...,3].min(), a[...,3].max())
ink = (a[...,3] > 8)
print("ink pixels", int(ink.sum()), "ratio", round(float(ink.mean()),4))
rows = ink.sum(axis=1)
cols = ink.sum(axis=0)
print("first non-empty row/col:", int(np.argmax(rows>0)), int(np.argmax(cols>0)))
print("last non-empty row/col:", len(rows)-1-int(np.argmax(rows[::-1]>0)), len(cols)-1-int(np.argmax(cols[::-1]>0)))
# blank line runs
def runs(v):
    out=[]; start=None
    for i,x in enumerate(v>0):
        if not x and start is None: start=i
        elif x and start is not None: out.append((start,i-1)); start=None
    if start is not None: out.append((start,len(v)-1))
    return out
rr = runs(rows); cr = runs(cols)
print("blank row runs (first 10):", rr[:10], "count", len(rr))
print("blank col runs (first 10):", cr[:10], "count", len(cr))
# preview
im.resize((1368, 907), Image.LANCZOS).save(r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\preview_small.png")
# top-left crop at native res
im.crop((0,0,900,600)).save(r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\crop_tl.png")
print("saved preview + crop")
