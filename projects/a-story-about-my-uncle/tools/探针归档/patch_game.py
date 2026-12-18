# -*- coding: utf-8 -*-
"""Split installer for the ASAMU font experiment.

Modes:
  status            show md5 of game files vs backup
  upk <variant>     install work/Startup_LOC_INT_<variant>.upk, keep .int vanilla
  int <variant>     install work/Workshop_Narrator_<variant>.int, keep .upk vanilla
  restore           restore both from _backup_poc
"""
import hashlib
import os
import shutil
import sys

GAME = r'__STEAM_DIR__/steamapps/common/A Story About My Uncle'
COOKED = os.path.join(GAME, 'ASAMU', 'CookedPC')
LOC = os.path.join(GAME, 'ASAMU', 'Localization', 'INT')
PROJ = r'__PROJECT_ROOT__'
WORK = os.path.join(PROJ, 'work')
BACKUP = os.path.join(PROJ, '_backup_poc')

UPK = os.path.join(COOKED, 'Startup_LOC_INT.upk')
INT = os.path.join(LOC, 'Workshop_Narrator.int')


def md5(path):
    if not os.path.exists(path):
        return '-'
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def status():
    for p in (UPK, INT):
        b = os.path.join(BACKUP, os.path.basename(p))
        print(os.path.basename(p))
        print('   game  ', os.path.getsize(p) if os.path.exists(p) else '-', md5(p))
        print('   backup', os.path.getsize(b) if os.path.exists(b) else '-', md5(b))


def put(dst, src):
    b = os.path.join(BACKUP, os.path.basename(dst))
    os.makedirs(BACKUP, exist_ok=True)
    if not os.path.exists(b):
        shutil.copy2(dst, b)
        print('backup ', b)
    shutil.copy2(src, dst)
    print('install', dst, os.path.getsize(dst), md5(dst))


def restore():
    for p in (UPK, INT):
        b = os.path.join(BACKUP, os.path.basename(p))
        if os.path.exists(b):
            shutil.copy2(b, p)
            print('restore', p, os.path.getsize(p), md5(p))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    if cmd == 'status':
        status()
    elif cmd == 'restore':
        restore()
    elif cmd == 'upk':
        put(UPK, os.path.join(WORK, 'Startup_LOC_INT_%s.upk' % sys.argv[2]))
        # always keep the localization file vanilla for a clean single-variable test
        b = os.path.join(BACKUP, 'Workshop_Narrator.int')
        if os.path.exists(b):
            shutil.copy2(b, INT)
            print('install', INT, os.path.getsize(INT), md5(INT))
        status()
    elif cmd == 'int':
        put(INT, os.path.join(WORK, 'Workshop_Narrator_%s.int' % sys.argv[2]))
        b = os.path.join(BACKUP, 'Startup_LOC_INT.upk')
        if os.path.exists(b):
            shutil.copy2(b, UPK)
            print('install', UPK, os.path.getsize(UPK), md5(UPK))
        status()
