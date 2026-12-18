import zlib, struct, re, os
base=r"__STEAM_DIR__\steamapps\common\Vermintide 2 SDK\example_mods\VCNFix\.build\OUT"
for f in ("4e6a9317aab221e1","e7852992f40eb619","f947413beea2c331"):
    p=os.path.join(base,f); d=open(p,'rb').read()
    magic,total,zero=struct.unpack_from("<III",d,0)
    off=12; out=bytearray()
    while len(out)<total:
        csz,=struct.unpack_from("<I",d,off); off+=4
        out+=zlib.decompress(d[off:off+csz]); off+=csz
    out=bytes(out[:total])
    ss=re.findall(rb"[\x20-\x7e]{6,}",out)
    print("==",f,"magic",hex(magic),"size",len(out),"strings",len(ss))
    for s in ss[:10]: print("   ",s[:70].decode("ascii","replace"))
