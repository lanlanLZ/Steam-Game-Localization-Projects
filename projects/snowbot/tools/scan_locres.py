import struct, sys, os

path = sys.argv[1]
with open(path, 'rb') as f:
    data = f.read()

sig = bytes([0x0E, 0x33, 0x74, 0x2E])
pos = 0
hits = []
while True:
    i = data.find(sig, pos)
    if i < 0:
        break
    hits.append(i)
    pos = i + 1

print('hits:', len(hits))
for h in hits[:40]:
    ver = data[h+4] if h+4 < len(data) else -1
    # try FString after magic: version(u8) then int32 len
    ln = struct.unpack_from('<i', data, h+5)[0] if h+9 <= len(data) else 0
    culture = ''
    if 0 < ln < 40 and h+9+ln <= len(data):
        culture = data[h+9:h+9+ln].decode('utf-8', 'replace').rstrip('\x00')
    print(f'  off={h} ver={ver} strlen={ln} culture={culture!r}')
