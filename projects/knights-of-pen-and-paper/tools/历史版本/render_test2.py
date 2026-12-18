import UnityPy,struct
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets"
env=UnityPy.load(p)
tas={}
for o in env.objects:
    if o.type.name!='TextAsset': continue
    raw=o.get_raw_data()
    nl=struct.unpack_from('<i',raw,0)[0]; name=raw[4:4+nl].decode()
    off=(4+nl+3)&~3; sl=struct.unpack_from('<i',raw,off)[0]
    tas[name]=raw[off+4:off+4+sl]
b=tas['EN_Interface']
for enc in ('gbk','gb18030','big5','utf-16le'):
    try:
        t=b.decode(enc); print(enc,"OK",repr(t[:160]))
    except Exception as e: print(enc,"fail",e)
