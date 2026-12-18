import sys, os, struct
BASE = r'__PROJECT_ROOT__'
sys.path.insert(0, BASE)
from ue3pkg2 import Pkg

UDK = r'__TOOLS_DIR__\UDK3_2015-02'
path = os.path.join(UDK, 'UDKGame', 'Content', 'Shared', 'UI_Fonts_Final.upk')
p = Pkg(path)
print(p.summary_line())
print('names', len(p.names), 'exports', len(p.exports), 'imports', len(p.imports))


def i32(b, o):
    return struct.unpack_from('<i', b, o)[0]


def dump_export(idx):
    e = p.exports[idx]
    nm = p.export_name(e)
    cls = p.class_name(e)
    blob = p.logical[p.lo(e['ser_off']):p.lo(e['ser_off']) + e['ser_size']]
    print('\n=== [%d] %s  class=%s size=%d prefix=%s' % (idx, nm, cls, e['ser_size'], blob[:4].hex()))
    o = 4
    order = []
    for _ in range(20):
        name = p.names[i32(blob, o)]
        if name == 'None':
            print('  None tag at', o)
            o += 8
            break
        typ = p.names[i32(blob, o + 8)]
        size = i32(blob, o + 16)
        order.append((name, typ, size))
        o += 24 + size
    for t in order:
        print('  prop %-22s %-14s size=%d' % t)
    print('  remap_off', o, 'left', len(blob) - o)
    if len(blob) - o >= 4:
        cnt = i32(blob, o)
        print('  remap count', cnt, 'first pairs',
              [struct.unpack_from('<HH', blob, o + 4 + 4 * k) for k in range(min(4, max(0, cnt)))])


fonts = [i for i in range(len(p.exports)) if p.class_name(p.exports[i]) in ('Font', 'MultiFont')]
print('\nfont exports:', [(i, p.export_name(p.exports[i]), p.class_name(p.exports[i]), p.exports[i]['ser_size']) for i in fonts][:20])
for i in fonts[:3]:
    dump_export(i)
