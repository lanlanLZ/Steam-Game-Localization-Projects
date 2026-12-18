import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ue3pkg2 import Pkg

BASE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(BASE, '_backup_poc', 'Startup_LOC_INT.upk')

def diff_ranges(a, b, slack=16):
    n = min(len(a), len(b))
    ranges = []
    start = None
    i = 0
    while i < n:
        if a[i] != b[i]:
            if start is None:
                start = i
        else:
            if start is not None:
                ranges.append((start, i))
                start = None
        i += 1
    if start is not None:
        ranges.append((start, n))
    merged = []
    for s, e in ranges:
        if merged and s - merged[-1][1] <= slack:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    return merged, len(a), len(b)

orig = Pkg(ORIG)
print('orig logical', len(orig.logical), 'exports', len(orig.exports))
for name in ('fontonly', 'pagesonly', 'padded', 'patched', 'nop'):
    path = os.path.join(BASE, 'work', 'Startup_LOC_INT_%s.upk' % name)
    if not os.path.exists(path):
        continue
    p = Pkg(path)
    r, la, lb = diff_ranges(orig.logical, p.logical)
    print('=== %-9s logical=%-9d orig=%-9d diffs=%d' % (name, lb, la, len(r)))
    for s, e in r[:12]:
        print('    [%9d,%9d) len=%7d' % (s, e, e - s))
    if len(r) > 12:
        print('    ... %d more' % (len(r) - 12))
    # font export bytes
    fe = [x for x in p.exports if 'ASAMUSubtitleFont' == (x.get('name') or '')]
    fo = [x for x in orig.exports if 'ASAMUSubtitleFont' == (x.get('name') or '')]
    if fe and fo:
        a = orig.logical[fo[0]['ser_off'] - orig.base: fo[0]['ser_off'] - orig.base + fo[0]['ser_size']]
        b = p.logical[fe[0]['ser_off'] - p.base: fe[0]['ser_off'] - p.base + fe[0]['ser_size']]
        print('    font ser_size %d vs orig %d  same=%s' % (len(b), len(a), a == b))
