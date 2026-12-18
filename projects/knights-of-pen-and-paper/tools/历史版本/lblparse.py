import os, struct, UnityPy
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
env=UnityPy.load(os.path.join(base,'level2'))
sf=env.file
print("externals:", [(i,e.path) for i,e in enumerate(sf.externals)])
# find index of globalgamemanagers.assets
gid=[i for i,e in enumerate(sf.externals) if 'globalgamemanagers' in e.path]
print("ggm idx", gid[:3])
for obj in sf.objects.values():
    raw=obj.get_raw_data()
    if len(raw)<60: continue
    fid,pid=struct.unpack_from('<iq',raw,16)
    if pid!=401: continue
    if fid not in gid: continue
    off=32
    # mMat PPtr
    mat=struct.unpack_from('<iq',raw,off); off+=12
    col=struct.unpack_from('<4f',raw,off); off+=16
    piv=struct.unpack_from('<i',raw,off)[0]; off+=4
    dep=struct.unpack_from('<i',raw,off)[0]; off+=4
    ff, fp=struct.unpack_from('<iq',raw,off); off+=12
    ln=struct.unpack_from('<i',raw,off)[0]; off+=4
    txt=raw[off:off+ln].decode('utf8','replace') if 0<ln<300 else ''
    print(obj.path_id, "font",(ff,fp), "depth",dep, repr(txt[:60]))
