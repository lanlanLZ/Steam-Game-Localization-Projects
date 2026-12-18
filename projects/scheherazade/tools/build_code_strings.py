# -*- coding: utf-8 -*-
"""Assemble translated code strings into a Ren'Py `translate chinese strings:` file."""
import io, os, json, glob, re

ROOT = r"__WORKSPACE__\scheherazade_cn"
PDIR = os.path.join(ROOT, "data", "code_parts")
OUT = os.path.join(ROOT, "data", "tl", "strings_code.rpy")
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

pairs = []
seen = set()
for pf in sorted(glob.glob(os.path.join(PDIR, 'part_*.json'))):
    part = json.load(io.open(pf, encoding='utf-8'))
    for k, v in sorted(part.items()):
        if k in seen:
            continue
        seen.add(k)
        if k in existing:
            continue
        pairs.append((k, v))

lines = [u'# 代码内嵌界面文本（tooltip / 灵感 / 障碍）——由 build_code_strings.py 生成',
         u'# entries: %d' % len(pairs), u'']
chunk = 120
for i in range(0, len(pairs), chunk):
    lines.append(u'translate chinese strings:')
    lines.append(u'')
    for k, v in pairs[i:i + chunk]:
        lines.append(u'    old "%s"' % k)
        lines.append(u'    new "%s"' % v)
        lines.append(u'')

io.open(OUT, 'wb').write(u'\n'.join(lines).encode('utf-8'))
print('written=%d existing_skipped=%d out=%s' % (len(pairs), len(seen) - len(pairs), OUT))
