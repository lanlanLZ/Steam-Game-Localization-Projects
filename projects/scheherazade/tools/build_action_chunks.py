# -*- coding: utf-8 -*-
"""Split action_missing.json into chunks of 140."""
import io, os, json

ROOT = r"__WORKSPACE__\scheherazade_cn\data"
SRC = os.path.join(ROOT, "cn_dump", "action_missing.json")
OUT = os.path.join(ROOT, "action_chunks")
os.path.isdir(OUT) or os.makedirs(OUT)

d = json.load(io.open(SRC, encoding='utf-8'))
keys = sorted(d.keys())
per = 140
chunks = [keys[i:i + per] for i in range(0, len(keys), per)]
for i, ch in enumerate(chunks):
    payload = [{"k": k, "f": d[k][0]} for k in ch]
    io.open(os.path.join(OUT, "chunk_%03d.json" % i), 'wb').write(
        json.dumps(payload, ensure_ascii=False, indent=1).encode('utf-8'))
print('chunks=%d keys=%d' % (len(chunks), len(keys)))
