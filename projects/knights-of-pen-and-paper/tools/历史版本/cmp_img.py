from PIL import Image, ImageChops
a=Image.open(r"__WORKSPACE__\font_sheet.png").convert("RGBA")
b=Image.open(r"__WORKSPACE__\check_font.png").convert("RGBA")
print(a.size,b.size)
d=ImageChops.difference(a,b)
print("bbox",d.getbbox())
