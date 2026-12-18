import struct, UnityPy, os
def parse_glyphs(raw, off0):
    n=struct.unpack_from('<i',raw,off0)[0]
    gs=[]
    o=off0+4
    for i in range(n):
        v=struct.unpack_from('<8i',raw,o); o+=32; gs.append(v)
    return gs,o
# old
old=open(r"__WORKSPACE__\old_uifont_raw.bin",'rb').read()
og,oend=parse_glyphs(old,84)
base=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets"
env=UnityPy.load(base); sf=env.file
raw=sf.objects[1192].get_raw_data()
print("len",len(raw))
print("size/base/w/h:", struct.unpack_from('<4i',raw,64))
ng,nend=parse_glyphs(raw,88)
print("end",nend,"len",len(raw))
def show(tag,gl):
    d={g[0]:g for g in gl}
    for ch in "Aag1.的":
        c=ord(ch)
        print(tag,ch,d.get(c))
show("OLD",og); show("NEW",ng)
print("old maxh",max(g[4] for g in og),"new maxh",max(g[4] for g in ng))
print("new advances sample",sorted(set(g[7] for g in ng))[:10])
print("old advances sample",sorted(set(g[7] for g in og))[:10])
