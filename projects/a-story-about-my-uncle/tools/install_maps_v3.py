"""Install the zero-movement subtitle maps (work/maps_v3) into the game."""
import hashlib
import os
import shutil
import sys
import time

GAME = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU'
SRC = r'__PROJECT_ROOT__\work\maps_v3'


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    dry = '--dry' in sys.argv
    stamp = time.strftime('%m%d_%H%M%S')
    backup = os.path.join(GAME, '_backup_maps_' + stamp)
    todo = []
    for name in sorted(os.listdir(SRC)):
        if not name.endswith('.upk'):
            continue
        todo.append((os.path.join(SRC, name), os.path.join(GAME, 'CookedPC', 'Maps', name)))
    print('files:', len(todo))
    for s, d in todo:
        print('   %-34s %d -> %s' % (os.path.basename(s), os.path.getsize(s), 'ok' if os.path.exists(d) else 'MISSING'))
    if dry:
        return
    os.makedirs(backup, exist_ok=True)
    for s, d in todo:
        shutil.copy2(d, os.path.join(backup, os.path.basename(d)))
    print('backup:', backup)
    bad = 0
    for s, d in todo:
        shutil.copy2(s, d)
        ok = os.path.getsize(d) == os.path.getsize(s) and md5(d) == md5(s)
        print('   %-34s %11d %s %s' % (os.path.basename(d), os.path.getsize(d), md5(d), 'OK' if ok else 'MISMATCH'))
        bad += 0 if ok else 1
    if bad:
        print('FAILED', bad)
        sys.exit(1)
    print('all installed')


if __name__ == '__main__':
    main()
