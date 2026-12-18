import os, struct, sys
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

g = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
names = {f.lower() for f in os.listdir(g)}
cands = []
for base in ["fonts","font","gui_fonts","resource_packages/fonts","resource_packages/gui",
             "resource_packages/ui","resource_packages/menu","resource_packages/menu_assets",
             "resource_packages/menu_assets_common","resource_packages/title_screen",
             "resource_packages/strings","resource_packages/ingame","resource_packages/hud",
             "resource_packages/loading_screens","resource_packages/common_level_resources",
             "resource_packages/level_scripts","resource_packages/game_scripts",
             "foundation/resource_packages/fonts","foundation/resource_packages/gui"]:
    cands.append(base)
    cands.append(base + "/fonts")
    cands.append(base + "/fonts/gw")
for c in sorted(set(cands)):
    h = f"{murmur64a(c.encode(), 0):016x}"
    if h in names:
        sz = os.path.getsize(os.path.join(g,h))
        print("HIT", c, h, sz)
print("checked", len(set(cands)))
