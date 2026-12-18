# -*- coding: utf-8 -*-
"""Dump UFont / MultiFont exports from a UE3 package: property stream + trailing bytes."""
import sys, struct, os
sys.path.insert(0, r'__PROJECT_ROOT__')
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\lzokay_pkg')
from ue3pkg2 import Pkg

def i32(b, o):
    return struct.unpack_from('<i', b, o)[0]

def u32(b, o):
    return struct.unpack_from('<I', b, o)[0]

def name_at(pkg, idx):
    return pkg.names[idx] if 0 <= idx < len(pkg.names) else '?%d' % idx

def walk_props(pkg, b, start, limit=100):
    o = start
    out = []
    while o + 16 <= len(b) and len(out) < limit:
        nidx, nnum = i32(b, o), i32(b, o+4)
        nm = name_at(pkg, nidx)
        if nm == 'None' and nnum == 0:
            # terminator: usually 8 bytes (name only) or 16? check both
            out.append(('None', o, 0))
            return out, o + 8
        tidx, tnum = i32(b, o+8), i32(b, o+12)
        tn = name_at(pkg, tidx)
        size = i32(b, o+16)
        aidx = i32(b, o+20)
        out.append((nm, tn, size, aidx, o))
        if size < 0 or o + 24 + size > len(b):
            out.append(('BROKEN', o))
            return out, o
        o += 24 + size
    return out, o

def dump_fonts(path, maxdump=3):
    pkg = Pkg(path, verbose=False)
    print('==', os.path.basename(path), pkg.summary_line())
    n = 0
    for i, e in enumerate(pkg.exports):
        cls = pkg.class_name(e)
        if cls not in ('Font', 'MultiFont'):
            continue
        nm = pkg.export_name(e)
        off, size = e['serial_offset'], e['serial_size']
        data = pkg.logical[off - pkg.base: off - pkg.base + size]
        print('\n--- export#%d %s  class=%s size=%d' % (i + 1, nm, cls, size))
        print('  head:', data[:48].hex(' '))
        for skip in (0, 4):
            try:
                props, end = walk_props(pkg, data, skip)
            except Exception as ex:
                print('  walk skip=%d error %s' % (skip, ex))
                continue
            ok = bool(props) and props[-1][0] == 'None'
            print('  walk start=%d props=%d end=%d term=%s' % (skip, len(props), end, ok))
            if ok:
                for p in props:
                    print('    ', p)
                tail = data[end:]
                print('  tail len=%d head=%s' % (len(tail), tail[:48].hex(' ')))
                print('  tail u32:', [u32(tail, k) for k in range(0, min(32, len(tail) - 3), 4)])
                break

if __name__ == '__main__':
    for p in sys.argv[1:]:
        dump_fonts(p)
