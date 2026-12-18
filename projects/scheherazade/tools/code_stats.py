# -*- coding: utf-8 -*-
import io, json, collections, re
ROOT = r"__WORKSPACE__\scheherazade_cn\data\cn_dump"
d = json.load(io.open(ROOT + r"\code_missing.json", encoding='utf-8'))
byfile = collections.Counter()
for k, files in d.items():
    byfile[files[0]] += 1
print('files=%d items=%d' % (len(byfile), len(d)))
for f, n in byfile.most_common(25):
    print('%5d  %s' % (n, f))
lens = sorted(len(k) for k in d)
print('len min/med/max', lens[0], lens[len(lens)//2], lens[-1])
short = [k for k in d if len(k) < 60]
print('short(<60)=%d long(>=60)=%d' % (len(short), len(d) - len(short)))
for k in short[:15]:
    print('  -', k.encode('utf-8')[:100])
