import struct
d = open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin",'rb').read()
blob = 0x1e98
n = 782
for stride in (4,8,12):
    start = blob - n*stride
    print("stride", stride, "start", hex(start))
    if start < 0: continue
    ok = 0; bad = 0
    for i in range(n):
        if stride == 4:
            off, = struct.unpack_from('<I', d, start+i*4)
        elif stride == 8:
            h, off = struct.unpack_from('<II', d, start+i*8)
        else:
            h, off, x = struct.unpack_from('<III', d, start+i*12)
        p = blob + off
        if 0 <= p < len(d) and d[p-1] == 0 and 32 <= d[p] < 127:
            ok += 1
        else:
            bad += 1
    print("  ok", ok, "bad", bad)
    if ok > n*0.9:
        print("  first vals:", [struct.unpack_from('<I', d, start+i*stride)[0] for i in range(5)])
        print("  bytes at start:", d[start:start+32].hex(' '))
