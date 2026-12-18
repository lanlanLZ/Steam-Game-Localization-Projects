# -*- coding: utf-8 -*-
"""Extract display strings embedded in compiled story code (tooltips,
Inspirations, Obstacle/ObstacleChoice descriptions) and report which are
missing from the installed tl files.

Output: data/cn_dump/code_strings.json  {text: [file,...]}
        data/cn_dump/code_missing.json {text: [file,...]}
"""
import io, os, re, json, zlib

GAME = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"
TL = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese"
ROOT = r"__WORKSPACE__\scheherazade_cn\data\cn_dump"

PATTERNS = [
    re.compile(r'tooltip\s*=\s*"((?:[^"\\]|\\.)*)"'),
    re.compile(r'Inspirations\(\s*"[^"]*"\s*,\s*\d+\s*,\s*"((?:[^"\\]|\\.)*)"'),
    re.compile(r'ObstacleChoice\(\s*"[^"]*"\s*,\s*"((?:[^"\\]|\\.)*)"'),
    re.compile(r'Obstacle\(\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"'),
]

found = {}
for root, dirs, files in os.walk(GAME):
    parts = root.split(os.sep)
    if 'tl' in parts:
        continue
    for fn in files:
        if not fn.endswith('.rpyc'):
            continue
        p = os.path.join(root, fn)
        data = io.open(p, 'rb').read()
        try:
            data = zlib.decompress(data)
        except Exception:
            pass
        s = data.decode('latin-1')
        for pat in PATTERNS:
            for m in pat.finditer(s):
                for g in m.groups():
                    if g is None:
                        continue
                    try:
                        txt = g.encode('latin-1').decode('utf-8')
                    except Exception:
                        continue
                    if not re.search(r'[A-Za-z]', txt):
                        continue
                    found.setdefault(txt, set()).add(fn)

old_re = re.compile(r'^\s*old\s+"(.*)"\s*$')
olds = set()
for fn in os.listdir(TL):
    if not fn.endswith('.rpy'):
        continue
    with io.open(os.path.join(TL, fn), encoding='utf-8') as f:
        for line in f:
            m = old_re.match(line.rstrip('\n'))
            if m:
                olds.add(m.group(1))

missing = {k: sorted(v) for k, v in found.items() if k not in olds}
allmap = {k: sorted(v) for k, v in found.items()}

io.open(os.path.join(ROOT, 'code_strings.json'), 'wb').write(
    json.dumps(allmap, ensure_ascii=False, sort_keys=True).encode('utf-8'))
io.open(os.path.join(ROOT, 'code_missing.json'), 'wb').write(
    json.dumps(missing, ensure_ascii=False, sort_keys=True, indent=1).encode('utf-8'))
print('found=%d missing=%d' % (len(allmap), len(missing)))
