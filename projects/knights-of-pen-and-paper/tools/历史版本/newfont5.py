import UnityPy,struct,os
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"
env=UnityPy.load(p)
objs={o.path_id:o for o in env.objects}
def parse_font(raw):
    off=0
    go=(struct.unpack_from('<i',raw,0)[0],struct.unpack_from('<q',raw,4)[0]); off=12
    off+=4
    sc=(struct.unpack_from('<i',raw,16)[0],struct.unpack_from('<q',raw,20)[0]); off=28
    nl=struct.unpack_from('<i',raw,off)[0]; off+=4
    nm=raw[off:off+nl]; off=(off+nl+3)&~3
    mat=(struct.unpack_from('<i',raw,off)[0],struct.unpack_from('<q',raw,off+4)[0]); off+=12
    uv=struct.unpack_from('<4f',raw,off); off+=16
    gc=struct.unpack_from('<i',raw,off)[0]; off+=4
    for i in range(gc): off+=32
    msize,mbase,mw,mh=struct.unpack_from('<4i',raw,off); off+=16
    sl=struct.unpack_from('<i',raw,off)[0]; off+=4
    sn=raw[off:off+sl].decode('utf8','replace'); off=(off+sl+3)&~3
    cnt=struct.unpack_from('<i',raw,off)[0]; off+=4
    gl=[]
    for i in range(cnt):
        v=struct.unpack_from('<8i',raw,off); off+=32; gl.append(v)
    spx,spy=struct.unpack_from('<2i',raw,off); off+=8
    atl=(struct.unpack_from('<i',raw,off)[0],struct.unpack_from('<q',raw,off+4)[0]); off+=12
    rep=(struct.unpack_from('<i',raw,off)[0],struct.unpack_from('<q',raw,off+4)[0]); off+=12
    return dict(go=go,script=sc,name=nm,mat=mat,uv=uv,mSize=msize,mBase=mbase,mW=mw,mH=mh,sprite=sn,glyphs=gl,spacing=(spx,spy),atlas=atl,repl=rep,tail=len(raw)-off)
for pid in (1192,1193):
    d=parse_font(objs[pid].get_raw_data())
    g=d['glyphs']
    print(pid,d['name'],"mat",d['mat'],"uv",d['uv'],"size",d['mSize'],d['mBase'],"tex",d['mW'],d['mH'],"sprite",repr(d['sprite']),"nglyphs",len(g),"atlas",d['atlas'],"spacing",d['spacing'],"tail",d['tail'])
    print("   sample",[(chr(v[0]) if 32<=v[0]<127 else v[0], v[1:]) for v in g[:5]], "maxidx",max(v[0] for v in g))
