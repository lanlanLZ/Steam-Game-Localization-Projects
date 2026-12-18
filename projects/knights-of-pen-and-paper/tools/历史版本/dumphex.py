import UnityPy,struct
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.type.name!='TextAsset': continue
    raw=o.get_raw_data()
    nl=struct.unpack_from('<i',raw,0)[0]; name=raw[4:4+nl].decode()
    if not name.startswith('EN_Interface'): continue
    off=(4+nl+3)&~3; sl=struct.unpack_from('<i',raw,off)[0]
    b=raw[off+4:off+4+sl]
    print(name,len(b))
    print(b[:300])
    print(b[:300].hex(' '))
