# -*- coding: utf-8 -*-
import json, os, re, sys
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\fonttools_pkg')
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
raw = open(os.path.join(HERE, '..', 'work', 'ASAMU_v13.int'), 'rb').read()
text = raw[2:].decode('utf-16-le')
pairs = {}
for line in text.split('\n'):
    m = re.match(r'^\s*([A-Za-z0-9_\[\]]+)="(.*)"$', line)
    if m:
        pairs[m.group(1)] = m.group(2)
print('keys in staged .int:', len(pairs))

en = json.load(open(os.path.join(HERE, '..', 'work', 'strings_en.json'), encoding='utf-8'))
enmap = {}
for e in en['ui']:
    if e['file'].upper().endswith('ASAMU.INT'):
        enmap[e['key']] = e['value'].strip('"')

same = [k for k, v in pairs.items() if k in enmap and v == enmap[k]]
cn = [k for k, v in pairs.items() if re.search(r'[\u4e00-\u9fff]', v)]
print('chinese values:', len(cn), '| identical to EN:', len(same))
print('identical keys:', same)

f = TTFont(os.path.join(HERE, '..', 'work', 'v13_pad.ttf'))
cmap = f.getBestCmap()
used = {c for v in pairs.values() for c in v if ord(c) > 0x2000}
miss = sorted(c for c in used if ord(c) not in cmap)
print('pad.ttf glyphs:', len(cmap), '| use chars:', len(used), '| missing in font:', miss)
bad = [hex(ord(c)) for c in used if ord(c) - 0x20 >= 65504]
print('out of index range:', bad)

for k in ['WorkshopTitleLabel', 'UNLOCKABLES', 'INPUT OPTIONS', 'BeamColorLabel']:
    if k in pairs:
        print(k, '=', pairs[k])
print('--- samples ---')
for k in list(pairs)[:6]:
    print(k, '=', pairs[k])
