# -*- coding: utf-8 -*-
"""Generic validator: python validate_generic.py <chunk_dir> <part_dir> <report>"""
import io, os, sys, json, re, glob

cdir, pdir, report = sys.argv[1], sys.argv[2], sys.argv[3]
out = []
fails = 0

for cf in sorted(glob.glob(os.path.join(cdir, "chunk_*.json"))):
    idx = re.search(r'chunk_(\d+)', cf).group(1)
    pf = os.path.join(pdir, 'part_%s.json' % idx)
    chunk = json.load(io.open(cf, encoding='utf-8'))
    if not os.path.exists(pf):
        out.append(u'part_%s MISSING' % idx)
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
        elif re.search(u'[\u4e00-\u9fff]', v) is None:
            bad.append((k, 'no-cjk'))
        elif k.count('{image=') != v.count('{image='):
            bad.append((k, 'image-tag'))
        elif '"' in v:
            bad.append((k, 'quote'))
    out.append(u'part_%s keys=%d/%d missing=%d extra=%d bad=%d' % (
        idx, len(keys) - len(missing), len(keys), len(missing), len(extra), len(bad)))
    for k, why in bad[:5]:
        out.append(u'    BAD[%s] %s' % (why, k.encode('utf-8')[:90]))
    if missing or extra or bad:
        fails += 1

out.append(u'fails=%d' % fails)
io.open(report, 'w', encoding='utf-8').write(u'\n'.join(out))
print(u'\n'.join(out))
