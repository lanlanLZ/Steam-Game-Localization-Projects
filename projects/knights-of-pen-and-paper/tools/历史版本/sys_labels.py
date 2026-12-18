import struct, UnityPy
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\level2"
env=UnityPy.load(p)
sf=env.file if hasattr(env,'file') and env.file else next(iter(env.files.values()))
def rstr(b,o):
    n=struct.unpack_from('<i',b,o)[0]; o+=4
    s=b[o:o+n].decode('utf8','replace'); o=(o+n+3)&~3
    return s,o
labels={}
locs=[]
for pid,o in sf.objects.items():
    if o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data()
    if len(raw)<40: continue
    fid,scr=struct.unpack_from('<iq',raw,16)
    if scr==401:
        mat=struct.unpack_from('<iq',raw,32)
        font=struct.unpack_from('<iq',raw,56)
        txt,_=rstr(raw,68)
        labels[pid]=(mat,font,txt)
    elif scr==378:
        k,off=rstr(raw,32)
        sh,off=rstr(raw,off)
        locs.append((pid,k,sh))
for pid,k,sh in locs:
    if not k.startswith('System') and not k.startswith('Menu_Settings'): continue
    cand=[(lp,labels[lp]) for lp in labels if lp>pid-6 and lp<pid+6]
    print(k, sh, "| nearby labels:", cand[:3])
