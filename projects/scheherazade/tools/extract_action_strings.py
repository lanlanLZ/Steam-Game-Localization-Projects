# -*- coding: utf-8 -*-
"""Extract Action(name, desc) display strings from compiled map scripts."""
import io, os, re, json, zlib

GAME = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"
TL = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese"
ROOT = r"__WORKSPACE__\scheherazade_cn\data\cn_dump"

pat = re.compile(r'Action\(\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"')
found = {}
for root, dirs, files in os.walk(GAME):
    if 'tl' in root.split(os.sep):
        continue
    for fn in files:
        if not fn.endswith('.rpyc'):
            continue
        if not fn.endswith('_map.rpyc'):
            continue
        data = io.open(os.path.join(root, fn), 'rb').read()
        try:
            data = zlib.decompress(data)
        except Exception:
            pass
        s = data.decode('latin-1')
        for m in pat.finditer(s):
            for g in m.groups():
                try:
                    txt = g.encode('latin-1').decode('utf-8')
                except Exception:
                    continue
                if re.search(r'[A-Za-z]', txt):
                    found.setdefault(txt, set()).add(fn)

old_re = re.compile(r'^\s*old\s+"(.*)"\s*$')
olds = set()
for fn in os.listdir(TL):
    if fn.endswith('.rpy'):
        with io.open(os.path.join(TL, fn), encoding='utf-8') as f:
            for line in f:
                m = old_re.match(line.rstrip('\n'))
                if m:
                    olds.add(m.group(1))

missing = {k: sorted(v) for k, v in found.items() if k not in olds}
io.open(os.path.join(ROOT, 'action_strings.json'), 'wb').write(
    json.dumps({k: sorted(v) for k, v in found.items()}, ensure_ascii=False, sort_keys=True, indent=1).encode('utf-8'))
io.open(os.path.join(ROOT, 'action_missing.json'), 'wb').write(
    json.dumps(missing, ensure_ascii=False, sort_keys=True, indent=1).encode('utf-8'))
print('found=%d missing=%d' % (len(found), len(missing)))
