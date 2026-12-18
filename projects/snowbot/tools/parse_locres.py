import struct, json, sys

d = open(r"__LOCAL_PATH__", "rb").read()
ST = 11365

def rd_str(p):
    n = struct.unpack_from("<i", d, p)[0]
    p += 4
    if n == 0:
        return '', p
    if n > 0:
        raw = d[p:p + n]
        return raw.decode('utf-8', 'replace').rstrip('\x00'), p + n
    raw = d[p:p + (-n) * 2]
    return raw.decode('utf-16-le', 'replace').rstrip('\x00'), p + (-n) * 2

p = ST
count = struct.unpack_from("<i", d, p)[0]
p += 4
table = []
for _ in range(count):
    s, p = rd_str(p)
    table.append(s)

entries = []
p = 0x2E
while p < ST - 4:
    h = struct.unpack_from("<I", d, p)[0]
    ln = struct.unpack_from("<i", d, p + 4)[0]
    if ln <= 0 or ln > 64:
        break
    key = d[p + 8:p + 8 + ln - 1].decode('ascii', 'replace')
    q = p + 8 + ln
    x, idx = struct.unpack_from("<II", d, q)
    entries.append({'hash': h, 'key': key, 'x': x, 'idx': idx})
    p = q + 8

out = {'table_count': count, 'table_len': len(table), 'entries': len(entries), 'end': p,
       'rows': []}
for e in entries:
    i = e['idx']
    out['rows'].append({'key': e['key'], 'idx': i, 'text': table[i] if i < len(table) else None})
json.dump(out, open(r'__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\locres_parsed.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('table', count, 'entries', len(entries), 'end', p, 'ST', ST)
