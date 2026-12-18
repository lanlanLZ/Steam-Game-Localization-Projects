# -*- coding: utf-8 -*-
# 从 dump.json 抽出 tutorial.rpy 的 540 个翻译块，拆成若干 chunk 供翻译。
import json, io, os

DUMP = r'__WORKSPACE__\cn_dump\dump.json'
OUT = r'__WORKSPACE__\cn_tl'
CHUNK = 60

d = json.load(io.open(DUMP, encoding='utf-8'))
tb = [f for f in d['files'] if f['file'] == 'tutorial.rpy'][0]

blocks = []
for b in tb['blocks']:
    code = b['codes'][0]
    # 找第一个引号，区分 who 与正文；who 可能是 'Boy' 这种带引号的名字
    i = code.find('"')
    who = code[:i].strip()
    text = code[i:]
    if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
        text = text[1:-1]
    blocks.append({u'id': b['id'], u'who': who, u'en': text})

if not os.path.isdir(OUT):
    os.makedirs(OUT)

n = 0
for i in range(0, len(blocks), CHUNK):
    n += 1
    part = blocks[i:i + CHUNK]
    p = os.path.join(OUT, 'chunk_%02d.json' % n)
    io.open(p, 'w', encoding='utf-8').write(json.dumps(part, ensure_ascii=False, indent=1))

io.open(os.path.join(OUT, 'all_blocks.json'), 'w', encoding='utf-8').write(
    json.dumps(blocks, ensure_ascii=False, indent=1))

print('chunks', n, 'blocks', len(blocks), 'chars', sum(len(b['en']) for b in blocks))
print('who', sorted(set(b['who'] for b in blocks)))
