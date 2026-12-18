# -*- coding: utf-8 -*-
import struct, hashlib, os, sys

SRC = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\out\zh-Hans\Game.locres"
TARGET = "SnowBot/Content/Localization/Game/en/Game.locres"
SENTINEL = {17: "AZURE TEST OK", 14: "AZURE BRIGHT"}

ver = int(sys.argv[1]) if len(sys.argv) > 1 else 8
OUT = sys.argv[2] if len(sys.argv) > 2 else r"__LOCAL_PATH__"

d = bytearray(open(SRC, 'rb').read())
ST = 0x2C65

def rd(p):
    n = struct.unpack_from('<i', d, p)[0]; p += 4
    if n > 0:
        s = d[p:p+n].decode('utf-8', 'replace').rstrip('\x00'); p += n
    elif n < 0:
        s = d[p:p+(-n)*2].decode('utf-16-le', 'replace').rstrip('\x00'); p += (-n)*2
    else:
        s = ''
    return s, p

def wstr(s):
    if all(ord(c) < 0x80 for c in s):
        b = s.encode('ascii') + b'\x00'
        return struct.pack('<i', len(b)) + b
    b = (s + '\x00').encode('utf-16-le')
    return struct.pack('<i', -(len(s) + 1)) + b

p = ST
count = struct.unpack_from('<i', d, p)[0]; p += 4
table = []
for _ in range(count):
    s, p = rd(p)
    x = struct.unpack_from('<i', d, p)[0]; p += 4
    table.append([s, x])

out = bytearray(d[:ST])
out += struct.pack('<i', count)
for i, (s, x) in enumerate(table):
    out += wstr(SENTINEL.get(i, s))
    out += struct.pack('<i', x)
locres = bytes(out)

def fstr(s):
    b = s.encode('utf-8') + b'\x00'
    return struct.pack('<i', len(b)) + b

index = fstr("../../../")
index += struct.pack('<i', 1)
index += fstr(TARGET)
index += struct.pack('<qqqI', 0, len(locres), len(locres), 0)
index += hashlib.sha1(locres).digest()
index += struct.pack('<B', 0)
index += struct.pack('<I', 0)

index_offset = len(locres)
methods = b''
if ver >= 8:
    for i in range(5):
        name = b'None' if i == 0 else b''
        methods += name.ljust(32, b'\x00')

footer = struct.pack('<Iiqq', 0x5A6F12E1, ver, index_offset, len(index)) + hashlib.sha1(index).digest() + methods

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'wb').write(locres + index + footer)
print('version', ver, 'written', OUT, os.path.getsize(OUT), 'footer', len(footer))
