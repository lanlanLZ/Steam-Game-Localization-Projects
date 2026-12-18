import os, struct, UnityPy
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
env=UnityPy.load(os.path.join(base,'level2'))
sf=env.file
n=0
for obj in sf.objects.values():
    raw=obj.get_raw_data()
    if len(raw)<80: continue
    fid,pid=struct.unpack_from('<iq',raw,16)
    if (fid,pid)!=(1,401): continue
    off=32
    mat=struct.unpack_from('<iq',raw,off); off+=12
    off+=16  # color
    off+=8   # pivot, depth
    ff,fp=struct.unpack_from('<iq',raw,off); off+=12
    ln=struct.unpack_from('<i',raw,off)[0]; off+=4
    txt=''
    if 0<ln<400: txt=raw[off:off+ln].decode('utf8','replace')
    n+=1
    if n<=25: print(obj.path_id,"mat",mat,"font",(ff,fp),"len",ln,repr(txt[:50]))
print("total labels",n)
