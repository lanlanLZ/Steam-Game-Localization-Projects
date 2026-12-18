# -*- coding: utf-8 -*-
"""Assemble action translations into data/tl/strings_action.rpy."""
import io, os, json, glob, re

ROOT = r"__WORKSPACE__\scheherazade_cn"
PDIR = os.path.join(ROOT, "data", "action_parts")
OUT = os.path.join(ROOT, "data", "tl", "strings_action.rpy")
TLDIR = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese"

old_re = re.compile(r'^\s*old\s+"(.*)"\s*$')
existing = set()
for fn in os.listdir(TLDIR):
    if fn.endswith('.rpy'):
        with io.open(os.path.join(TLDIR, fn), encoding='utf-8') as f:
            for line in f:
                m = old_re.match(line.rstrip('\n'))
                if m:
                    existing.add(m.group(1))

pairs, seen = [], set()
for pf in sorted(glob.glob(os.path.join(PDIR, 'part_*.json'))):
    part = json.load(io.open(pf, encoding='utf-8'))
    for k, v in sorted(part.items()):
        if k in seen or k in existing:
            continue
        seen.add(k)
        pairs.append((k, v))

lines = [u'# 地图行动条目（Action 名称/提示语）——由 build_action_strings.py 生成',
         u'# entries: %d' % len(pairs), u'']
for i in range(0, len(pairs), 120):
    lines.append(u'translate chinese strings:')
    lines.append(u'')
    for k, v in pairs[i:i + 120]:
        lines.append(u'    old "%s"' % k)
        lines.append(u'    new "%s"' % v)
        lines.append(u'')

io.open(OUT, 'wb').write(u'\n'.join(lines).encode('utf-8'))
print('written=%d out=%s' % (len(pairs), OUT))
