import sys, os, struct
BASE = r'__PROJECT_ROOT__'
sys.path.insert(0, BASE)
from ue3pkg2 import Pkg


def i32(b, o):
    return struct.unpack_from('<i', b, o)[0]


def dump(path, idx, label):
    p = Pkg(path)
    e = p.exports[idx]
    blob = p.logical[p.lo(e['ser_off']):p.lo(e['ser_off']) + e['ser_size']]
    print('\n=== %s export[%d] %s %s size=%d' % (label, idx, p.export_name(e), p.class_name(e), e['ser_size']))
    print('  prefix =', i32(blob, 0), 'hex head', blob[:4].hex())
    o = 4
    while True:
        name_i = i32(blob, o)
        name = p.names[name_i]
        if name == 'None':
            print('  tag None name_i=%d bytes=%s' % (name_i, blob[o:o + 8].hex()))
            o += 8
            break
        typ_i = i32(blob, o + 8)
        size = i32(blob, o + 16)
        arr_i = i32(blob, o + 20)
        print('  tag %-20s name_i=%-5d type_i=%-4d(%s) size=%-6d array_index=%d' %
              (name, name_i, typ_i, p.names[typ_i], size, arr_i))
        o += 24 + size
    left = len(blob) - o
    print('  remap_off=%d left=%d' % (o, left))
    if left >= 4:
        cnt = i32(blob, o)
        print('  remap_count=%d  need=%d  tail_bytes=%d' % (cnt, 4 + 4 * cnt, left - 4 - 4 * cnt))


GAME = os.path.join(BASE, '_backup_poc', 'Startup_LOC_INT.upk')
mine = os.path.join(BASE, 'work', 'Startup_LOC_INT_patched_rawblocks_ascii.upk')
dump(GAME, 36, 'ORIG')
dump(mine, 36, 'MINE')
