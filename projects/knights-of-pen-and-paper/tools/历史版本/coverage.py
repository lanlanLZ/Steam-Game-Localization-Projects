import struct,json
raw=open('old_uifont_raw.bin','rb').read()
cnt=struct.unpack_from('<i',raw,80)[0]
off=84; gl={}
for i in range(cnt):
    v=struct.unpack_from('<8i',raw,off); off+=32; gl[v[0]]=v
print("glyph count",len(gl))
need=json.load(open('needed_chars.json'))
miss=[c for c in need if ord(c) not in gl]
print("needed",len(need),"missing",len(miss),miss[:50])
cjk=[c for c in need if '\u4e00'<=c<='\u9fff']
missc=[c for c in cjk if ord(c) not in gl]
print("cjk",len(cjk),"missing cjk",len(missc),missc[:30])
# glyph size stats
import statistics
h=[v[4] for v in gl.values()]; wd=[v[3] for v in gl.values()]
print("height max",max(h),"common",statistics.mode(h),"width max",max(wd))
print("index range",min(gl),max(gl))
# ASCII coverage
ascii_missing=[chr(c) for c in range(32,127) if c not in gl]
print("ascii missing",ascii_missing)
