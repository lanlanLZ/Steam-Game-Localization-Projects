import struct,re
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
base=4244400
f.seek(base); ln=struct.unpack('<I',f.read(8)[4:])[0]
cnt=struct.unpack('<I',f.read(4))[0]
offs=struct.unpack(f'<{cnt}I', f.read(4*cnt))
def get(i):
    f.seek(offs[i]); l=struct.unpack('<I',f.read(4))[0]; return f.read(l).decode('utf-8','replace')
allstr=[get(i) for i in range(cnt)]
for target in (4297711, 4297727):
    for i in range(cnt):
        if offs[i] <= target < offs[i]+4+len(allstr[i].encode())+1:
            print("offset",target,"inside string",i,repr(allstr[i]))
            break
pat=re.compile(r'^\d+\.\d+\.\d+\.\d+$')
vers=[s for s in allstr if pat.match(s)]
print("version-like strings:",vers[:20])
for s in allstr:
    if 'YoYo' in s or 'yyp' in s.lower() or 'After Hours' in s:
        print("HIT:",repr(s[:200]))
