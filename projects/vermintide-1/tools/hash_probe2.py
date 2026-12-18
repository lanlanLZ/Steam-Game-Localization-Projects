import struct, zlib, sys, os, re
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

def unpack(path):
    d = open(path,'rb').read()
    magic, total, unk, first = struct.unpack_from('<4I', d, 0)
    out = bytearray(); pos = 16; size = first
    while True:
        if pos + size > len(d): break
        o = zlib.decompressobj()
        try: part = o.decompress(d[pos:pos+size]) + o.flush()
        except Exception: break
        out += part; pos += size
        if pos + 4 > len(d): break
        size = struct.unpack_from('<I', d, pos)[0]; pos += 4
        if size == 0 or size > len(d): break
    return bytes(out[:total])

g = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
data = unpack(os.path.join(g, "ab0abf5ac607baf5"))
names = ["strings","resource_packages/strings","localization/game","localization/game/en",
         "font","hell_shark","gw_body_32","materials/fonts/hell_shark_font",
         "foundation/resource_packages/boot","menu","resource_packages/menu"]
for n in names:
    variants = [n, n + ".font", n + ".texture", n + ".material", n + ".strings"]
    for v in variants:
        h = murmur64a(v.encode())
        pat = struct.pack('<Q', h)
        i = data.find(pat)
        if i != -1:
            print("HIT", repr(v), hex(i), data[max(0,i-32):i+48].hex(' '))
print("done")
