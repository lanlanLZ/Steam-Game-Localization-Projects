import os,struct
import UnityPy
G=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
ggm=UnityPy.load(os.path.join(G,"globalgamemanagers.assets"))
gaf=[f for f in ggm.files.values() if f.name.endswith(".assets")][0]
ms={}
for pid,o in gaf.objects.items():
    if o.type.name=="MonoScript":
        d=o.get_raw_data(); n=struct.unpack_from("<i",d,0)[0]
        ms[pid]=d[4:4+n].decode("utf8","replace")
for fn in ["resources.assets","sharedassets1.assets","sharedassets2.assets","level2"]:
    p=os.path.join(G,fn)
    if not os.path.exists(p): continue
    env=UnityPy.load(p)
    af=[f for f in env.files.values() if os.path.basename(f.name)==fn][0]
    ext=[e.path for e in af.externals]
    print("==",fn,"externals:",ext)
    for pid,o in af.objects.items():
        if o.type.name!="MonoBehaviour": continue
        d=o.get_raw_data()
        if len(d)<32: continue
        fid,sp=struct.unpack_from("<iq",d,16)
        if ms.get(sp)!="UIFont": continue
        off=32
        mat=struct.unpack_from("<iq",d,off); off+=12
        uv=struct.unpack_from("<4f",d,off); off+=16
        # BMFont: mGlyphs array
        cnt=struct.unpack_from("<i",d,off)[0]; off+=4
        if cnt>0: off+=cnt*32
        size,base,w,h=struct.unpack_from("<4i",d,off); off+=16
        sl=struct.unpack_from("<i",d,off)[0]; off+=4
        sprite=d[off:off+sl].decode("utf8","replace"); off+=sl
        off=(off+3)&~3
        sc=struct.unpack_from("<i",d,off)[0]; off+=4
        if sc>0: off+=sc*32
        spx,spy=struct.unpack_from("<2i",d,off); off+=8
        at=struct.unpack_from("<iq",d,off); off+=12
        rep=struct.unpack_from("<iq",d,off)
        print("  UIFont pid=%d mat=%s uv=%s glyphs=%d size=%d base=%d tex=%dx%d sprite=%r saved=%d atlas=%s rep=%s"%(pid,mat,tuple(round(x,4) for x in uv),cnt,size,base,w,h,sprite,sc,at,rep))
