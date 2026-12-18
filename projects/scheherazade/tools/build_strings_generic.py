# -*- coding: utf-8 -*-
"""Generic strings assembler: python build_strings_generic.py <part_dir> <out.rpy> <header>"""
import io, os, sys, json, glob, re

pdir, out, header = sys.argv[1], sys.argv[2], sys.argv[3]
if not isinstance(header, unicode):
    header = header.decode('utf-8')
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
for pf in sorted(glob.glob(os.path.join(pdir, 'part_*.json'))):
    part = json.load(io.open(pf, encoding='utf-8'))
    for k, v in sorted(part.items()):
        if k in seen or k in existing:
            continue
        seen.add(k)
        pairs.append((k, v))

lines = [u'# %s' % header, u'# entries: %d' % len(pairs), u'']
for i in range(0, len(pairs), 120):
    lines.append(u'translate chinese strings:')
    lines.append(u'')
    for k, v in pairs[i:i + 120]:
        lines.append(u'    old "%s"' % k)
        lines.append(u'    new "%s"' % v)
        lines.append(u'')

io.open(out, 'wb').write(u'\n'.join(lines).encode('utf-8'))
print('written=%d out=%s' % (len(pairs), out))
