import struct, zlib, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
FONT = struct.pack('<Q', 0x9efe0a916aae7880)
g = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"

def try_unpack(path):
    raw = open(path,'rb').read()
    magic, total, unk, first = struct.unpack_from('<4I', raw, 0)
    out = bytearray(); pos = 16; size = first
    while True:
        if pos + size > len(raw): break
        try:
            part = zlib.decompressobj().decompress(raw[pos:pos+size])
        except Exception as e:
            return None, f"zlib fail at {pos}: {e}", magic, total
        out += part; pos += size
        if len(out) >= total or pos + 4 > len(raw): break
        size = struct.unpack_from('<I', raw, pos)[0]; pos += 4
        if size == 0: break
    return bytes(out[:total]), None, magic, total

for name in ["33c9b8d393acaf70.patch_029", "ec181385e7000cf1.patch_028", "ab6453ed0d177bce.patch_029"]:
    p = os.path.join(g, name)
    raw = open(p,'rb').read()
    print(f"\n=== {name} size={len(raw)}")
    print("head:", raw[:32].hex(' '))
    data, err, magic, total = try_unpack(p)
    print("magic", hex(magic), "total", total, "err", err)
    if data:
        print("decompressed", len(data), "font hits", data.count(FONT))
        # show resource ids at start
        print("first 96:", data[:96].hex(' '))
