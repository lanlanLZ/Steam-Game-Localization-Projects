import struct, json

d = open(r"__LOCAL_PATH__", "rb").read()
ST = 0x2C65

def read_entry_list(p, count):
    out = []
    for _ in range(count):
        n = struct.unpack_from("<i", d, p)[0]; p += 4
        if n > 0:
            s = d[p:p + n].decode('utf-8', 'replace').rstrip('\x00'); p += n
        elif n < 0:
            s = d[p:p + (-n) * 2].decode('utf-16-le', 'replace').rstrip('\x00'); p += (-n) * 2
        else:
            s = ''
        x = struct.unpack_from("<i", d, p)[0]; p += 4
        out.append((s, x))
    return out, p

p = ST
count = struct.unpack_from("<i", d, p)[0]; p += 4
table, p = read_entry_list(p, count)

entries = []
q = 0x2E
while q < ST:
    h = struct.unpack_from("<I", d, q)[0]
    ln = struct.unpack_from("<i", d, q + 4)[0]
    if ln <= 0 or ln > 64:
        break
    key = d[q + 8:q + 8 + ln - 1].decode('ascii', 'replace')
    r = q + 8 + ln
    x, idx = struct.unpack_from("<II", d, r)
    entries.append({'hash': h, 'key': key, 'x': x, 'idx': idx})
    q = r + 8

print('entries', len(entries), 'table', len(table), 'end', hex(p), 'file', hex(len(d)))
rows = []
for e in entries:
    rows.append({'key': e['key'], 'idx': e['idx'], 'text': table[e['idx']][0] if e['idx'] < len(table) else None})
json.dump(rows, open(r'__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\locres_rows.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump([t[0] for t in table], open(r'__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\locres_table.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('distinct idx used', len(set(e['idx'] for e in entries)))
print('sample:')
for r in rows[:6]:
    print(' ', r['key'], '->', (r['text'] or '')[:60])
