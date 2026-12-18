import struct, UnityPy, io, sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\level1"
env=UnityPy.load(p); sf=env.file if hasattr(env,'file') and env.file else next(iter(env.files.values()))
print("externals:", [e.path for e in sf.externals])
print("types:", len(sf.types))
n=0
for pid,o in sf.objects.items():
    if o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data()
    if len(raw)<90: continue
    fid,scr=struct.unpack_from('<iq',raw,16)
    if scr!=401: continue
    font=struct.unpack_from('<iq',raw,68)
    ln=struct.unpack_from('<i',raw,80)[0]
    if 0<ln<60:
        txt=raw[84:84+ln].decode('utf8','replace')
    else: txt=''
    print(pid,"font",font,"len",len(raw),"text",repr(txt))
    n+=1
    if n>25: break
