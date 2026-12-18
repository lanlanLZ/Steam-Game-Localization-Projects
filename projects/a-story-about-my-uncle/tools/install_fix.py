# -*- coding: utf-8 -*-
"""Install the v1.3.1 fix into the game (maps rebuilt with correct bulk pointers).

Sources:
  work/ASAMU_v13.int                -> ASAMU\\Localization\\INT\\ASAMU.int
  work/Startup_v13.upk              -> ASAMU\\CookedPC\\Startup.upk
  发布\\ASAMU_简体中文完整汉化_v1.3\\files\\Startup_LOC_INT.upk
                                    -> ASAMU\\CookedPC\\Startup_LOC_INT.upk
  work/maps_v2\\*.upk               -> ASAMU\\CookedPC\\Maps\\*.upk

usage: python install_fix.py [--dry]
"""
import hashlib
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU'
REL = os.path.join(HERE, '..', '..', '01_发布包', 'ASAMU', 'ASAMU_简体中文完整汉化_v1.3.1', 'files')
WORK = os.path.join(HERE, '..', 'work')

PAIRS = []
PAIRS.append((os.path.join(WORK, 'ASAMU_v13.int'),
              os.path.join(GAME, 'Localization', 'INT', 'ASAMU.int')))
PAIRS.append((os.path.join(REL, 'Startup.upk'),
              os.path.join(GAME, 'CookedPC', 'Startup.upk')))
PAIRS.append((os.path.join(REL, 'Startup_LOC_INT.upk'),
              os.path.join(GAME, 'CookedPC', 'Startup_LOC_INT.upk')))
for nm in sorted(os.listdir(os.path.join(WORK, 'maps_v3'))):
    if nm.endswith('.upk'):
        PAIRS.append((os.path.join(WORK, 'maps_v3', nm),
                      os.path.join(GAME, 'CookedPC', 'Maps', nm)))


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    dry = '--dry' in sys.argv
    stamp = time.strftime('%m%d_%H%M%S')
    bk = os.path.join(GAME, '_backup_prefix_%s' % stamp)
    print('game:', GAME)
    print('backup:', bk)
    missing = [s for s, d in PAIRS if not os.path.exists(s)]
    if missing:
        print('MISSING SOURCES:')
        for m in missing:
            print('  ', m)
        return 1
    fails = 0
    for src, dst in PAIRS:
        ok_src = os.path.getsize(src)
        print('%-46s %10d -> %s' % (os.path.basename(dst), ok_src, dst))
        if dry:
            continue
        os.makedirs(bk, exist_ok=True)
        rel = os.path.relpath(dst, GAME)
        bdst = os.path.join(bk, rel)
        os.makedirs(os.path.dirname(bdst), exist_ok=True)
        if not os.path.exists(bdst):
            shutil.copy2(dst, bdst)
        shutil.copy2(src, dst)
        if os.path.getsize(dst) != ok_src or md5(dst) != md5(src):
            print('  !! verify failed for', dst)
            fails += 1
        else:
            print('  ok md5', md5(dst))
    print('problems:', fails)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
