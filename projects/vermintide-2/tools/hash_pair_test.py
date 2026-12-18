import struct
d=open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin","rb").read()
def idx(blob):
    p=blob-8; ent=[]
    while p>=0:
        h,off=struct.unpack_from("<II",d,p)
        if off>0x400000: break
        ent.append((h,off))
        if off==0: break
        p-=8
    ent.reverse(); return ent
def s_at(base,off):
    e=d.find(b"\x00",base+off)
    return d[base+off:e]
en=idx(0x1e98); zh=idx(0x5353c)
enm={h:o for h,o in en}; zhm={h:o for h,o in zh}
common=set(enm)&set(zhm)
print("en",len(en),"zh",len(zh),"common",len(common))
out=[]
for h in list(common)[:12]:
    a=s_at(0x1e98,enm[h]); b=s_at(0x5353c,zhm[h])
    out.append("EN: "+a.decode("utf-8","replace")[:80])
    out.append("ZH: "+b.decode("utf-8","replace")[:80])
    out.append("")
open(r"__WORKSPACE__\vermintide2_cn\review\hash_pair_sample.txt","w",encoding="utf-8").write("\n".join(out))
print("written")
