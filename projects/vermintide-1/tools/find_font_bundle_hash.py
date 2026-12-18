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
targets = {}
for n in ["hell_shark","fonts/hell_shark","font/hell_shark","hell_shark_font","gw_body_32"]:
    targets[murmur64a(n.encode())] = n
print("targets:", {v:k.to_bytes(8,'little').hex() for k,v in targets.items()})

hits = []
files = [f for f in os.listdir(g) if not f.endswith('.stream') and os.path.isfile(os.path.join(g,f))]
print("bundle files:", len(files))
for idx, fn in enumerate(files):
    p = os.path.join(g, fn)
    try:
        with open(p,'rb') as f:
            hdr = f.read(16)
            if len(hdr) < 16: continue
            magic, total, unk, first = struct.unpack('<4I', hdr)
            if magic != 0xF0000004: continue
            blob = f.read(first)
        o = zlib.decompressobj()
        head = o.decompress(blob) + o.flush()
    except Exception:
        continue
    for h, n in targets.items():
        pat = struct.pack('<Q', h)
        i = head.find(pat)
        if i != -1:
            hits.append((fn, n, i, head[max(0,i-40):i+64]))
            print("HIT", fn, n, hex(i))
print("total hits", len(hits))
