import struct, sys, os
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
data = unpack(os.path.join(g, "ab0abf5ac607baf5"))
print("len", len(data))
print("at 0x120:", data[0x120:0x190].hex(' '))
# try entries from 0x188
for start in (0x188, 0x18c, 0x190):
    ents = []
    p = start
    while p+8 <= len(data):
        h, o = struct.unpack_from('<II', data, p)
        if h == 0 and o == 0: break
        ents.append((h,o)); p += 8
        if len(ents) > 100000: break
    mono = all(ents[i][1] <= ents[i+1][1] for i in range(len(ents)-1))
    print(f"start {hex(start)}: {len(ents)} entries, monotonic={mono}, first={ents[:3]}, last={ents[-2:]}")
