import zlib, struct
p=r"__STEAM_DIR__\steamapps\workshop\content\552500\1395453301\06c5e415caf85029.mod_bundle"
d=open(p,'rb').read()
magic,total,zero=struct.unpack_from("<III",d,0)
off=12; out=bytearray()
while len(out)<total:
    csz,=struct.unpack_from("<I",d,off); off+=4
    out+=zlib.decompress(d[off:off+csz]); off+=csz
out=bytes(out[:total])
print("magic",hex(magic),"total",total,"file",len(d))
print("head",out[:32].hex(' '))
for o in range(0,0x120,16):
    print('%04X %s %s'%(o,out[o:o+16].hex(' '),''.join(chr(x) if 32<=x<127 else '.' for x in out[o:o+16])))
open(r"__WORKSPACE__\vermintide2_cn\skip.bin","wb").write(out)
print("strings:")
import re
for m in re.finditer(rb"[\x20-\x7e]{6,}",out):
    print(hex(m.start()), m.group(0)[:90])
