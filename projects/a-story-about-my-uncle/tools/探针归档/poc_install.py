# -*- coding: utf-8 -*-
"""POC installer: patched subtitle font + patched prologue subtitles.

Usage:
  python poc_install.py install     # backup originals, copy patched files
  python poc_install.py restore     # restore originals from backup
  python poc_install.py status      # show md5 of game files vs backup
"""
import hashlib
import os
import shutil
import sys

GAME = r'__STEAM_DIR__/steamapps/common/A Story About My Uncle'
COOKED = os.path.join(GAME, 'ASAMU', 'CookedPC')
LOC = os.path.join(GAME, 'ASAMU', 'Localization', 'INT')
WORK = r'__PROJECT_ROOT__\work'
BACKUP = r'__PROJECT_ROOT__\_backup_poc'

TARGETS = [
    (os.path.join(COOKED, 'Startup_LOC_INT.upk'),
     os.path.join(WORK, 'Startup_LOC_INT_patched.upk')),
    (os.path.join(LOC, 'Workshop_Narrator.int'),
     os.path.join(WORK, 'Workshop_Narrator_zh.int')),
]

# ---------- subtitle patch -------------------------------------------------
ORIG = os.path.join(r'__PROJECT_ROOT__\_backup_INT', 'Workshop_Narrator.int')
SUB_PATCH = [
    ('Subtitles[0]=(Text="Dad?",Time=0.000000)',
     'Subtitles[0]=(Text="你好，这是字幕测试。",Time=0.000000)'),
    ('Subtitles[1]=(Text="Aren\'t you sleeping yet? It\'s time for bed honey.",Time=1.400000)',
     'Subtitles[1]=(Text="叔叔的传说，开始游戏。",Time=1.400000)'),
]


def md5(path):
    if not os.path.exists(path):
        return '-'
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def build_subtitle_file():
    raw = open(ORIG, 'rb').read()
    text = raw.decode('latin-1')
    for old, new in SUB_PATCH:
        assert old in text, old
        text = text.replace(old, new)
    out = os.path.join(WORK, 'Workshop_Narrator_zh.int')
    with open(out, 'wb') as f:
        f.write(b'\xff\xfe')
        f.write(text.encode('utf-16-le'))
    print('wrote', out, os.path.getsize(out), 'bytes')
    return out


def install():
    os.makedirs(BACKUP, exist_ok=True)
    build_subtitle_file()
    for game_path, src in TARGETS:
        bpath = os.path.join(BACKUP, os.path.basename(game_path))
        if not os.path.exists(bpath):
            shutil.copy2(game_path, bpath)
            print('backup', bpath)
        shutil.copy2(src, game_path)
        print('install', game_path, os.path.getsize(game_path), md5(game_path))


def restore():
    for game_path, _ in TARGETS:
        bpath = os.path.join(BACKUP, os.path.basename(game_path))
        if os.path.exists(bpath):
            shutil.copy2(bpath, game_path)
            print('restore', game_path, os.path.getsize(game_path), md5(game_path))
        else:
            print('no backup for', game_path)


def status():
    for game_path, src in TARGETS:
        bpath = os.path.join(BACKUP, os.path.basename(game_path))
        print(os.path.basename(game_path))
        print('   game  ', os.path.getsize(game_path) if os.path.exists(game_path) else '-', md5(game_path))
        print('   backup', os.path.getsize(bpath) if os.path.exists(bpath) else '-', md5(bpath))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    {'install': install, 'restore': restore, 'status': status}[cmd]()
