import struct, UnityPy, io, sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
def rstr(b,o):
    n=struct.unpack_from('<i',b,o)[0]; o+=4
    s=b[o:o+n].decode('utf8','replace'); o=(o+n+3)&~3
    return s,o
for f in ("level1","level2"):
    env=UnityPy.load(base+"\\"+f); sf=env.file if hasattr(env,'file') and env.file else next(iter(env.files.values()))
    for pid,o in sf.objects.items():
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        if len(raw)<100: continue
        fid,scr=struct.unpack_from('<iq',raw,16)
        if scr!=401: continue
        mat=struct.unpack_from('<iq',raw,32)
        if mat==(0,0): continue
        font=struct.unpack_from('<iq',raw,68)
        txt,_=rstr(raw,80)
        print(f,pid,"mat",mat,"font",font,repr(txt))
