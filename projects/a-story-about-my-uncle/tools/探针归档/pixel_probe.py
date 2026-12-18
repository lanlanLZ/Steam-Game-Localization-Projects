"""Minimal probe: change exactly one 16-byte DXT5 block in page 247, everything else original."""
import sys, os, struct
sys.path.insert(0, r'__PROJECT_ROOT__')
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\lzokay_pkg')
from ue3pkg2 import Pkg
import lzokay

BASE = r'__PROJECT_ROOT__'
TAG = 0x9E2A83C1
BLOCK = 0x20000
SRC = os.path.join(BASE, '_backup_poc', 'Startup_LOC_INT.upk')
OUT = os.path.join(BASE, 'work', 'Startup_LOC_INT_pixelprobe.upk')

p = Pkg(SRC)
logical = bytearray(p.logical)
e = p.exports[247]
start = p.lo(e['ser_off']) + 305          # first pixel block of PageA
new_block = bytes.fromhex('ff ff ff ff 00 00 00 00 ff ff ff ff 00 00 00 00')
old = bytes(logical[start:start + 16])
logical[start:start + 16] = new_block
print('patched block at logical', start, 'old', old.hex(), '->', new_block.hex())

# rebuild chunks exactly like build_font.py
prefix = bytearray(p.data[:953])          # header + texture allocation block, untouched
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
same = sum(1 for a, b in zip(q.logical, p.logical) if a != b)
print('bytes differing in logical:', same)
