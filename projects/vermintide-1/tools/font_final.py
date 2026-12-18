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
n = 193
recs = []
for k in range(n):
    off = start + k*32
    cp = struct.unpack_from('<I', d, off)[0]
    f = struct.unpack_from('<7f', d, off+4)
    recs.append((cp, f))
cps = [r[0] for r in recs]
print("first 10:", [(c, [round(x,1) for x in f]) for c,f in recs[:10]])
print("last 5:", [(c, [round(x,1) for x in f]) for c,f in recs[-5:]])
print("ascending:", all(cps[i] < cps[i+1] for i in range(len(cps)-1)), "min/max cp:", min(cps), max(cps))
xs = [f[0] for c,f in recs]; ys = [f[1] for c,f in recs]
print("x range", min(xs), max(xs), "y range", min(ys), max(ys))
adv = [f[6] for c,f in recs]
print("advance range", min(adv), max(adv))
print("end offset", hex(start+n*32), "next bytes:", d[start+n*32:start+n*32+32].hex(' '))
