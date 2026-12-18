import struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
base = 4244400
with open(p,'rb') as f:
    f.seek(base); hdr=f.read(8)
    ln=struct.unpack('<I',hdr[4:])[0]
    cnt=struct.unpack('<I',f.read(4))[0]
    offs=struct.unpack(f'<{cnt}I', f.read(4*cnt))
    blob=f.read(ln-4-4*cnt)
print("len",ln,"cnt",cnt,"blob",len(blob))
print("offs head:",offs[:10])
print("blob head:",blob[:120])
import collections
c=collections.Counter(offs)
print("most common offsets:",c.most_common(5))
print("min/max off:",min(offs),max(offs))
