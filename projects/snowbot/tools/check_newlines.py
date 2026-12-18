# -*- coding: utf-8 -*-
import json, struct

base = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn"
en = json.load(open(base + r"\locres_table.json", encoding="utf-8"))
zh_all = {int(k): v for k, v in json.load(open(base + r"\zh_map.json", encoding="utf-8")).items()}

bad = []
for i in sorted(zh_all):
    e = en[i]
    z = zh_all[i]
    z2 = z.replace('\r\n\r\n', '\r\n')
    if e.count('\n') != z2.count('\n'):
        bad.append((i, e.count('\n'), z.count('\n'), z2.count('\n')))
print('after one collapse, mismatches:', len(bad))
for b in bad:
    print('  idx', b)

fixed = 0
for i in sorted(zh_all):
    e = en[i]
    z = zh_all[i]
    z2 = z.replace('\r\n\r\n', '\r\n')
    if z2 != z:
        fixed += 1
print('entries changed by newline fix:', fixed)
