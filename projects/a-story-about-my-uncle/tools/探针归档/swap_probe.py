"""Swap probe: move ORIGINAL page pixel data between page 247 and page 250 (same size).
Content is byte-for-byte from the engine's own compressor, only relocated."""
import sys, os, struct
sys.path.insert(0, r'__PROJECT_ROOT__')
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\lzokay_pkg')
from ue3pkg2 import Pkg
import lzokay

BASE = r'__PROJECT_ROOT__'
TAG = 0x9E2A83C1
BLOCK = 0x20000
SRC = os.path.join(BASE, '_backup_poc', 'Startup_LOC_INT.upk')
OUT = os.path.join(BASE, 'work', 'Startup_LOC_INT_swap247_250.upk')

p = Pkg(SRC)
logical = bytearray(p.logical)

e1, e2 = p.exports[247], p.exports[250]
n = 32768
s1, s2 = p.lo(e1['ser_off']) + 305, p.lo(e2['ser_off']) + 305
a, b = bytes(logical[s1:s1 + n]), bytes(logical[s2:s2 + n])
logical[s1:s1 + n] = b
logical[s2:s2 + n] = a
print('swapped', n, 'bytes between', s1, 'and', s2)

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
    for blk in blocks:
        try:
            c = lzokay.compress(blk)
        except Exception:
            c = blk
        if len(c) >= len(blk) or not blk:
            c = blk
        comp.append(c)
    hdr = bytearray(struct.pack('<IIII', TAG, BLOCK, sum(len(c) for c in comp), sum(len(x) for x in blocks)))
    for c, blk in zip(comp, blocks):
        hdr += struct.pack('<II', len(c), len(blk))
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
print('logical diff bytes:', sum(1 for x, y in zip(q.logical, p.logical) if x != y))
