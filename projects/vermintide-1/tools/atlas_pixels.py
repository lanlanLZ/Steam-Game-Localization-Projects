import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image
p = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\ali213.d02"
im = Image.open(p).convert("RGBA")
a = np.array(im)
out = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas"
def cell(r,c):
    return a[r*36+1:(r+1)*36, c*36+1:(c+1)*36]
for (r,c) in [(1,1),(5,5),(60,60)]:
    x = cell(r,c)
    print(f"cell({r},{c}) alpha mean={x[...,3].mean():.1f} rgb means={[round(float(x[...,i].mean()),1) for i in range(3)]}")
    print("   alpha>200 count", int((x[...,3]>200).sum()), "alpha<50", int((x[...,3]<50).sum()))
# composite crops
for name,(box) in {"cell_1_1_8x": (36,36,72,72), "ascii_on_black": (3400,1330,4000,1480)}.items():
    if name.startswith("cell"):
        cr = im.crop((36*1+1, 36*1+1, 36*2, 36*2))
        bg = Image.new("RGBA", cr.size, (0,0,0,255))
        Image.alpha_composite(bg, cr).convert("RGB").resize((cr.width*8, cr.height*8), Image.NEAREST).save(out+f"\\{name}.png")
    else:
        cr = im.crop(box)
        bg = Image.new("RGBA", cr.size, (0,0,0,255))
        Image.alpha_composite(bg, cr).convert("RGB").save(out+f"\\{name}.png")
print("saved")
