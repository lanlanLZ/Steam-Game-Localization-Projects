# -*- coding: utf-8 -*-
"""Re-check stats literals against tl 'old' keys, with escape normalisation.

stats.rpyc literals are source text: "\\n" (two chars) and "\\\"" appear as-is.
Runtime strings use real newlines/quotes, so compare normalised forms too.
Writes data/cn_dump/stats_missing2.txt (genuinely missing) and prints counts.
"""
import io, os, re, json

ROOT = r"__WORKSPACE__\scheherazade_cn"
TLDIR = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese"
OUT = os.path.join(ROOT, "data", "cn_dump", "stats_missing2.txt")

old_re = re.compile(r'^\s*old\s+"(.*)"\s*$')


def unescape(s):
    s = s.replace('\\\\', '\\')
    s = s.replace('\\n', '\n')
    s = s.replace('\\t', '\t')
    s = s.replace('\\"', '"')
    s = s.replace("\\'", "'")
    return s


olds = set()
for fn in os.listdir(TLDIR):
    if not fn.endswith('.rpy'):
        continue
    with io.open(os.path.join(TLDIR, fn), encoding='utf-8') as f:
        for line in f:
            m = old_re.match(line.rstrip('\n'))
            if m:
                olds.add(m.group(1))

raw = io.open(os.path.join(ROOT, "data", "cn_dump", "stats_missing.txt"),
              encoding='utf-8').read().split('\n')

missing = []
for line in raw:
    if not line.strip():
        continue
    m = re.match(r'^(\d+)\|(.*)$', line)
    if not m:
        continue
    text = m.group(2)
    n = unescape(text)
    if text in olds or n in olds or n.strip() in olds:
        continue
    missing.append(n)

with io.open(OUT, 'w', encoding='utf-8') as f:
    for t in missing:
        f.write(t.replace('\n', '\\n') + '\n')

print('olds=%d genuine_missing=%d' % (len(olds), len(missing)))
