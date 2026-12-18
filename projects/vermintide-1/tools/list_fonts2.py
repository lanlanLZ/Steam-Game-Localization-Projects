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

def fonts_of(name):
    data, _ = read_bundle(os.path.join(g, name))
    out = []
    i = 0
    while True:
        j = data.find(FONT, i)
        if j < 0: break
        i = j + 1
        if j + 60 > len(data): continue
        ver = struct.unpack_from('<I', data, j + 16)[0]
        if ver != 1: continue
        floats = struct.unpack_from('<5f', data, j + 36)
        count = struct.unpack_from('<I', data, j + 56)[0]
        if not (0 < count < 20000): continue
        cps = [struct.unpack_from('<I', data, j + 60 + k * 32 + 4)[0] for k in range(min(count, 300))]
        ok = all(cps[k] < cps[k + 1] for k in range(len(cps) - 1))
        out.append((j, f"{struct.unpack_from('<Q', data, j+8)[0]:016x}", [round(f, 1) for f in floats], count, ok, cps[:5], cps[-2:], data))
    return out

for name in ["33c9b8d393acaf70", "ab6453ed0d177bce", "ec181385e7000cf1"]:
    print(f"\n=== {name}")
    for j, nh, fl, cnt, ok, first, last, _ in fonts_of(name):
        print(f"  off={j:#08x} name={nh} floats={fl} count={cnt} ascending={ok} first={first} last={last}")
