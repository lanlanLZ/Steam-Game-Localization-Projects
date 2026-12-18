import struct, re

d = open(r"__LOCAL_PATH__", "rb").read()
ST = 11365
hexre = re.compile(r'^[0-9A-F]{32}$')
out = []

def try_parse(start, step_after_key):
    pos = start
    n = 0
    while pos + 8 <= ST:
        h = struct.unpack_from("<I", d, pos)[0]
        ln = struct.unpack_from("<i", d, pos + 4)[0]
        if ln != 33:
            return n, pos, 'len!=33'
        p = pos + 8
        if p + 66 > ST:
            return n, pos, 'past'
        s = d[p:p + 64].decode('ascii', 'replace')
        if not hexre.match(s):
            return n, pos, 'notkey'
        pos = p + 66 + step_after_key
        n += 1
    return n, pos, 'end'

for start in range(0x1D, 0x60):
    for step in (0, 4, 8):
        n, end, why = try_parse(start, step)
        if n > 5:
            out.append((n, start, step, end, why))

out.sort(reverse=True)
for o in out[:10]:
    print('count=%d start=0x%X step=%d end=0x%X (%s)' % o)
print('ST = 0x%X' % ST)
