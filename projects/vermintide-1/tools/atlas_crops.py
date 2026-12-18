import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image
p = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\ali213.d02"
im = Image.open(p).convert("RGBA")
out = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas"
# region low density (rows 16-24, cols 48-95) => x 1728..3420, y 576..864
im.crop((1728, 560, 3456, 900)).save(out + r"\region_lowdensity.png")
# ascii block near preview x~700,y~285 => real 3500,1425
im.crop((3300, 1300, 4600, 1600)).save(out + r"\region_ascii.png")
# first cells at 4x
c = im.crop((0, 0, 36*10, 36*2)).resize((36*10*4, 36*2*4), Image.NEAREST)
c.save(out + r"\first_cells_4x.png")
print("ok")
