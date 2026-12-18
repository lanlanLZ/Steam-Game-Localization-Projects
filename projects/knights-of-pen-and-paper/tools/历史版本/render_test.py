import UnityPy,struct,re
from PIL import Image
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets"
env=UnityPy.load(p)
# manual TextAsset parse
tas={}
for o in env.objects:
    if o.type.name!='TextAsset': continue
    raw=o.get_raw_data()
    nl=struct.unpack_from('<i',raw,0)[0]
    name=raw[4:4+nl].decode('utf8','replace')
    off=(4+nl+3)&~3
    sl=struct.unpack_from('<i',raw,off)[0]
    script=raw[off+4:off+4+sl]
    tas[name]=script
print([k for k in tas if k.startswith('EN_')])
txt=tas.get('EN_Interface',b'').decode('utf8','replace')
print("len",len(txt))
print(txt[:600])
