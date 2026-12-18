"""Round-trip probe: decode each page's DXT5 alpha, re-encode with our encoder, write back.
If the game runs with normal subtitles, our DXT5 encoder output is acceptable to the engine."""
import sys, os, struct
sys.path.insert(0, r'__PROJECT_ROOT__')
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\lzokay_pkg')
from ue3pkg2 import Pkg
from dxt5 import dxt5_encode, dxt5_decode_alpha
import lzokay

BASE = r'__PROJECT_ROOT__'
TAG = 0x9E2A83C1
BLOCK = 0x20000
SRC = os.path.join(BASE, '_backup_poc', 'Startup_LOC_INT.upk')
TARGET = [int(x) for x in os.environ.get('PAGES', '247,248,249,250').split(',')]
OUT = os.path.join(BASE, 'work', 'Startup_LOC_INT_rt%s.upk' % ('+'.join(str(t) for t in TARGET)))

p = Pkg(SRC)
logical = bytearray(p.logical)

DIMS = {247: (256, 128), 248: (256, 256), 249: (256, 256), 250: (256, 128)}
pages = {}
import os as _os
TARGET = [int(x) for x in _os.environ.get('PAGES', '247,248,249,250').split(',')]
for idx in TARGET:
    e = p.exports[idx]
    w, h = DIMS[idx]
    start = p.lo(e['ser_off']) + 305
    assert e['ser_size'] == 305 + w * h + 56, (idx, e['ser_size'])
    n = w * h
    orig = bytes(logical[start:start + n])
    alpha = dxt5_decode_alpha(orig, w, h)
    new = dxt5_encode(alpha, w, h)
    pages[idx] = (w, h, orig, new)
    diff = sum(1 for a, b in zip(orig, new) if a != b)
    print(f'page {idx} {w}x{h} bytes={n} diff={diff} ({100*diff/n:.1f}%)')
    logical[start:start + n] = new

prefix = bytearray(p.data[:953])
chunk_table_off = p.data.find(struct.pack('<iiii', *p.chunks[0]), 0, 4096)
body = bytearray()
cursor = 953
new_chunks = []
base = p.base
for (uo, us, co, cs) in p.chunks:
    data = bytes(logical[uo - base: uo - base + us])
    blocks = [data[j:j + BLOCK] for j in range(0, len(data), BLOCK)]
    comp = []
    for b in blocks:
        try:
            c = lzokay.compress(b)
        except Exception:
            c = b
        if len(c) >= len(b) or not b:
            c = b
        comp.append(c)
    hdr = bytearray(struct.pack('<IIII', TAG, BLOCK, sum(len(c) for c in comp), sum(len(b) for b in blocks)))
    for c, b in zip(comp, blocks):
        hdr += struct.pack('<II', len(c), len(b))
    co_new = cursor
    cs_new = len(hdr) + sum(len(c) for c in comp)
    new_chunks.append((uo, us, co_new, cs_new))
    body += hdr
    for c in comp:
        body += c
    cursor = co_new + cs_new
for k, (uo, us, co, cs) in enumerate(new_chunks):
    struct.pack_into('<iiii', prefix, chunk_table_off + 16 * k, uo, us, co, cs)
with open(OUT, 'wb') as f:
    f.write(prefix)
    f.write(body)
print('wrote', OUT, os.path.getsize(OUT))
q = Pkg(OUT)
print('verify', q.summary_line())
print('logical diff bytes:', sum(1 for a, b in zip(q.logical, p.logical) if a != b))
