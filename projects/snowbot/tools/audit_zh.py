# -*- coding: utf-8 -*-
import json, re, importlib.util

base = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn"
en = json.load(open(base + r"\locres_table.json", encoding="utf-8"))

ZH = {int(k): v for k, v in json.load(open(base + r"\zh_map.json", encoding="utf-8")).items()}

cjk = re.compile(r'[\u4e00-\u9fff]')
issues = []
rows = []

for i, e in enumerate(en):
    zh = ZH.get(i)
    flags = []
    if zh is None:
        flags.append('MISSING')
        zh = ''
    else:
        if not cjk.search(zh):
            flags.append('NO-CJK')
        # placeholders
        for pat in [r'\(\?s\)\^\*\$', r'<[^>]+>', r'\d+']:
            a = sorted(re.findall(pat, e)); b = sorted(re.findall(pat, zh))
            if a != b:
                flags.append('PLACEHOLDER')
                break
        # newlines
        if e.count('\n') != zh.count('\n'):
            flags.append('NEWLINE(%d->%d)' % (e.count('\n'), zh.count('\n')))
        # quotes
        for q in ['"RMB"', '"wasd"', '"E"', '"Q"', '"LMB"', '"space"']:
            if q in e and q.replace('"', '') not in zh and q.replace('"', '').lower() not in zh.lower():
                flags.append('KEY-' + q.strip('"'))
    rows.append((i, e, zh, ','.join(flags)))
    if flags:
        issues.append((i, e, zh, flags))

out = []
for i, e, zh, f in rows:
    out.append('--- [%d] %s' % (i, f if f else ''))
    out.append('EN: ' + e.replace('\r', '\\r').replace('\n', '\\n'))
    out.append('ZH: ' + zh.replace('\r', '\\r').replace('\n', '\\n'))
open(base + r"\audit_pairs.txt", 'w', encoding='utf-8').write('\n'.join(out))

print('total', len(rows), 'issues', len(issues))
for i, e, zh, f in issues:
    print(i, f, '|', e[:60].replace('\n', ' '), '=>', zh[:40])

