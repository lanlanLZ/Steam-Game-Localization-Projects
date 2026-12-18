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
base = 0x3D4
print("header bytes 0x3D4-0x3FC:", d[base:0x3FC].hex(' '))
vals = struct.unpack_from('<I', d, 0x3F8)[0]
print("count candidate at 0x3F8:", vals)
for rec in (36, 40, 32, 44):
    print(f"--- record size {rec} ---")
    for k in range(5):
        off = 0x3FC + k*rec
        b = d[off:off+rec]
        ints = struct.unpack_from('<I', b, 0)[0]
        floats = struct.unpack_from('<%df' % ((rec-4)//4), b, 4)
        print(f"  {k}: char={ints} floats={[round(f,2) for f in floats]}")
