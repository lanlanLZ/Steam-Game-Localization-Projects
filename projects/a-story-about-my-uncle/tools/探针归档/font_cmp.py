import sys, os, struct
BASE = r'__PROJECT_ROOT__'
sys.path.insert(0, BASE)
from ue3pkg2 import Pkg

UDK = r'__TOOLS_DIR__\UDK3_2015-02'
GAME_ORIG = os.path.join(BASE, '_backup_poc', 'Startup_LOC_INT.upk')


def i32(b, o):
    return struct.unpack_from('<i', b, o)[0]


def props(p, blob):
    o = 4
    out = []
    while True:
        name = p.names[i32(blob, o)]
        if name == 'None':
            o += 8
            break
        typ = p.names[i32(blob, o + 8)]
        size = i32(blob, o + 16)
        out.append((name, typ, size, blob[o + 24:o + 24 + size]))
        o += 24 + size
    return out, o


def describe(p, idx, tag=''):
    e = p.exports[idx]
    blob = p.logical[p.lo(e['ser_off']):p.lo(e['ser_off']) + e['ser_size']]
    pr, remap_off = props(p, blob)
    print('\n%s[%d] %s class=%s size=%d prefix=%d remap_off=%d left=%d'
          % (tag, idx, p.export_name(e), p.class_name(e), e['ser_size'], i32(blob, 0), remap_off, len(blob) - remap_off))
    for name, typ, size, pl in pr:
        extra = ''
        if typ == 'ArrayProperty':
            cnt = i32(pl, 0)
            extra = 'count=%d' % cnt
            if name in ('Textures', 'Fonts') and cnt and size >= 4 + 4 * cnt:
                extra += ' refs=%s' % [i32(pl, 4 + 4 * k) for k in range(cnt)]
            if name == 'ResolutionTestTable':
                extra += ' vals=%s' % [round(struct.unpack_from('<f', pl, 4 + 4 * k)[0], 2) for k in range(cnt)]
            if name == 'Characters':
                extra += ' rec0=%s' % (struct.unpack_from('<iiiiBi', pl, 4),)
        elif size in (4, 8) and typ in ('IntProperty', 'BoolProperty'):
            extra = 'int=%d' % i32(pl, 0)
        elif size == 4 and typ == 'FloatProperty':
            extra = 'float=%.6f' % struct.unpack_from('<f', pl, 0)[0]
        print('   %-20s %-14s size=%5d  %s' % (name, typ, size, extra))
    if len(blob) - remap_off >= 4:
        cnt = i32(blob, remap_off)
        print('   CharRemap count=%d' % cnt)


print('##### GAME ORIGINAL Startup_LOC_INT.upk')
gp = Pkg(GAME_ORIG)
for idx in (36, 35, 21, 247):
    describe(gp, idx, 'GAME ')

print('\n##### UDK UI_Fonts_Final.upk MultiFont')
up = Pkg(os.path.join(UDK, 'UDKGame', 'Content', 'Shared', 'UI_Fonts_Final.upk'))
for idx in (4, 8, 9):
    describe(up, idx, 'UDK ')
