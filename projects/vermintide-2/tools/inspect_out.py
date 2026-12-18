import zlib, struct, re, os
p=r"__STEAM_DIR__\steamapps\common\Vermintide 2 SDK\example_mods\VCNFix\.build\OUT\209fb8c3c0a8c3a4"
d=open(p,'rb').read()
magic,total,zero=struct.unpack_from("<III",d,0); print("magic",hex(magic),"total",total)
off=12; out=bytearray()
while len(out)<total:
    csz,=struct.unpack_from("<I",d,off); off+=4
    out+=zlib.decompress(d[off:off+csz]); off+=csz
out=bytes(out[:total])
print("decompressed",len(out))
ss=re.findall(rb"[\x20-\x7e]{8,}",out)
print("strings",len(ss))
for s in ss[:15]: print(" ",s[:80].decode("ascii","replace"))
