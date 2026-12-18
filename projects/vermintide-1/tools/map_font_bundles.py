import struct, sys, re, os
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

font_bundles = ["33c9b8d393acaf70","627688d5f382d16a","9e13b2414b41b842","ab6453ed0d177bce",
                "ec181385e7000cf1","eccb737d1b0361b7","f9818e292d7614a9"]
log = r"__USER_HOME__\AppData\Roaming\Fatshark\Warhammer End Times Vermintide\console_logs\console-2026-10-23-11.53.42-A648A22D-D3BA-42FE-9F84-2213.log"
names = set(re.findall(r'\[PackageManager\] (?:Load|Unload|Force_load):\s+([A-Za-z0-9_/\.\-]+)', open(log, encoding='utf-8', errors='replace').read()))
print("packages in log:", len(names))
for n in sorted(names):
    h = f"{murmur64a(n.encode()):016x}"
    if h in font_bundles:
        print("FONT BUNDLE", h, "=", n, os.path.getsize(os.path.join(r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle", h)))
