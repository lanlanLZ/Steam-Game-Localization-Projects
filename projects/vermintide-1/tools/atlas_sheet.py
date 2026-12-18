import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image, ImageDraw
p = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\ali213.d02"
im = Image.open(p).convert("RGBA")
out = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas"
# contact sheet: 10 cols x 3 rows of cells, each 35x35 on black, scaled 4x, 6px gap
cw, ch, sc, gap = 36, 36, 4, 4
sheet = Image.new("RGB", (10*(cw*sc+gap), 3*(ch*sc+gap)), (30,30,60))
d = ImageDraw.Draw(sheet)
for r in range(3):
    for c in range(10):
        cell = im.crop((c*36+1, r*36+1, c*36+36, r*36+36))
        bg = Image.new("RGBA", cell.size, (0,0,0,255))
        comp = Image.alpha_composite(bg, cell).convert("RGB").resize((cw*sc-gap, ch*sc-gap), Image.NEAREST)
        x = c*(cw*sc+gap); y = r*(ch*sc+gap)
        sheet.paste(comp, (x, y))
sheet.save(out + r"\sheet_0.png")
print("saved", sheet.size)
