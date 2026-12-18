import struct
def parse_ta(raw):
    nl=struct.unpack_from('<i',raw,0)[0]
    name=raw[4:4+nl].decode('utf8')
    o=4+nl; o=(o+3)&~3
    sl=struct.unpack_from('<i',raw,o)[0]
    return name, raw[o+4:o+4+sl]
oldp=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
import UnityPy, os
# old TA: manual scan via known offsets? use UnityPy typetree fails; do brute force: search for name bytes
d=open(os.path.join(r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets"),'rb').read()
for nm in (b'EN_Interface', b'EN_Items'):
    i=d.find(nm)
    print(nm, i, d[i-4:i].hex())
    # name len prefix at i-4
    ln=struct.unpack_from('<i',d,i-4)[0]
    print("namelen",ln)
    o=i+ln; o=(o+3)&~3
    sl=struct.unpack_from('<i',d,o)[0]
    print("scriptlen",sl)
    sc=d[o+4:o+4+sl]
    print(sc[:400])
    print("---- bytes head", sc[:8].hex())
