import os, struct, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def murmur64a(data: bytes, seed=0):
    m = 0xc6a4a7935bd1e995
    r = 47
    mask = (1<<64)-1
    h = (seed ^ (len(data) * m)) & mask
    n = len(data)//8
    for i in range(n):
        k = struct.unpack_from('<Q', data, i*8)[0]
        k = (k * m) & mask
        k ^= k >> r
        k = (k * m) & mask
        h ^= k
        h = (h * m) & mask
    tail = data[n*8:]
    if tail:
        for i, b in enumerate(tail):
            h ^= b << (8*i)
        h = (h * m) & mask
    h ^= h >> r
    h = (h * m) & mask
    h ^= h >> r
    return h

g = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
names = {f.lower() for f in os.listdir(g)}
cands = ["resource_packages/strings", "resource_packages\\strings", "strings",
         "resource_packages/menu", "foundation/resource_packages/boot",
         "resource_packages/post_localization_boot", "resource_packages/game_scripts"]
for c in cands:
    for seed in (0, 0x0, 0x1337, 0xdeadbeef):
        h = murmur64a(c.encode(), seed)
        hexs = f"{h:016x}"
        if hexs in names:
            print("HIT", c, hex(seed), hexs)
        # also try byte-swapped
        if f"{h:016x}"[::-1] in names:
            pass
print("done; sample bundle names:", sorted(names)[:5], "count", len(names))
