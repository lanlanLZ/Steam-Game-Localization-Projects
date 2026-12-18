import struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
# STRG helper
sbase=4244400
f.seek(sbase); sl=struct.unpack('<I',f.read(8)[4:])[0]
sc=struct.unpack('<I',f.read(4))[0]
soffs=struct.unpack(f'<{sc}I', f.read(4*sc))
def sstr(off):
    f.seek(off); l=struct.unpack('<I',f.read(4))[0]
    if l>2000 or off+4+l> sbase+8+sl: return None
    return f.read(l).decode('utf-8','replace')
base=3840464
f.seek(base); rl=struct.unpack('<I',f.read(8)[4:])[0]
rc=struct.unpack('<I',f.read(4))[0]
print("ROOM len",rl,"count",rc)
ptrs=struct.unpack(f'<{rc}I', f.read(4*rc))
for pp in ptrs[:40]:
    f.seek(pp); namep=struct.unpack('<I',f.read(4))[0]
    cap=struct.unpack('<I',f.read(4))[0]
    w=struct.unpack('<I',f.read(4))[0]; h=struct.unpack('<I',f.read(4))[0]
    print(hex(pp), "name:", sstr(namep), "caption:", sstr(cap), "size:", w, h)
# non-ascii strings
f.seek(sbase); f.read(8+4+4*sc)
for i,o in enumerate(soffs):
    s=sstr(o)
    if s and any(ord(c)>127 for c in s): print("nonascii",i,repr(s)[:120])
