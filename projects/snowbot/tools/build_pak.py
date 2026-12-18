import struct, hashlib, os

ZH = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\out\zh-Hans\Game.locres"
OUT = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\zzz_Chinese_P.pak"

data = open(ZH, 'rb').read()

def fstr(s):
    b = s.encode('utf-8') + b'\x00'
    return struct.pack('<i', len(b)) + b

files = [
    "SnowBot/Content/Localization/Game/en/Game.locres",
    "SnowBot/Content/Localization/Game/ru/Game.locres",
]

VER = 3
header_size = 4 + 4 + 8 + 8 + 20  # 44

# layout: header, then file data blocks sequentially
offset = header_size
entries = []
blobs = []
for name in files:
    entries.append((name, offset, len(data)))
    blobs.append(data)
    offset += len(data)

index = fstr("../../../")
index += struct.pack('<i', len(entries))
for (name, off, size) in entries:
    index += fstr(name)
    index += struct.pack('<qqq', off, size, size)      # offset, size, uncompressed
    index += struct.pack('<I', 0)                      # compression method
    index += hashlib.sha1(data).digest()               # 20-byte hash
    index += struct.pack('<i', 0)                      # compression blocks count
    index += struct.pack('<B', 0)                      # flags (v3+)
    index += struct.pack('<I', 0)                      # compression block size

index_offset = offset
index_size = len(index)
index_hash = hashlib.sha1(index).digest()

out = bytearray()
out += struct.pack('<I', 0x5A6F12E1)
out += struct.pack('<i', VER)
out += struct.pack('<q', index_offset)
out += struct.pack('<q', index_size)
out += index_hash
for b in blobs:
    out += b
out += index

open(OUT, 'wb').write(bytes(out))
print('written', OUT, len(out), 'index', index_offset, index_size)
