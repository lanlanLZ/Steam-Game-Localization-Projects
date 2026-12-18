import sys, os, struct
BASE = r'__PROJECT_ROOT__'
sys.path.insert(0, BASE)
from ue3pkg2 import Pkg

UDK = r'__TOOLS_DIR__\UDK3_2015-02'


def i32(b, o):
    return struct.unpack_from('<i', b, o)[0]


def dump(p, idx):
    e = p.exports[idx]
    blob = p.logical[p.lo(e['ser_off']):p.lo(e['ser_off']) + e['ser_size']]
    print('\n=== [%d] %s class=%s size=%d prefix=%d' % (idx, p.export_name(e), p.class_name(e), e['ser_size'], i32(blob, 0)))
    o = 4
    while True:
        name = p.names[i32(blob, o)]
        if name == 'None':
            o += 8
            break
        typ = p.names[i32(blob, o + 8)]
        size = i32(blob, o + 16)
        payload = blob[o + 24:o + 24 + size]
        extra = ''
        if name in ('Characters', 'Textures', 'ResolutionTestTable', 'Fonts'):
            cnt = i32(payload, 0)
            if name == 'Characters':
                rec = struct.unpack_from('<iiiiBi', payload, 4) if cnt else None
                extra = 'count=%d rec0=%s' % (cnt, rec)
            elif name == 'Textures':
                extra = 'count=%d refs=%s' % (cnt, [i32(payload, 4 + 4 * k) for k in range(cnt)])
            elif name == 'ResolutionTestTable':
                extra = 'count=%d vals=%s' % (cnt, [struct.unpack_from('<f', payload, 4 + 4 * k)[0] for k in range(cnt)])
            elif name == 'Fonts':
                extra = 'count=%d refs=%s' % (cnt, [i32(payload, 4 + 4 * k) for k in range(cnt)])
        else:
            if size == 4:
                extra = 'int=%d' % i32(payload, 0)
            elif size == 4:
                extra = 'float=%r' % struct.unpack_from('<f', payload, 0)[0]
        print('  %-22s %-14s size=%5d %s' % (name, typ, size, extra))
        o += 24 + size
    left = len(blob) - o
    print('  remap_off %d left %d' % (o, left))
    if left >= 4:
        cnt = i32(blob, o)
        print('  remap count', cnt)
        if cnt and left >= 4 + 4 * cnt:
            pairs = [struct.unpack_from('<HH', blob, o + 4 + 4 * k) for k in range(min(cnt, 6))]
            print('  pairs', pairs, '... last', struct.unpack_from('<HH', blob, o + 4 + 4 * (cnt - 1)))


for fname in ('UI_Fonts_Final.upk', 'EngineFonts.upk', 'UDKFonts.upk'):
    path = os.path.join(UDK, 'UDKGame', 'Content', 'Shared', fname) if fname != 'EngineFonts.upk' else os.path.join(UDK, 'Engine', 'Content', fname)
    if not os.path.exists(path):
        print('missing', path)
        continue
    print('\n#####', fname)
    p = Pkg(path)
    print(p.summary_line())
    fonts = [i for i in range(len(p.exports)) if p.class_name(p.exports[i]) in ('Font', 'MultiFont')]
    print('font exports:', [(i, p.export_name(p.exports[i]), p.class_name(p.exports[i]), p.exports[i]['ser_size']) for i in fonts][:12])
    for i in fonts[:4]:
        dump(p, i)
