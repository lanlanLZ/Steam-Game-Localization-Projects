# -*- coding: utf-8 -*-
"""Brute-force search for a term inside compiled .rpyc files (zlib pickles)."""
import io, os, sys, zlib, re

GAME = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"
terms = sys.argv[1:] or ["Blissfully Unafraid", "Seven Obstacles"]

def printable(buf):
    return re.sub(b'[^\x20-\x7e]+', b' | ', buf).decode('latin-1')

for root, dirs, files in os.walk(GAME):
    if 'tl' in root.split(os.sep):
        continue
    for fn in files:
        if not fn.endswith('.rpyc'):
            continue
        p = os.path.join(root, fn)
        raw = io.open(p, 'rb').read()
        data = raw
        try:
            data = zlib.decompress(raw)
        except Exception:
            pass
        for t in terms:
            tb = t.encode('latin-1')
            idx = data.find(tb)
            if idx >= 0:
                print('== %s :: %s' % (fn, t))
                print(printable(data[max(0, idx - 260):idx + 260]))
                print('')
