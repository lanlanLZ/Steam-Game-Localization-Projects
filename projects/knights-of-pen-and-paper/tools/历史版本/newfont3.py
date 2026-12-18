import UnityPy,struct
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"
env=UnityPy.load(p)
def parse(raw, pptr=12):
    o=pptr
    go=struct.unpack_from('<iq' if pptr==12 else '<ii',raw,0)
    o=pptr+1
    o=(o+3)//4*4
    sc=struct.unpack_from('<iq' if pptr==12 else '<ii',raw,o); o+=pptr
    nl=struct.unpack_from('<i',raw,o)[0]; o+=4
    name=raw[o:o+nl].decode('utf8','replace'); o+=nl; o=(o+3)//4*4
    def pp():
        nonlocal o
        v=struct.unpack_from('<iq' if pptr==12 else '<ii',raw,o); o+=pptr; return v
    mat=pp(); uv=struct.unpack_from('<4f',raw,o); o+=16
    gc=struct.unpack_from('<i',raw,o)[0]; o+=4
    size,base,w,h=struct.unpack_from('<4i',raw,o); o+=16
    sl=struct.unpack_from('<i',raw,o)[0]; o+=4
    sname=raw[o:o+sl].decode('utf8','replace'); o+=sl; o=(o+3)//4*4
    cnt=struct.unpack_from('<i',raw,o)[0]; o+=4
    gl=[]
    for i in range(cnt):
        v=struct.unpack_from('<8i',raw,o); o+=32; gl.append(v)
    sp=struct.unpack_from('<2i',raw,o); o+=8
    at=pp(); rep=pp()
    print("name",name,"mat",mat,"uv",uv,"glyphs",gc,"size",size,"base",base,"w",w,"h",h,"sprite",sname,"saved",cnt,"spacing",sp,"atlas",at,"rep",rep,"consumed",o,"of",len(raw))
    return gl
for o in env.objects:
    if o.path_id in (1192,1193):
        print("==",o.path_id)
        gl=parse(o.get_raw_data())
        # print ascii subset
        for v in gl[:12]: print(v, chr(v[0]) if 32<=v[0]<127 else '')
        ys=[v[2] for v in gl]; xs=[v[1] for v in gl]
        print("x range",min(xs),max(xs),"y range",min(ys),max(ys),"maxh",max(v[4] for v in gl))
