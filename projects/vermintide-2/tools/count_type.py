import struct
d = open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin",'rb').read()
th = struct.pack('<Q', 0x0D972BAB10B40FD3)
pos = []
i = d.find(th)
while i >= 0 and len(pos) < 80:
    pos.append(i); i = d.find(th, i+1)
print("occurrences:", len(pos))
print("first offsets:", [hex(p) for p in pos[:20]])
print("deltas:", [pos[k+1]-pos[k] for k in range(min(10,len(pos)-1))])
for p in pos[:6]:
    print(hex(p), d[p-8:p+24].hex(' '))
