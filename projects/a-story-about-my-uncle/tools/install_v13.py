# -*- coding: utf-8 -*-
"""Install the staged v1.3 files into the game dir (needs danger-full-access).

Backs the live files up into the project workspace first, then copies the
staged .int / .upk in and verifies size + md5 of both destinations.
"""
import hashlib, os, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU'
LOC = os.path.join(GAME, 'Localization', 'INT', 'ASAMU.int')
PAK = os.path.join(GAME, 'CookedPC', 'Startup.upk')
SRC_INT = os.path.join(HERE, '..', 'work', 'ASAMU_v13.int')
SRC_PAK = os.path.join(os.path.join(HERE, '..', '..', '01_发布包', 'ASAMU', 'ASAMU_简体中文完整汉化_v1.3.1', 'files'), 'Startup.upk')


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    stamp = time.strftime('%m%d_%H%M%S')
    bak = os.path.join(HERE, '..', '01_原版备份', '_backup_v13_' + stamp)
    os.makedirs(bak, exist_ok=True)

    for src, dst in ((SRC_INT, LOC), (SRC_PAK, PAK)):
        keep = os.path.join(bak, os.path.basename(dst))
        shutil.copy2(dst, keep)
        print('backup %s -> %s (%d bytes)' % (dst, keep, os.path.getsize(keep)))

    for src, dst in ((SRC_INT, LOC), (SRC_PAK, PAK)):
        shutil.copy2(src, dst)
        ok = os.path.getsize(src) == os.path.getsize(dst) and md5(src) == md5(dst)
        print('%s %s -> %s (%d bytes, md5 %s)' %
              ('installed' if ok else 'MISMATCH', src, dst, os.path.getsize(dst), md5(dst)))
        if not ok:
            sys.exit(1)


if __name__ == '__main__':
    main()
