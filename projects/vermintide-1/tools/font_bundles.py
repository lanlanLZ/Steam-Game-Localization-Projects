import struct, zlib, os, sys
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
font_t = murmur64a(b"font")
pat = struct.pack('<Q', font_t)
files = [f for f in os.listdir(g) if not f.endswith('.stream') and os.path.isfile(os.path.join(g,f))]
hits = []
for fn in files:
    p = os.path.join(g, fn)
    try:
        with open(p,'rb') as f:
            hdr = f.read(16)
            if len(hdr) < 16: continue
            magic, total, unk, first = struct.unpack('<4I', hdr)
            if magic != 0xF0000004: continue
            blob = f.read(first)
        head = zlib.decompressobj().decompress(blob)
    except Exception:
        continue
    i = head.find(pat)
    if i != -1:
        hits.append((fn, i, head))
        print("=== bundle", fn, "font-type at", hex(i), "total", total)
        lo = max(0, i-64); hi = min(len(head), i+96)
        for off in range(lo, hi, 16):
            row = head[off:off+16]
            print(f"   {off:04x} {row.hex(' ')}")
print("font bundles:", len(hits))
