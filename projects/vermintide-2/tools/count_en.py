import struct
d = open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin",'rb').read()
start = 0x1e98
pos = start
n = 0
while pos < len(d):
    end = d.find(b'\x00', pos)
    if end < 0: break
    s = d[pos:end]
    if n < 5 or n % 500 == 0:
        print(n, hex(pos), len(s), s[:50])
    # stop if string contains control chars or is huge
    if len(s) > 2000 or any(c < 9 or (13 < c < 32) for c in s):
        print("stop at", n, hex(pos), repr(s[:80]))
        break
    n += 1
    pos = end + 1
print("total strings", n, "end", hex(pos))
idx_start = start - n*12
print("implied index start", hex(idx_start), "bytes there:", d[idx_start:idx_start+16].hex(' '))
print("u32s:", [hex(x) for x in struct.unpack_from('<4I', d, idx_start)])
