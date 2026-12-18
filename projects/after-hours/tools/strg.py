import struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
base = 4244400
with open(p,'rb') as f:
    f.seek(base); hdr = f.read(8)
    ln = struct.unpack('<I', hdr[4:])[0]
    cnt = struct.unpack('<I', f.read(4))[0]
    offs = struct.unpack(f'<{cnt}I', f.read(4*cnt))
    blob = f.read(ln - 4 - 4*cnt)
print("chunk len", ln, "count", cnt, "blob", len(blob))
def get(i):
    o = offs[i]; e = blob.find(b'\x00', o)
    return blob[o:e].decode('utf-8','replace')
lens=[]; nonascii=0; longs=[]
for i in range(cnt):
    s=get(i); lens.append(len(s))
    if any(ord(c)>127 for c in s): nonascii+=1
    if len(s)>60: longs.append((i,s))
print("non-ascii:",nonascii,"max",max(lens),"avg",round(sum(lens)/cnt,1),"long>60:",len(longs))
for i,s in longs[:12]: print(f"  [{i}] {s[:150]!r}")
print("--- sample 0-40 ---")
for i in range(0,40): print(f"  [{i}] {get(i)!r}")
