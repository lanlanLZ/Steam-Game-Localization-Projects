import struct
d = open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin",'rb').read()
start = 0x1e98
offs = []
pos = start
while pos < len(d) and len(offs) < 6:
    end = d.find(b'\x00', pos)
    offs.append(pos-start); pos = end+1
print("rel offsets", offs)
pat = b''.join(struct.pack('<I', o) for o in offs[1:5])
idx = d.find(pat)
print("pattern found at", hex(idx) if idx>=0 else None)
if idx>=0:
    print("index start candidates:", hex(idx - 4))
    print(d[idx-16:idx+40].hex(' '))
    # check stride 4 and 8 around
    for stride in (4,8,12):
        p = idx - 4*stride
        vals = [struct.unpack_from('<I', d, p+i*stride)[0] for i in range(6)]
        print("stride", stride, "at", hex(p), vals[:6])
