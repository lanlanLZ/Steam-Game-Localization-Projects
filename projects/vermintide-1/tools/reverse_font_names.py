import struct, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def murmur64a(data: bytes, seed=0):
    m = 0xc6a4a7935bd1e995; r = 47; mask = (1<<64)-1
    h = (seed ^ (len(data) * m)) & mask
    n = len(data)//8
    for i in range(n):
        k = struct.unpack_from('<Q', data, i*8)[0]
        k = (k*m) & mask; k ^= k >> r; k = (k*m) & mask
        h ^= k; h = (h*m) & mask
    tail = data[n*8:]
    if tail:
        for i,b in enumerate(tail): h ^= b << (8*i)
        h = (h*m) & mask
    h ^= h >> r; h = (h*m) & mask; h ^= h >> r
    return h

cands = ["arial","arial_13","arial_14","arial_16","arial_18","arial_26",
 "gw_arial_16","gw_arial_32","gw_body_32","gw_body_64","gw_fonts","gw_head_32","gw_head_64",
 "hell_shark_font","hell_shark","default","font","fonts/arial","fonts/hell_shark",
 "gw_body","gw_head","arial_20","arial_22","arial_24","arial_28","arial_32"]
targets = {
 0xc7bf60d8b7105faa:"boot",
 0x067041c20c437f4f:"menu",0x0ea10543511ff792:"menu",0x230cd09f16e1d397:"menu",
 0x2b976deadb5a3de9:"menu",0x308aebe485631a90:"menu",0x5223d1cd185dd6da:"menu",
 0x6091e5f4bbd65da1:"menu",
}
for c in cands:
    h = murmur64a(c.encode())
    if h in targets:
        print("MATCH", c, targets[h], hex(h))
# print some hashes to compare by eye
for c in cands[:10]:
    print(c, f"{murmur64a(c.encode()):016x}")
