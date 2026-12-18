# -*- coding: utf-8 -*-
import struct, json, csv

BASE = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn"
LOC = BASE + r"\out\zh-Hans\Game.locres"
EN = json.load(open(BASE + r"\locres_table.json", encoding="utf-8"))
ST = 0x2C65

d = open(LOC, 'rb').read()
def rd(p):
    n = struct.unpack_from('<i', d, p)[0]; p += 4
    if n > 0:
        s = d[p:p+n].decode('utf-8', 'replace').rstrip('\x00'); p += n
    elif n < 0:
        s = d[p:p+(-n)*2].decode('utf-16-le', 'replace').rstrip('\x00'); p += (-n)*2
    else:
        s = ''
    return s, p

p = ST
count = struct.unpack_from('<i', d, p)[0]; p += 4
zh = []
for _ in range(count):
    s, p = rd(p)
    _ = struct.unpack_from('<i', d, p)[0]; p += 4
    zh.append(s)

rows = []
for i in range(count):
    rows.append([i, EN[i].replace('\r\n', '\\n'), zh[i].replace('\r\n', '\\n')])

with open(BASE + r"\翻译对照表.csv", 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['序号', '英文原文', '中文翻译'])
    w.writerows(rows)
print('csv rows', len(rows))
