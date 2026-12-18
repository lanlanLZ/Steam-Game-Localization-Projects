# -*- coding: utf-8 -*-
"""Switch the Scaleform [Fonts] mapping to our generated font and set a few
Chinese menu labels, for the SWF-font experiment.

usage: python menu_cjk_patch.py apply|restore
"""
import os, shutil, sys

GAME = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\Localization\INT'
BACKUP = r'__PROJECT_ROOT__\_backup_INT'

FONT_KEYS = ['NormalFont', 'NormalFontBold', 'BoldFont']
TEXT_KEYS = {
    'startBtnLabel': '开始游戏',
    'ContinueBtnLabel': '继续游戏',
    'MenuTitleLanguageLabel': '语言',
}


def read(path):
    with open(path, 'rb') as f:
        raw = f.read()
    bom = raw.startswith(b'\xff\xfe')
    return raw.decode('utf-16-le') if bom else raw.decode('ansi'), bom


def write(path, text, bom):
    data = b'\xff\xfe' + text.encode('utf-16-le')
    with open(path, 'wb') as f:
        f.write(data)


def set_kv(text, key, value):
    nl = '\r\n' if '\r\n' in text else '\n'
    lines = text.split(nl)
    hit = 0
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith(key + '='):
            lines[i] = '%s=%s' % (key, value)
            hit += 1
    return nl.join(lines), hit


def apply():
    gfxs = os.path.join(GAME, 'GFxUI.int')
    asam = os.path.join(GAME, 'ASAMU.int')
    t, bom = read(gfxs)
    for k in FONT_KEYS:
        t, n = set_kv(t, k, 'ASAMUCJK')
        assert n == 1, (k, n)
    write(gfxs, t, bom)
    t2, bom2 = read(asam)
    for k, v in TEXT_KEYS.items():
        t2, n = set_kv(t2, k, '"%s"' % v)
        assert n == 1, (k, n)
    write(asam, t2, bom2)
    print('applied: [Fonts] -> ASAMUCJK, %d labels -> zh' % len(TEXT_KEYS))


def restore():
    for name in ('GFxUI.int', 'ASAMU.int'):
        shutil.copy2(os.path.join(BACKUP, name), os.path.join(GAME, name))
    print('restored GFxUI.int / ASAMU.int from backup')


if __name__ == '__main__':
    {'apply': apply, 'restore': restore}[sys.argv[1]]()
