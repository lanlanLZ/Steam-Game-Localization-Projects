import struct, zlib, sys, os, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def unpack(path):
    d = open(path,'rb').read()
    magic, total, unk, first = struct.unpack_from('<4I', d, 0)
    out = bytearray(); pos = 16; size = first
    while True:
        if pos + size > len(d): break
        o = zlib.decompressobj()
        try:
            part = o.decompress(d[pos:pos+size]) + o.flush()
        except Exception:
            break
        out += part; pos += size
        if pos + 4 > len(d): break
        size = struct.unpack_from('<I', d, pos)[0]; pos += 4
        if size == 0 or size > len(d): break
    return bytes(out[:total]), magic, total

g = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
name = "ec181385e7000cf1"  # resource_packages/menu
data, magic, total = unpack(os.path.join(g,name))
print(name, "len", len(data))
print("head 160:", data[:160].hex(' '))
for kw in [b'hell_shark', b'fonts/', b'.font', b'gw_body', b'gw_fonts']:
    idx = [m.start() for m in re.finditer(re.escape(kw), data)]
    print(kw, len(idx), idx[:10])
    for i in idx[:3]:
        print("   ctx:", data[max(0,i-40):i+60])
