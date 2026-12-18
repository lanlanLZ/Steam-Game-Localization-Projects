import UnityPy
from PIL import Image
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"
env=UnityPy.load(p)
o=[x for x in env.objects if x.path_id==70][0]
d=o.read()
img=d.image
print(img.size, img.mode)
img.save('new_interface_exact.png')
# crop hypotheses for Munro sprite (0,739,507,285) in 1024x1024
W,H=img.size
top = img.crop((0, H-(739+285), 507, H-739))       # bottom-left coords
bot = img.crop((0, 739, 507, 739+285))             # top-left coords
top.resize((1014,570), Image.NEAREST).save('new_munro_bottomleft.png')
bot.resize((1014,570), Image.NEAREST).save('new_munro_topleft.png')
img.crop((0,600,1024,1024)).save('new_bottom_strip.png')
