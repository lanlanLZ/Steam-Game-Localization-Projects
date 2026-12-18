import struct, UnityPy, io, sys, os
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
GAME=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
def rstr(b,o):
    n=struct.unpack_from('<i',b,o)[0]; o+=4
    s=b[o:o+n].decode('utf8','replace'); o=(o+n+3)&~3
    return s,o
for fn in ["resources.assets","sharedassets0.assets","sharedassets1.assets","sharedassets2.assets","level0","level1","level2"]:
    p=os.path.join(GAME,fn)
    if not os.path.exists(p): continue
    env=UnityPy.load(p); sf=next(iter(env.files.values()))
    ext=[e.path for e in sf.externals] if hasattr(sf,'externals') else []
    hits=[]
    for pid,o in sf.objects.items():
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        if len(raw)<100: continue
        fid,scr=struct.unpack_from('<iq',raw,16)
        if scr!=401: continue
        mat=struct.unpack_from('<iq',raw,32)
        font=struct.unpack_from('<iq',raw,68)
        try: txt,_=rstr(raw,80)
        except: continue
        up=txt.upper()
        if any(k in up for k in ("SYSTEM","MUSIC","AUDIO","PROMO","REDEEM","LANG")):
            hits.append((pid,mat,font,txt))
    print("==",fn,"labels",sum(1 for pid,o in sf.objects.items() if o.type.name=='MonoBehaviour'),"ext",ext)
    for h in hits[:20]: print("   ",h)
