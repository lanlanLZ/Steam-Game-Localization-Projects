import struct, re
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
sbase=4244400
f.seek(sbase); sl=struct.unpack('<I',f.read(8)[4:])[0]
sc=struct.unpack('<I',f.read(4))[0]
soffs=struct.unpack(f'<{sc}I', f.read(4*sc))
lo,hi=min(soffs), sbase+8+sl
def sstr(off):
    if not (lo<=off<hi): return None
    f.seek(off); l=struct.unpack('<I',f.read(4))[0]
    if l>3000: return None
    return f.read(l).decode('utf-8','replace')
base=1808
f.seek(base); slen=struct.unpack('<I',f.read(8)[4:])[0]
scount=struct.unpack('<I',f.read(4))[0]
print("SPRT len",slen,"count",scount)
ptrs=struct.unpack(f'<{scount}I', f.read(4*scount))
names=[]
for pp in ptrs:
    f.seek(pp); namep=struct.unpack('<I',f.read(4))[0]
    w,h=struct.unpack('<II', f.read(8))
    names.append((sstr(namep),w,h))
texty=[n for n in names if n[0] and re.match(r'^s[A-Z][A-Za-z0-9_]*', n[0])]
print("sprite count", len(names), "text-like 's' sprites:", len(texty))
print([t[0] for t in texty[:40]])
small=[n for n in names if n[1] and 0<n[1]<=700 and 0<n[2]<=30]
print("small (likely labels) sprites:", len(small), small[:10])
print("no-name sprites:", sum(1 for n in names if not n[0]))
