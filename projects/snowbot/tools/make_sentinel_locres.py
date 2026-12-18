# -*- coding: utf-8 -*-
import struct, os, sys

SRC = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\out\zh-Hans\Game.locres"
OUT = sys.argv[1] if len(sys.argv) > 1 else r"__LOCAL_PATH__"
SENTINEL = {17: "AZURE TEST OK", 14: "AZURE BRIGHT"}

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

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'wb').write(bytes(out))
print('locres ->', OUT, len(out))
