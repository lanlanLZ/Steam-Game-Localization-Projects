# -*- coding: utf-8 -*-
"""Split code_missing.json keys into translation chunks of ~150."""
import io, os, json

ROOT = r"__WORKSPACE__\scheherazade_cn\data"
SRC = os.path.join(ROOT, "cn_dump", "code_missing.json")
OUT = os.path.join(ROOT, "code_chunks")
os.path.isdir(OUT) or os.makedirs(OUT)

d = json.load(io.open(SRC, encoding='utf-8'))
keys = sorted(d.keys())
per = 150
chunks = [keys[i:i + per] for i in range(0, len(keys), per)]
for i, ch in enumerate(chunks):
    payload = [{"k": k, "f": d[k][0]} for k in ch]
    io.open(os.path.join(OUT, "chunk_%03d.json" % i), 'wb').write(
        json.dumps(payload, ensure_ascii=False, indent=1).encode('utf-8'))

print('chunks=%d keys=%d' % (len(chunks), len(keys)))
