import struct, UnityPy, io, sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
def rstr(b,o):
    n=struct.unpack_from('<i',b,o)[0]; o+=4
    s=b[o:o+n].decode('utf8','replace'); o=(o+n+3)&~3
    return s,o
for f in ("resources.assets","sharedassets1.assets","sharedassets2.assets"):
    env=UnityPy.load(base+"\\"+f); sf=env.file if hasattr(env,'file') and env.file else next(iter(env.files.values()))
    print("==",f,"externals",[e.path for e in sf.externals])
    for pid,o in sf.objects.items():
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        if len(raw)<100: continue
        fid,scr=struct.unpack_from('<iq',raw,16)
        if scr!=401: continue
        mat=struct.unpack_from('<iq',raw,32)
        font=struct.unpack_from('<iq',raw,68)
        txt,_=rstr(raw,80)
        print(" ",pid,"mat",mat,"font",font,"text",repr(txt))
