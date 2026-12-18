# -*- coding: utf-8 -*-
"""Minimal font-object test: change ONE float inside the subtitle font blob,
keep every export size/offset identical. Tells us whether the engine tolerates
modified font data at all."""
import os, struct, sys
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\lzokay_pkg')
sys.path.insert(0, r'__PROJECT_ROOT__')
import lzokay
from ue3pkg2 import Pkg

TAG, BLOCK = 0x9E2A83C1, 0x20000
SRC = r'_backup_poc\Startup_LOC_INT.upk'
OUT = r'work\Startup_LOC_INT_fontprobe.upk'

p = Pkg(SRC)
font_idx = 36
e = p.exports[font_idx]
start = p.lo(e['ser_off'])
blob = bytes(p.logical[start:start + e['ser_size']])
print('font', p.export_name(e), 'size', e['ser_size'])

# find EmScale tag: name idx from blob, payload float right after 24-byte tag
o = 4
while True:
    name_i, name_n = struct.unpack_from('<ii', blob, o)
    name = p.names[name_i]
    if name == 'None':
        raise SystemExit('EmScale not found')
    size = struct.unpack_from('<i', blob, o + 16)[0]
    if name == 'EmScale':
        off = o + 24
        val = struct.unpack_from('<f', blob, off)[0]
        print('EmScale at', off, '=', val)
        new = val * 1.02
        logical = bytearray(p.logical)
        struct.pack_into('<f', logical, start + off, new)
        print('patched EmScale ->', new)
        break
    o += 24 + size

# rebuild chunk table exactly like the other probes
logical = bytearray(p.logical)
struct.pack_into('<f', logical, start + off, new)

prefix = bytearray(p.data[:953])
chunk_table_off = p.data.find(struct.pack('<iiii', *p.chunks[0]), 0, 4096)
body = bytearray(); cursor = 953; new_chunks = []; base = p.base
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
    cs_new = len(hdr) + sum(len(c) for c in comp)
    new_chunks.append((uo, us, cursor, cs_new))
    body += hdr
    for c in comp:
        body += c
    cursor += cs_new
for k, (uo, us, co, cs) in enumerate(new_chunks):
    struct.pack_into('<iiii', prefix, chunk_table_off + 16 * k, uo, us, co, cs)
with open(OUT, 'wb') as f:
    f.write(prefix); f.write(body)
print('wrote', OUT, os.path.getsize(OUT))
q = Pkg(OUT)
print('verify', q.summary_line())
print('logical diff bytes:', sum(1 for a, b in zip(q.logical, p.logical) if a != b))
