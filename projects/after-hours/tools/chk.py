import struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
for off in (4349677, 4349692):
    f.seek(off); b=f.read(40); print(hex(off), b)
# recompute strg table and lookup strings near those offsets
base=4244400
f.seek(base); ln=struct.unpack('<I',f.read(8)[4:])[0]
cnt=struct.unpack('<I',f.read(4))[0]
offs=struct.unpack(f'<{cnt}I', f.read(4*cnt))
print("strg span:", min(offs), max(offs), "chunk end", base+8+ln)
def get(i):
    f.seek(offs[i]); l=struct.unpack('<I',f.read(4))[0]; return f.read(l).decode('utf-8','replace')
vals=[get(i) for i in range(cnt)]
for v in vals:
    if v.strip() in ('Arial','Verdana','Calibri','Arial Narrow','Courier New','Trebuchet MS','Tahoma','Georgia','Times New Roman'):
        print("font-ish string:", repr(v))
print("--- strings containing 'rial' or 'font' ---")
for v in vals:
    if 'rial' in v and len(v)<40: print(repr(v))
