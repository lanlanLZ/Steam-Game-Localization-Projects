# -*- coding: utf-8 -*-
"""Point [Fonts] at the font name that actually exists in the live menu movie
('Arial') and make sure that movie's Arial carries CJK glyphs.

usage: python menu_arial_patch.py apply|restore
"""
import os, shutil, sys

GAME = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\Localization\INT'
BACKUP = r'__PROJECT_ROOT__\_backup_INT'

FONTS = {
    'NormalFont': 'Arial',
    'NormalFontBold': 'Arial',
    'BoldFont': 'Arial',
    'HeadlineFont': 'Arial',
}


def read(p):
    raw = open(p, 'rb').read()
    return raw.decode('utf-16-le'), raw.startswith(b'\xff\xfe')


def write(p, t, bom):
    open(p, 'wb').write((b'\xff\xfe' if bom else b'') + t.encode('utf-16-le'))


def apply():
    p = os.path.join(GAME, 'GFxUI.int')
    t, bom = read(p)
    nl = '\r\n' if '\r\n' in t else '\n'
    out = []
    for line in t.split(nl):
        s = line.strip()
        key = s.split('=')[0]
        if key in FONTS:
            out.append('%s=%s' % (key, FONTS[key]))
        else:
            out.append(line)
    write(p, nl.join(out), bom)
    print('GFxUI.int fonts ->', FONTS)


def restore():
    shutil.copy2(os.path.join(BACKUP, 'GFxUI.int'), os.path.join(GAME, 'GFxUI.int'))
    print('restored GFxUI.int')


if __name__ == '__main__':
    {'apply': apply, 'restore': restore}[sys.argv[1]]()
