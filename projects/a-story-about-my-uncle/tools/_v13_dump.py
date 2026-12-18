# -*- coding: utf-8 -*-
import json, os, re, io
HERE = os.path.dirname(os.path.abspath(__file__))
raw = open(os.path.join(HERE, '..', 'work', 'ASAMU_v13.int'), 'rb').read()
text = raw[2:].decode('utf-16-le')
pairs = {}
for line in text.split('\n'):
    m = re.match(r'^\s*([A-Za-z0-9_\[\]]+)="(.*)"$', line)
    if m:
        pairs[m.group(1)] = m.group(2)
en = json.load(open(os.path.join(HERE, '..', 'work', 'strings_en.json'), encoding='utf-8'))
enmap = {e['key']: e['value'].strip('"') for e in en['ui'] if e['file'].upper().endswith('ASAMU.INT')}
out = io.open(os.path.join(HERE, '..', 'work', '_v13_dump.txt'), 'w', encoding='utf-8')
for k in ['MenuTitleLanguageLabel', 'ContinueBtnLabel', 'LanguageTooltip', 'MenuTitleASAMULabel']:
    out.write('%s\n  EN=%r\n  ZH=%r\n' % (k, enmap.get(k), pairs.get(k)))
out.write('\n=== all keys/value pairs ===\n')
for k, v in pairs.items():
    out.write('%-42s %s\n' % (k, v))
out.close()
print('ok', len(pairs))
