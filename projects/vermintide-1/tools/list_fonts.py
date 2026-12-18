import struct, sys, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(__file__))
from bundle_tool import read_bundle

def murmur64a(data: bytes, seed=0):
    m = 0xc6a4a7935bd1e995; r = 47; mask = (1 << 64) - 1
    h = (seed ^ (len(data) * m)) & mask
    n = len(data) // 8
    for i in range(n):
        k = struct.unpack_from('<Q', data, i * 8)[0]
        k = (k * m) & mask; k ^= k >> r; k = (k * m) & mask
        h ^= k; h = (h * m) & mask
    tail = data[n * 8:]
    if tail:
        for i, b in enumerate(tail): h ^= b << (8 * i)
        h = (h * m) & mask
    h ^= h >> r; h = (h * m) & mask; h ^= h >> r
    return h

FONT = struct.pack('<Q', murmur64a(b'font'))
g = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"

def analyse(name):
    data, _ = read_bundle(os.path.join(g, name))
    print(f"\n=== {name}  ({len(data)} bytes)")
    i = 0
    found = []
    while True:
        j = data.find(FONT, i)
        if j < 0: break
        name_hash = struct.unpack_from('<Q', data, j + 8)[0]
        found.append((j, name_hash))
        i = j + 1
    print("font id occurrences:", len(found))
    for off, nh in found:
        info = {"off": off, "name_hash": f"{nh:016x}"}
        # payload header follows: version u32 == 1
        v = struct.unpack_from('<I', data, off + 16)[0] if off + 20 <= len(data) else None
        info["version"] = v
        if v == 1:
            size = struct.unpack_from('<Q', data, off + 24)[0]
            floats = struct.unpack_from('<5f', data, off + 32)
            count = struct.unpack_from('<I', data, off + 52)[0]
            info.update(size=size, floats=[round(f, 1) for f in floats], count=count)
            # try glyph table at off+56
            cps = []
            ok = True
            for k in range(min(count, 400)):
                off2 = off + 56 + k * 32
                if off2 + 32 > len(data): ok = False; break
                cp = struct.unpack_from('<I', data, off2 + 4)[0]
                cps.append(cp)
            info["cp_ok"] = all(cps[i] < cps[i+1] for i in range(len(cps)-1)) if len(cps) > 1 else False
            info["cp_first"] = cps[:4]
            info["cp_last"] = cps[-2:]
        print("  ", info)

for n in ["33c9b8d393acaf70", "ab6453ed0d177bce", "ec181385e7000cf1"]:
    analyse(n)
