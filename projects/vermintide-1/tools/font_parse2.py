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
start = 0x420
recs = []
for k in range(193):
    off = start + k*32
    a = struct.unpack_from('<f', d, off)[0]
    cp = struct.unpack_from('<I', d, off+4)[0]
    rest = struct.unpack_from('<6f', d, off+8)
    recs.append((a, cp, rest))
cps = [r[1] for r in recs]
print("first 6:", [(round(a,1), cp, [round(x,1) for x in rest]) for a,cp,rest in recs[:6]])
print("cp sample:", cps[:20])
print("ascending:", all(cps[i] < cps[i+1] for i in range(len(cps)-1)))
print("cp min/max:", min(cps), max(cps), "count", len(cps))
xs = [r[2][0] for r in recs]; ys = [r[2][1] for r in recs]
ws = [r[2][2] for r in recs]; hs = [r[2][3] for r in recs]
print("x", min(xs), max(xs), "y", min(ys), max(ys), "w", min(ws), max(ws), "h", min(hs), max(hs))
print("end:", hex(start+193*32), d[start+193*32:start+193*32+16].hex(' '))
