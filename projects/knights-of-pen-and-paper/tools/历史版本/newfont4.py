import UnityPy,struct,os
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\sharedassets2.assets"
env=UnityPy.load(p)
raw=None
for o in env.objects:
    if o.type.name=='MonoBehaviour' and o.path_id==89: raw=o.get_raw_data()
print(len(raw))
off=0
go=struct.unpack_from('<iq',raw,off); off+=12
en=raw[off]; off+=4
sc=struct.unpack_from('<iq',raw,off); off+=12
nl=struct.unpack_from('<i',raw,off)[0]; off+=4
nm=raw[off:off+nl]; off=(off+nl+3)&~3
print("go",go,"en",en,"script",sc,"name",nm,"off",off)
mat=struct.unpack_from('<iq',raw,off); off+=12
uv=struct.unpack_from('<4f',raw,off); off+=16
print("mat",mat,"uv",uv)
gcount=struct.unpack_from('<i',raw,off)[0]; off+=4
print("mGlyphs count",gcount)
def glyph(off):
    vals=struct.unpack_from('<8i',raw,off)
    return vals
if gcount>0:
    for i in range(min(gcount,3)): print(" legacy glyph",glyph(off)); off+=32
msize,mbase,mw,mh=struct.unpack_from('<4i',raw,off); off+=16
sl=struct.unpack_from('<i',raw,off)[0]; off+=4
sn=raw[off:off+sl].decode('utf8','replace'); off=(off+sl+3)&~3
print("mSize",msize,"mBase",mbase,"mWidth",mw,"mHeight",mh,"sprite",repr(sn),"off",off)
cnt=struct.unpack_from('<i',raw,off)[0]; off+=4
print("mSaved count",cnt)
gl=[]
for i in range(cnt):
    v=struct.unpack_from('<8i',raw,off); off+=32
    kn=struct.unpack_from('<i',raw,off)[0]; off+=4
    for k in range(kn): off+=8
    gl.append(v)
print("after glyphs off",off,"remaining",len(raw)-off)
print("sample",[ (chr(v[0]) if 32<=v[0]<0x2fff else v[0], v[1:]) for v in gl[:6]])
spx,spy=struct.unpack_from('<2i',raw,off); off+=8
atl=struct.unpack_from('<iq',raw,off); off+=12
rep=struct.unpack_from('<iq',raw,off); off+=12
print("spacing",spx,spy,"atlas",atl,"replacement",rep,"end",off,len(raw))
