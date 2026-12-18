# -*- coding: utf-8 -*-
"""Point the Scaleform font library at fonts_jpn (which already contains real
Noto Sans CJK fonts) and map the UI fonts to them.

usage: python menu_jpn_test.py apply|restore
"""
import os, shutil, sys

GAME = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\Localization\INT'
BACKUP = r'__PROJECT_ROOT__\_backup_INT'


def read(path):
    raw = open(path, 'rb').read()
    return raw.decode('utf-16-le'), raw.startswith(b'\xff\xfe')


def write(path, text, bom):
    data = text.encode('utf-16-le')
    open(path, 'wb').write((b'\xff\xfe' + data) if bom else data)


def apply():
    p = os.path.join(GAME, 'GFxUI.int')
    t, bom = read(p)
    nl = '\r\n' if '\r\n' in t else '\n'
    lines = t.split(nl)
    out = []
    for line in lines:
        s = line.strip()
        if s.startswith('FontLib='):
            out.append('FontLib=asamufonts.fonts_jpn')
        elif s.startswith('NormalFont='):
            out.append('NormalFont=Noto Sans')
        elif s.startswith('NormalFontBold='):
            out.append('NormalFontBold=Noto Sans Bold')
        elif s.startswith('BoldFont='):
            out.append('BoldFont=Noto Sans Bold')
        else:
            out.append(line)
    write(p, nl.join(out), bom)
    print('GFxUI.int -> fonts_jpn + Noto Sans')
    for line in out:
        if 'FontLib' in line or 'Font=' in line:
            print('   ', line.strip())


def restore():
    shutil.copy2(os.path.join(BACKUP, 'GFxUI.int'), os.path.join(GAME, 'GFxUI.int'))
    print('restored')


if __name__ == '__main__':
    {'apply': apply, 'restore': restore}[sys.argv[1]]()
