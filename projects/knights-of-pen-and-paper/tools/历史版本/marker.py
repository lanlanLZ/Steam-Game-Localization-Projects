import struct, UnityPy, io, sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
SRC=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
OUT=r"__WORKSPACE__\build\marker"
env=UnityPy.load(SRC+"\\level2"); sf=next(iter(env.files.values()))
def rstr(b,o):
    n=struct.unpack_from('<i',b,o)[0]; o+=4
    s=b[o:o+n].decode('utf8','replace'); o=(o+n+3)&~3
    return s,o
bygo={}
for pid,o in sf.objects.items():
    if o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data()
    if len(raw)<40: continue
    gp=struct.unpack_from('<iq',raw,0)[1]
    scr=struct.unpack_from('<iq',raw,16)[1]
    bygo.setdefault(gp,[]).append((pid,scr))
TARGETS={'System_Music':'MODEMUSIC','System_Title':'MODETITLE','System_Audio':'MODEAUDIO'}
hits=0
for gp,lst in bygo.items():
    for pid,scr in lst:
        if scr!=378: continue
        raw=sf.objects[pid].get_raw_data()
        key,_=rstr(raw,32)
        if key not in TARGETS: continue
        labs=[p for p,s in lst if s==401]
        print("LL",pid,key,"go",gp,"labels",labs)
        for lp in labs:
            r=sf.objects[lp].get_raw_data()
            b=TARGETS[key].encode()
            out=r[:80]+struct.pack('<i',len(b))+b
            out+=b'\0'*((4-len(out)%4)%4)
            sf.objects[lp].set_raw_data(out); hits+=1
print("patched",hits)
env.save(pack="none",out_path=OUT)
