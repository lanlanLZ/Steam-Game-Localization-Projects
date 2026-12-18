import struct, zlib, sys, os, re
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
data = unpack(os.path.join(g, "4781bad4b7d3a395"))
print("len", len(data))
idx = [m.start() for m in re.finditer(b'UIFontByResolution', data)]
print("calls", len(idx))
for i in idx[:4]:
    print("---")
    print(data[max(0,i-500):i+300].decode('latin1', 'replace'))
