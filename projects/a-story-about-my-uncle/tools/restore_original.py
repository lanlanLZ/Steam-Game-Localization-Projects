# -*- coding: utf-8 -*-
"""Restore the untouched original game files from _ASAMU_CN_backup.

Used to isolate whether an in-game loading hang comes from the localization
patch or from the game itself: after this runs, the game is byte-identical to a
fresh Steam install (as long as the backup folder still holds the originals).

Usage:  python restore_original.py [--dry]
"""
import hashlib
import os
import shutil
import sys

GAME = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle'
BAK = os.path.join(GAME, '_ASAMU_CN_backup')

JOBS = [
    ('ASAMU.int', os.path.join(GAME, 'ASAMU', 'Localization', 'INT', 'ASAMU.int')),
    ('Startup.upk', os.path.join(GAME, 'ASAMU', 'CookedPC', 'Startup.upk')),
    ('Startup_LOC_INT.upk', os.path.join(GAME, 'ASAMU', 'CookedPC', 'Startup_LOC_INT.upk')),
]


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    dry = '--dry' in sys.argv
    if not os.path.isdir(BAK):
        raise SystemExit('backup folder missing: %s' % BAK)

    jobs = list(JOBS)
    maps_bak = os.path.join(BAK, 'Maps')
    for name in sorted(os.listdir(maps_bak)):
        if name.endswith('.upk'):
            jobs.append((os.path.join('Maps', name),
                         os.path.join(GAME, 'ASAMU', 'CookedPC', 'Maps', name)))

    bad = 0
    for rel, dst in jobs:
        src = os.path.join(BAK, rel)
        if not os.path.isfile(src):
            print('MISSING backup %s' % rel)
            bad += 1
            continue
        if not os.path.isfile(dst):
            print('MISSING target %s' % rel)
            bad += 1
            continue
        s_size, d_size = os.path.getsize(src), os.path.getsize(dst)
        same = s_size == d_size and md5(src) == md5(dst)
        tag = 'same ' if same else 'REST '
        print('%s %-28s backup %10d  target %10d' % (tag, rel, s_size, d_size))
        if not same and not dry:
            shutil.copy2(src, dst)
            ok = os.path.getsize(dst) == s_size and md5(dst) == md5(src)
            if not ok:
                print('   !! verify failed')
                bad += 1
    print('done, problems: %d%s' % (bad, ' (dry run)' if dry else ''))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
