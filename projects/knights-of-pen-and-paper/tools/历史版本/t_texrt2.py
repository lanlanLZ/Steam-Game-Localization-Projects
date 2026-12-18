import UnityPy
from UnityPy.export.Texture2DConverter import image_to_texture2d
p=r"__WORKSPACE__\build\new\knightspp_Data\resources.assets"
env=UnityPy.load(p); sf=env.file
o=sf.objects[70]; t=o.read_typetree(); sd=t['m_StreamData']
d=open(p+".resS",'rb').read()
blob=d[sd['offset']:sd['offset']+sd['size']]
im=o.read().image
for flip in (True,False):
    enc,_=image_to_texture2d(im,4,flip=flip)
    print("flip",flip,"mip0 eq",enc==blob[:len(enc)])
# check mip1 start offset
mip0=1024*1024*4; mip1=512*512*4
print("mip1 eq flip", image_to_texture2d(im.resize((512,512)),4,flip=True)[0]==blob[mip0:mip0+mip1])
print("mip1 eq noflip", image_to_texture2d(im.resize((512,512)),4,flip=False)[0]==blob[mip0:mip0+mip1])
print("total size calc", sum((1024>>i)*(1024>>i)*4 for i in range(11)))
