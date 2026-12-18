import struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f = open(p,'rb')
f.read(4); size = struct.unpack('<I', f.read(4))[0]
formtype = f.read(4)
name = f.read(4); ln = struct.unpack('<I', f.read(4))[0]
gen8 = f.read(ln)
print("FORM size", size, "formtype", formtype, "first chunk", name, "len", ln)
print("GEN8 first bytes:", gen8[:40].hex())
off = 16 + ln
f.seek(0,2); total = f.tell()
rows=[]
while off < total:
    f.seek(off)
    h = f.read(8)
    if len(h) < 8: break
    n,l = struct.unpack('<4sI', h)
    rows.append((n.decode('latin1'), l, off))
    off += 8 + l
for n,l,o in rows:
    print(f"{n!r:10} len={l:>11} off={o}")
