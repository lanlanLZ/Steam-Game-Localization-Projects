import UnityPy,struct
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data()
    sc=struct.unpack_from('<ii',raw,12)[1]
    if sc!=83: continue
    off=24
    mat=struct.unpack_from('<ii',raw,off); off+=8
    n=struct.unpack_from('<i',raw,off)[0]; off+=4
    sprites=[]
    ok=True
    for i in range(n):
        sl=struct.unpack_from('<i',raw,off)[0]; off+=4
        if sl<0 or sl>64: ok=False; break
        nm=raw[off:off+sl].decode('utf-8','replace'); off+=sl
        # align 4
        off=(off+3)&~3
        outer=struct.unpack_from('<4f',raw,off); off+=16
        inner=struct.unpack_from('<4f',raw,off); off+=16
        pad=struct.unpack_from('<4f',raw,off); off+=16
        sprites.append((nm,outer,inner,pad))
    print("MB",o.path_id,len(raw),"mat",mat,"count",n,"ok",ok,"end",off)
    if ok:
        md={s[0]:s for s in sprites}
        for k in ("Munro","munro"):
            if k in md: print("  MUNRO:",md[k])
        print("  first5",[s[0] for s in sprites[:5]],"last5",[s[0] for s in sprites[-5:]])
