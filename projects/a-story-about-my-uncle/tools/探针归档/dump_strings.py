"""Scan a minidump for engine error/log strings (ASCII and UTF-16LE)."""
import re, sys, os

path = sys.argv[1]
data = open(path, 'rb').read()
print('dump size', len(data))

def strings(buf, minlen=6):
    out = []
    cur = bytearray()
    for b in buf:
        if 32 <= b < 127:
            cur.append(b)
        else:
            if len(cur) >= minlen:
                out.append(cur.decode('ascii', 'ignore'))
            cur.clear()
    if len(cur) >= minlen:
        out.append(cur.decode('ascii', 'ignore'))
    return out

keywords = re.compile(r'(?i)(error|fail|assert|fatal|warning|invalid|corrupt|mismatch|texture|font|unable|could not|cannot|crash)')

seen = set()
hits = []
# ASCII strings
for s in strings(data):
    if keywords.search(s) and s not in seen:
        seen.add(s)
        hits.append(('A', s))

# UTF-16LE strings
try:
    text = data.decode('utf-16-le', 'ignore')
    for m in re.finditer(r'[\x20-\x7e]{6,}', text):
        s = m.group(0)
        if keywords.search(s) and s not in seen:
            seen.add(s)
            hits.append(('W', s))
except Exception as e:
    print('utf16 scan failed', e)

print('hits', len(hits))
for tag, s in hits[:400]:
    print(tag, repr(s[:300]))
