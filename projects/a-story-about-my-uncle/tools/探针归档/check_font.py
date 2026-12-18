import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ue3pkg2 import Pkg

BASE = os.path.dirname(os.path.abspath(__file__))

def i32(b, o):
    return struct.unpack_from('<i', b, o)[0]

def parse_font(path, export_idx=36):
    p = Pkg(path)
    e = p.exports[export_idx]
    blob = p.logical[p.lo(e['ser_off']): p.lo(e['ser_off']) + e['ser_size']]
    o = 4
    tags = {}
    order = []
    while True:
        name = p.names[i32(blob, o)]
        if name == 'None':
            o += 8
            break
        size = i32(blob, o + 16)
        tags[name] = blob[o + 24:o + 24 + size]
        order.append(name)
        o += 24 + size
    remap_off = o
    chars = tags['Characters']
    n = i32(chars, 0)
    recs = []
    for k in range(n):
        off = 4 + 21 * k
        u, v, w, h = struct.unpack_from('<iiii', chars, off)
        ti = chars[off + 16]
        vo = i32(chars, off + 17)
        recs.append((u, v, w, h, ti, vo))
    remap = {}
    if remap_off + 4 <= len(blob):
        cnt = i32(blob, remap_off)
        for k in range(cnt):
            cp, idx = struct.unpack_from('<HH', blob, remap_off + 4 + 4 * k)
            remap[cp] = idx
    return dict(p=p, e=e, blob=blob, order=order, recs=recs, remap=remap,
                remap_count=i32(blob, remap_off) if remap_off + 4 <= len(blob) else 0,
                scalars={k: struct.unpack_from('<f', tags[k], 0)[0] for k in ('EmScale', 'Ascent', 'Descent', 'Leading') if k in tags},
                textures=tags.get('Textures'))

paths = sys.argv[1:] or [os.path.join(BASE, '_backup_poc', 'Startup_LOC_INT.upk')]
for path in paths:
    f = parse_font(path)
    print('===', os.path.basename(path), 'chars', len(f['recs']), 'remap', f['remap_count'])
    print('   scalars', f['scalars'])
    for ch in 'Aa .':
        cp = ord(ch)
        idx = f['remap'].get(cp)
        print('   %r cp=%d remap_idx=%s' % (ch, cp, idx), end='  ')
        if idx is not None:
            for g in range(3):
                i = idx + g * (len(f['recs']) // 3)
                print('[%d]=%s' % (g, f['recs'][i] if i < len(f['recs']) else None), end=' ')
        print()
