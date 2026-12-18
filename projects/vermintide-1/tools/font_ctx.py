import struct, sys, os, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def unpack(path):
    import zlib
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
print("len", len(data))
i = data.find(b'hell_shark')
print("hell_shark at", hex(i))
lo = max(0, i-600); hi = min(len(data), i+900)
chunk = data[lo:hi]
# print as hex with ascii
for off in range(lo, hi, 16):
    row = data[off:off+16]
    asc = ''.join(chr(b) if 32 <= b < 127 else '.' for b in row)
    print(f"  {off:06x}  {row.hex(' '):<47}  {asc}")
