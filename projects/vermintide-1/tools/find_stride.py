import struct, zlib, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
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
d = unpack(os.path.join(g, "33c9b8d393acaf70"))
start = 0x400
for stride in range(32, 64, 4):
    cps = []
    for k in range(20):
        off = start + k*stride
        if off+4 > len(d): break
        cps.append(struct.unpack_from('<I', d, off)[0])
    ok = sum(1 for c in cps if 1 <= c <= 300)
    inc = all(cps[i] < cps[i+1] for i in range(len(cps)-1)) if len(cps)>1 else False
    print(stride, ok, inc, cps[:12])
