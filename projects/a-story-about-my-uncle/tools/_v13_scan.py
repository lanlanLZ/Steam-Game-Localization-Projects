# -*- coding: utf-8 -*-
import json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
LOC = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\Localization\INT\ASAMU.int'

raw = open(LOC, 'rb').read()
t = raw[2:].decode('utf-16-le') if raw.startswith(b'\xff\xfe') else raw.decode('utf-16-le')
cur = {}
sec = None
order = []
for line in t.split('\n'):
    line = line.rstrip('\r')
    m = re.match(r'^\s*\[(.+?)\]\s*$', line)
    if m:
        sec = m.group(1); continue
    m = re.match(r'^\s*([A-Za-z0-9_\[\]]+)="(.*)"\s*$', line)
    if m:
        cur[(sec, m.group(1))] = m.group(2)
        order.append((sec, m.group(1), m.group(2)))

en = json.load(open(os.path.join(HERE, '..', 'work', 'strings_en.json'), encoding='utf-8'))
ui = [x for x in en['ui'] if x['file'] == 'ASAMU.int']

out = []
def has_cjk(s):
    return any('\u4e00' <= c <= '\u9fff' for c in s)

untranslated = []
translated = []
missing = []
for x in ui:
    k = (x['section'], x['key'])
    ev = x['value'].strip('"')
    if k not in cur:
        missing.append(x)
        continue
    cv = cur[k]
    if cv == ev and not has_cjk(cv):
        untranslated.append((x['section'], x['key'], ev))
    else:
        translated.append((x['section'], x['key'], ev, cv))

with open(os.path.join(HERE, '..', 'work', '_scan.txt'), 'w', encoding='utf-8') as f:
    f.write('TOTAL ui=%d  int_keys=%d\n' % (len(ui), len(cur)))
    f.write('untranslated=%d translated=%d missing=%d\n\n' % (len(untranslated), len(translated), len(missing)))
    f.write('=== UNTRANSLATED ===\n')
    for s, k, v in untranslated:
        f.write('[%s] %s = %s\n' % (s, k, v))
    f.write('\n=== MISSING IN INT ===\n')
    for x in missing:
        f.write('[%s] %s = %s\n' % (x['section'], x['key'], x['value']))
    f.write('\n=== ALREADY TRANSLATED ===\n')
    for s, k, ev, cv in translated:
        f.write('[%s] %s | EN: %s | ZH: %s\n' % (s, k, ev, cv))
print('ok')
