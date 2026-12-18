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
data = unpack(os.path.join(g, "33c9b8d393acaf70"))
for off in range(0x3A0, 0x500, 16):
    print(f"  {off:04x}: {data[off:off+16].hex(' ')}")
print("--- 0x500-0x700 ---")
for off in range(0x500, 0x700, 16):
    print(f"  {off:04x}: {data[off:off+16].hex(' ')}")
