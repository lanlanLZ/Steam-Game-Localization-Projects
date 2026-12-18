import struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
base = 4244400
f = open(p,'rb')
f.seek(base); ln=struct.unpack('<I',f.read(8)[4:])[0]
cnt=struct.unpack('<I',f.read(4))[0]
offs=struct.unpack(f'<{cnt}I', f.read(4*cnt))
def get(i):
    f.seek(offs[i]); l=struct.unpack('<I',f.read(4))[0]
    return f.read(l).decode('utf-8','replace')
import statistics
lens=[]; nonascii=[]; longs=[]
for i in range(cnt):
    s=get(i); lens.append(len(s))
    if any(ord(c)>127 for c in s): nonascii.append(i)
    if len(s)>=50: longs.append((i,s))
print("count",cnt,"nonascii",len(nonascii),"max",max(lens),"sum",sum(lens),"long>=50",len(longs))
print("nonascii idx:",nonascii[:20])
for i,s in longs[:20]: print(f"[{i}] {s[:200]!r}")
print("--- 3000-3036 ---")
for i in range(3000,cnt): print(f"[{i}] {get(i)!r}")
