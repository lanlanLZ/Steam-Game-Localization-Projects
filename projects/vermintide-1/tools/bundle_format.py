import struct, zlib, sys, os, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def unpack(path, verbose=False):
    d = open(path,'rb').read()
    if len(d) < 16: return None
    magic, total, unk, first = struct.unpack_from('<4I', d, 0)
    out = bytearray()
    pos = 16
    size = first
    n = 0
    while True:
        if pos + size > len(d) + 1: 
            if verbose: print("  overrun", pos, size)
            break
        o = zlib.decompressobj()
        try:
            part = o.decompress(d[pos:pos+size]) + o.flush()
        except Exception as e:
            if verbose: print("  fail at", pos, size, e)
            break
        out += part
        n += 1
        pos += size
        if pos + 4 > len(d): break
        size = struct.unpack_from('<I', d, pos)[0]
        pos += 4
        if size == 0 or size > len(d): break
    return bytes(out), magic, total, n

g = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
for name in ["ab0abf5ac607baf5", "33c9b8d393acaf70", "ec181385e7000cf1"]:
    r = unpack(os.path.join(g,name), verbose=True)
    if not r: continue
    data, magic, total, n = r
    print(f"{name}: magic={magic:#x} hdr_total={total} blocks={n} out={len(data)}")
    print("  head:", data[:48].hex(' '))
    print("  tail:", data[-96:])
