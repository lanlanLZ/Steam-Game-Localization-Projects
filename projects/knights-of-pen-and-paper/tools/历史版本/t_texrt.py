import UnityPy
from UnityPy.export.Texture2DConverter import image_to_texture2d
from PIL import Image
p=r"__WORKSPACE__\build\new\knightspp_Data\resources.assets"
env=UnityPy.load(p); sf=env.file
o=sf.objects[70]
raw=o.get_raw_data()
t=o.read_typetree()
sd=t['m_StreamData']; print(sd)
resS_path=r"__WORKSPACE__\build\new\knightspp_Data\resources.assets.resS"
d=open(resS_path,'rb').read()
blob=d[sd['offset']:sd['offset']+sd['size']]
print("blob len",len(blob),"expected",1024*1024*4)
img=o.read()
print("img", img.image.size if hasattr(img,'image') else type(img))
im=img.image
print("mode",im.mode,"size",im.size)
enc,_=image_to_texture2d(im,4,flip=True)
print("enc len",len(enc),"eq blob",enc==blob)
enc2,_=image_to_texture2d(im,4,flip=False)
print("noflip eq",enc2==blob)
