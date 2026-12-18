"""Build and install the full Chinese subtitle patch for all localized map packages.

Usage:
    python patch_all.py build     # generate work/*_zh.upk from _backup_poc originals
    python patch_all.py install   # copy the generated packages + zh font into the game
    python patch_all.py status
    python patch_all.py restore
"""
import glob
import hashlib
import os
import shutil
import subprocess
import sys

ROOT = r'__PROJECT_ROOT__'
WORK = os.path.join(ROOT, 'work')
BACKUP = os.path.join(ROOT, '_backup_poc')
GAME = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\CookedPC'
MAPS = os.path.join(GAME, 'Maps')
FONT_SRC = os.path.join(WORK, 'Startup_LOC_INT_single.upk')
PY = sys.executable


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def packages():
    return sorted(os.path.basename(p) for p in glob.glob(os.path.join(MAPS, '*_LOC_INT.upk')))


def src_of(name):
    """Original (English) package: Workshop in the game is already patched."""
    bpath = os.path.join(BACKUP, name)
    if os.path.exists(bpath):
        return bpath
    return os.path.join(MAPS, name)


def build():
    os.makedirs(BACKUP, exist_ok=True)
    for name in packages():
        src = src_of(name)
        bpath = os.path.join(BACKUP, name)
        if not os.path.exists(bpath):
            shutil.copy2(src, bpath)
            print('backed up', name, os.path.getsize(bpath), md5(bpath))
        out = os.path.join(WORK, name.replace('.upk', '_zh.upk'))
        r = subprocess.run([PY, os.path.join(ROOT, 'patch_subs.py'), src, '-o', out],
                           capture_output=True, text=True)
        tail = [ln for ln in r.stdout.splitlines() if ln.startswith(('wrote', 'verify', 'contiguity'))]
        print(name, '->', os.path.basename(out), os.path.getsize(out) if os.path.exists(out) else 'FAILED')
        for ln in tail:
            print('   ', ln)
        if r.returncode:
            print(r.stdout[-800:], r.stderr[-800:])


def install():
    if not os.path.exists(FONT_SRC):
        raise SystemExit('missing font package: ' + FONT_SRC)
    shutil.copy2(FONT_SRC, os.path.join(GAME, 'Startup_LOC_INT.upk'))
    print('font', os.path.getsize(FONT_SRC), md5(FONT_SRC))
    for name in packages():
        zh = os.path.join(WORK, name.replace('.upk', '_zh.upk'))
        if not os.path.exists(zh):
            print('skip (not built)', name)
            continue
        shutil.copy2(zh, os.path.join(MAPS, name))
        print('map ', name, os.path.getsize(zh), md5(zh))


def status():
    for target, label in ((os.path.join(GAME, 'Startup_LOC_INT.upk'), 'font'),
                          *[(os.path.join(MAPS, n), n) for n in packages()]):
        bpath = os.path.join(BACKUP, os.path.basename(target))
        print('%-28s game %10d %s | backup %10d %s' % (
            label, os.path.getsize(target), md5(target),
            os.path.getsize(bpath) if os.path.exists(bpath) else 0,
            md5(bpath) if os.path.exists(bpath) else '-'))


def restore():
    for target in [os.path.join(GAME, 'Startup_LOC_INT.upk')] + \
                  [os.path.join(MAPS, n) for n in packages()]:
        bpath = os.path.join(BACKUP, os.path.basename(target))
        if os.path.exists(bpath):
            shutil.copy2(bpath, target)
            print('restored', os.path.basename(target))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    {'build': build, 'install': install, 'status': status, 'restore': restore}[cmd]()
