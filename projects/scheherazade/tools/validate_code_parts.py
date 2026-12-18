# -*- coding: utf-8 -*-
"""Validate translated code-string parts against their chunks."""
import io, os, json, re, glob

ROOT = r"__WORKSPACE__\scheherazade_cn\data"
cdir = os.path.join(ROOT, "code_chunks")
pdir = os.path.join(ROOT, "code_parts")
out = []
fails = 0

for cf in sorted(glob.glob(os.path.join(cdir, "chunk_*.json"))):
    idx = re.search(r'chunk_(\d+)', cf).group(1)
    pf = os.path.join(pdir, 'part_%s.json' % idx)
    chunk = json.load(io.open(cf, encoding='utf-8'))
    if not os.path.exists(pf):
        out.append('part_%s MISSING' % idx)
        fails += 1
        continue
    part = json.load(io.open(pf, encoding='utf-8'))
    keys = [c['k'] for c in chunk]
    missing = [k for k in keys if k not in part]
    extra = [k for k in part if k not in set(keys)]
    bad = []
    for k in keys:
        if k not in part:
            continue
        v = part[k]
        if not v.strip():
            bad.append((k, 'empty'))
            continue
        if re.search(u'[\u4e00-\u9fff]', v) is None:
            bad.append((k, 'no-cjk'))
            continue
        for tag in ('{color=', '{/color}', '{i}', '{/i}', '{b}', '{/b}', '{size=-1}', '{size=-2}'):
            if k.count(tag) != v.count(tag):
                bad.append((k, 'tag ' + tag))
                break
        if k.count('\\n') != v.count('\\n'):
            bad.append((k, 'nl'))
        if '"' in v or ('\\' in v.replace('\\n', '')):
            bad.append((k, 'quote/backslash'))
    line = 'part_%s keys=%d/%d missing=%d extra=%d bad=%d' % (
        idx, len(keys) - len(missing), len(keys), len(missing), len(extra), len(bad))
    out.append(line)
    for k, why in bad[:5]:
        out.append('    BAD[%s] %s' % (why, k.encode('utf-8')[:90]))
    if missing or extra or bad:
        fails += 1

summary = 'fails=%d' % fails
out.append(summary)
txt = u'\n'.join(out)
io.open(os.path.join(ROOT, 'code_validate.txt'), 'w', encoding='utf-8').write(txt)
print('\n'.join(out))
