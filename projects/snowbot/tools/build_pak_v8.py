import struct, hashlib, sys

ZH = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\out\zh-Hans\Game.locres"
OUT = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\zzz_Chinese_P.pak"
layout = sys.argv[1] if len(sys.argv) > 1 else 'B'
ver = int(sys.argv[2]) if len(sys.argv) > 2 else 8

data = open(ZH, 'rb').read()

def fstr(s):
    b = s.encode('utf-8') + b'\x00'
    return struct.pack('<i', len(b)) + b

files = [
    "SnowBot/Content/Localization/Game/en/Game.locres",
    "SnowBot/Content/Localization/Game/ru/Game.locres",
]

methods = b''
for i in range(5):
    name = b'None' if i == 0 else b''
    methods += name.ljust(32, b'\x00')

head_prefix = struct.pack('<I', 0x5A6F12E1) + struct.pack('<i', ver)
enc = struct.pack('<B', 0)
guid = b'\x00' * 16
header_size = 4 + 4 + 1 + 16 + (8 + 8 + 20) + len(methods)

offset = header_size
entries = []
for name in files:
    entries.append((name, offset))
    offset += len(data)

index = fstr("../../../") + struct.pack('<i', len(entries))
for name, off in entries:
    index += fstr(name)
    index += struct.pack('<qqq', off, len(data), len(data))
    index += struct.pack('<I', 0)
    index += hashlib.sha1(data).digest()
    index += struct.pack('<i', 0)
    index += struct.pack('<B', 0)
    index += struct.pack('<I', 0)

index_offset = offset
index_size = len(index)
index_hash = hashlib.sha1(index).digest()

out = bytearray()
out += head_prefix + enc + guid
if layout == 'A':
    out += methods + struct.pack('<q', index_offset) + struct.pack('<q', index_size) + index_hash
else:
    out += struct.pack('<q', index_offset) + struct.pack('<q', index_size) + index_hash + methods
for _ in files:
    out += data
out += index
open(OUT, 'wb').write(bytes(out))
print('written', OUT, len(out), 'layout', layout, 'ver', ver, 'header', header_size)
