import struct, sys, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(__file__))
from bundle_tool import read_bundle

g = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"

def plausible_ttf(d, off):
    if off + 12 > len(d):
        return False
    ver = struct.unpack_from('<I', d, off)[0]
    if ver not in (0x00010000, 0x74727565):  # 1.0 / 'true'
        return False
    n = struct.unpack_from('<H', d, off + 4)[0]
    if not (3 <= n <= 40):
        return False
    # table directory sanity
    p = off + 12
    tags = []
    for i in range(n):
        if p + 16 > len(d):
            return False
        tag = d[p:p+4]
        if not all(32 <= c < 127 for c in tag):
            return False
        tags.append(tag)
        p += 16
    return b'cmap' in tags and (b'head' in tags and b'maxp' in tags)

for name in ["eccb737d1b0361b7", "eccb737d1b0361b7.patch_001", "ec181385e7000cf1", "ab6453ed0d177bce", "33c9b8d393acaf70"]:
    d, _ = read_bundle(os.path.join(g, name))
    hits = []
    i = 0
    while True:
        j = d.find(b'\x00\x01\x00\x00', i)
        if j < 0:
            break
        i = j + 1
        if plausible_ttf(d, j):
            hits.append(j)
    print(f"{name}: {len(hits)} ttf candidates {[hex(x) for x in hits[:5]]}")
    for off in hits[:2]:
        n = struct.unpack_from('<H', d, off + 4)[0]
        print(f"   at {off:#x}: numTables={n} tags={[d[off+12+i*16:off+16+i*16].decode('latin1') for i in range(min(n,8))]}")
