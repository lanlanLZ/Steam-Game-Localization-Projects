# -*- coding: utf-8 -*-
"""Minimal in-place-ish text patch for ASAMU .int files (UTF-16LE+BOM or ANSI)."""
import sys, os, shutil, hashlib

GAME_INT = r"__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\Localization\INT"


def load(path):
    raw = open(path, 'rb').read()
    enc = 'utf-16' if raw[:2] == b'\xff\xfe' else 'cp1252'
    return raw, enc, raw.decode(enc)


def save(path, enc, text):
    data = text.encode(enc)
    open(path, 'wb').write(data)


def patch(fname, pairs, dry=False, restore=False):
    p = os.path.join(GAME_INT, fname)
    bak = os.path.join(r"__PROJECT_ROOT__\_backup_INT", fname)
    if restore:
        shutil.copyfile(bak, p)
        print('RESTORED', fname, hashlib.md5(open(p, 'rb').read()).hexdigest())
        return
    raw, enc, text = load(p)
    print(fname, 'enc=', enc, 'size=', len(raw), 'md5=', hashlib.md5(raw).hexdigest())
    n = 0
    for old, new in pairs:
        if old not in text:
            print('  MISS:', old)
            continue
        c = text.count(old)
        text = text.replace(old, new)
        n += c
        print(f'  OK x{c}: {old!r} -> {new!r}')
    if dry or n == 0:
        print('  dry run / nothing changed')
        return
    save(p, enc, text)
    print('  wrote', fname, 'new size', os.path.getsize(p), 'md5', hashlib.md5(open(p,'rb').read()).hexdigest())


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'restore':
        patch('ASAMU.int', [], restore=True)
        sys.exit(0)
    patch('ASAMU.int', [
        ('startBtnLabel="New Game"', 'startBtnLabel="开始游戏"'),
        ('ContinueBtnLabel="Continue"', 'ContinueBtnLabel="继续游戏"'),
        ('MenuTitleLanguageLabel="Language"', 'MenuTitleLanguageLabel="语言"'),
        ('LanguageTooltip="Change the language of the game (Text only)"',
         'LanguageTooltip="更改游戏语言（仅文本）"'),
    ])
