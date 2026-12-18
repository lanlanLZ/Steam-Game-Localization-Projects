import struct, re

d = open(r"__LOCAL_PATH__", "rb").read()
ST = 11365
pos = []
i = 0x21
pat = b'\x21\x00\x00\x00'
while True:
    i = d.find(pat, i, ST)
    if i < 0:
        break
    key = d[i + 4:i + 4 + 32]
    try:
        s = key.decode('ascii')
    except Exception:
        s = ''
    if len(s) == 32 and all(c in '0123456789ABCDEF' for c in s):
        pos.append(i)
    i += 1
print('hex-key entries:', len(pos))
gaps = [pos[k+1] - pos[k] for k in range(len(pos)-1)]
from collections import Counter
print('gap histogram:', Counter(gaps).most_common(6))
print('first pos', hex(pos[0]) if pos else None, 'last', hex(pos[-1]) if pos else None)
if len(pos) > 3:
    print('bytes before first entry:', d[pos[0]-8:pos[0]].hex())
    print('bytes after first key:', d[pos[0]+4+64:pos[0]+4+64+24].hex())
