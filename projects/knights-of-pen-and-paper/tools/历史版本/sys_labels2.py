import struct, UnityPy, io, sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\level2"
env=UnityPy.load(p)
sf=env.file if hasattr(env,'file') and env.file else next(iter(env.files.values()))
def rstr(b,o):
    n=struct.unpack_from('<i',b,o)[0]; o+=4
    s=b[o:o+n].decode('utf8','replace'); o=(o+n+3)&~3
    return s,o
labels={}; locs=[]
for pid,o in sf.objects.items():
    if o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data()
    if len(raw)<40: continue
    gof,gop=struct.unpack_from('<iq',raw,0)
    fid,scr=struct.unpack_from('<iq',raw,16)
    key=(gof,gop)
    if scr==401:
        mat=struct.unpack_from('<iq',raw,32); font=struct.unpack_from('<iq',raw,56)
        txt,_=rstr(raw,68)
        labels[key]=(pid,mat,font,txt)
    elif scr==378:
        k,off=rstr(raw,32); sh,off=rstr(raw,off)
        locs.append((pid,key,k,sh))
out=[]
for pid,key,k,sh in locs:
    if not (k.startswith('System') or k.startswith('Menu_Settings')): continue
    L=labels.get(key)
    out.append((pid,k,sh,L))
for r in out[:40]:
    print(r[0],r[1],r[2],"| label:",r[3])
