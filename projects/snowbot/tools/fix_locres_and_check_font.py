# -*- coding: utf-8 -*-
import struct, os, json, sys

BASE = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn"
SRC = BASE + r"\out\zh-Hans\Game.locres"
OUT = BASE + r"\out\zh-Hans\Game.locres"
FONT = r"__LOCAL_PATH__"
ST = 0x2C65

d = bytearray(open(SRC, 'rb').read())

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

changed = 0
for item in table:
    s = item[0]
    s2 = s.replace('\r\n\r\n', '\r\n')
    s2 = s2.replace('按<回车>跳过', '按 <enter> 跳过')
    if s2 != s:
        changed += 1
        item[0] = s2

out = bytearray(d[:ST])
out += struct.pack('<i', count)
for s, x in table:
    out += wstr(s)
    out += struct.pack('<i', x)
open(OUT, 'wb').write(bytes(out))
print('rebuilt locres, changed entries:', changed, 'size', len(out))

# ---- font coverage check ----
def cmap_codepoints(path):
    d2 = open(path, 'rb').read()
    num = struct.unpack_from('>H', d2, 4)[0]
    cmap_off = None
    for i in range(num):
        off = 12 + i * 16
        tag = d2[off:off+4]
        if tag == b'cmap':
            cmap_off = struct.unpack_from('>I', d2, off + 8)[0]
    if cmap_off is None:
        return set()
    n = struct.unpack_from('>H', d2, cmap_off + 2)[0]
    best = set()
    for i in range(n):
        rec = cmap_off + 4 + i * 8
        pid, eid, sub = struct.unpack_from('>HHI', d2, rec)
        soff = cmap_off + sub
        fmt = struct.unpack_from('>H', d2, soff)[0]
        if fmt == 4:
            segx2 = struct.unpack_from('>H', d2, soff + 6)[0]
            seg = segx2 // 2
            end = struct.unpack_from('>%dH' % seg, d2, soff + 14)
            start = struct.unpack_from('>%dH' % seg, d2, soff + 16 + segx2)
            for s, e in zip(start, end):
                if e == 0xFFFF and s == 0xFFFF:
                    continue
                for c in range(s, min(e, 0xFFFE) + 1):
                    best.add(c)
        elif fmt == 12:
            ngroups = struct.unpack_from('>I', d2, soff + 12)[0]
            for g in range(min(ngroups, 200000)):
                s, e, _ = struct.unpack_from('>III', d2, soff + 16 + g * 12)
                for c in range(s, min(e, s + 5000) + 1):
                    best.add(c)
    return best

cps = cmap_codepoints(FONT)
used = set()
for s, _ in table:
    for ch in s:
        o = ord(ch)
        if o > 0x7F:
            used.add(o)
missing = sorted(o for o in used if o not in cps)
print('font codepoints:', len(cps), 'used non-ascii:', len(used), 'missing:', len(missing))
if missing:
    print('missing chars:', ''.join(chr(o) for o in missing))
