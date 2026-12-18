# -*- coding: utf-8 -*-
"""Compare original vs patched map packages: per-export ser_off / ser_size drift."""
import os, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '02_工具与依赖', '01_Python', 'lzokay_pkg'))
import ue3pkg2 as U

ORIG_DIR = os.path.join(HERE, '..', '01_原版备份', '_backup_poc')
ORIG_MAPS = os.path.join(HERE, '..', '01_原版备份', '_backup_poc')
GAME_BK = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\_ASAMU_CN_backup'
PATCH_MAPS = os.path.join(HERE, '..', '..', '01_发布包', 'ASAMU', 'ASAMU_简体中文完整汉化_v1.3', 'files', 'Maps')

def find_orig(name):
    for d in (ORIG_MAPS, os.path.join(GAME_BK, 'Maps')):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None

def main():
    names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(PATCH_MAPS, '*.upk')))
    print('%-28s %7s %7s %9s %9s %9s %9s' % ('package', 'exps', 'chunks', 'maxshift', 'shift@e<last',
                                             'sizeD', 'logicalD'))
    for nm in names:
        po = find_orig(nm)
        pp = os.path.join(PATCH_MAPS, nm)
        if not po:
            print('%-28s  ORIGINAL NOT FOUND' % nm)
            continue
        a = U.Pkg(po)
        b = U.Pkg(pp)
        n = min(len(a.exports), len(b.exports))
        shifts = []
        for i in range(n):
            d_off = b.exports[i]['ser_off'] - a.exports[i]['ser_off']
            shifts.append((d_off, i, a.exports[i]['ser_size'], b.exports[i]['ser_size']))
        shift_nonlast = [s for s in shifts[:-1]] if shifts else []
        maxshift = max((abs(s[0]) for s in shifts), default=0)
        max_nonlast = max((abs(s[0]) for s in shift_nonlast), default=0)
        # last object of orig: does the appended/modified data start at same place?
        print('%-28s %7d %7d %9d %9d %9d %9d' % (
            nm, len(a.exports), len(a.chunks), maxshift, max_nonlast,
            b.size - a.size, len(b.logical) - len(a.logical)))
        # detail: exports whose ser_size changed
        changed = [(i, a.exports[i]['ser_size'], b.exports[i]['ser_size'], shifts[i][0])
                   for i in range(n) if a.exports[i]['ser_size'] != b.exports[i]['ser_size']]
        print('    export_count %d->%d  size-changed %d' % (len(a.exports), len(b.exports), len(changed)))
        for i, s0, s2, d in changed[:6]:
            print('      #%-5d ser_size %d -> %d (d=%+d)  ser_off d=%+d' % (i, s0, s2, s2 - s0, d))
        if len(changed) > 6:
            print('      ... %d more' % (len(changed) - 6))
        # biggest absolute offsets shifts detail
        big = [s for s in shifts if abs(s[0]) > 56]
        if big:
            print('    exports shifted >56B: %d (first: %s)' % (len(big), big[:3]))

if __name__ == '__main__':
    main()
