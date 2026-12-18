import UnityPy,struct
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"
env=UnityPy.load(p)
objs={o.path_id:o for o in env.objects}
def parse_atlas(raw):
    off=0
    go=(struct.unpack_from('<i',raw,0)[0],struct.unpack_from('<q',raw,4)[0]); off=12
    off+=4
    sc=(struct.unpack_from('<i',raw,16)[0],struct.unpack_from('<q',raw,20)[0]); off=28
    nl=struct.unpack_from('<i',raw,off)[0]; off+=4
    nm=raw[off:off+nl]; off=(off+nl+3)&~3
    mat=(struct.unpack_from('<i',raw,off)[0],struct.unpack_from('<q',raw,off+4)[0]); off+=12
    cnt=struct.unpack_from('<i',raw,off)[0]; off+=4
    sp=[]
    for i in range(cnt):
        sl=struct.unpack_from('<i',raw,off)[0]; off+=4
        name=raw[off:off+sl].decode('utf8','replace'); off=(off+sl+3)&~3
        outer=struct.unpack_from('<4f',raw,off); off+=16
        inner=struct.unpack_from('<4f',raw,off); off+=16
        pad=struct.unpack_from('<4f',raw,off); off+=16
        sp.append((name,outer,inner,pad))
    coords=struct.unpack_from('<i',raw,off)[0]; off+=4
    pix=struct.unpack_from('<f',raw,off)[0]; off+=4
    rep=(struct.unpack_from('<i',raw,off)[0],struct.unpack_from('<q',raw,off+4)[0]); off+=12
    return dict(name=nm,mat=mat,sprites=sp,coords=coords,pix=pix,repl=rep,tail=len(raw)-off)
for pid in (1190,1191):
    d=parse_atlas(objs[pid].get_raw_data())
    d2={s[0]:s for s in d['sprites']}
    print(pid,"mat",d['mat'],"n",len(d['sprites']),"coords",d['coords'],"pix",d['pix'],"tail",d['tail'])
    for k in ("Munro","munroStroke"):
        print("   ",k,d2.get(k))
    print("   first",[s[0] for s in d['sprites']][:6])
# material 2
for pid in (2,):
    o=objs.get(pid)
    print("obj",pid,o.type.name if o else None)
