import struct, sys, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def unpack(path):
    d = open(path,'rb').read()
    magic, total, unk, first = struct.unpack_from('<4I', d, 0)
    out = bytearray(); pos = 16; size = first
    while True:
        if pos + size > len(d): break
        import zlib
        o = zlib.decompressobj()
        try:
            part = o.decompress(d[pos:pos+size]) + o.flush()
        except Exception:
            break
        out += part; pos += size
        if pos + 4 > len(d): break
        size = struct.unpack_from('<I', d, pos)[0]; pos += 4
        if size == 0 or size > len(d): break
    return bytes(out[:total])

g = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
data = unpack(os.path.join(g, "ab0abf5ac607baf5"))
print("len", len(data))
i = 0
# find first nonzero after 0x44
while i < len(data) and data[i] == 0: i += 1
print("first nonzero at", hex(i))
start = max(0, i-32)
for off in range(start, min(start+256, len(data)), 16):
    print(f"  {off:06x}: {data[off:off+16].hex(' ')}")
print("...")
# dump around 0x200-0x400
for off in range(0x100, 0x300, 16):
    print(f"  {off:06x}: {data[off:off+16].hex(' ')}")
