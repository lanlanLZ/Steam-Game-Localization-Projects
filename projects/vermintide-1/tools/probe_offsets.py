import sys, os, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from importlib import import_module
import struct, zlib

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
data = unpack(os.path.join(g, "ab0abf5ac607baf5"))
for off in (0x5c28, 0x67ac, 0x221a2, 0x205c8, 0x328b5, 0x229ba):
    print(f"--- {off:#x} ---")
    chunk = data[off:off+96]
    print(chunk.hex(' '))
    print(''.join(chr(b) if 32<=b<127 else '.' for b in chunk))
