# -*- coding: utf-8 -*-
# 把翻译好的 part_*.json 组装成 Ren'Py 的 tl/chinese/tutorial.rpy
import json, io, os, glob

TL = r'__WORKSPACE__\cn_tl'
OUT = r'__WORKSPACE__\tl\chinese\tutorial_full.rpy'

blocks = json.load(io.open(os.path.join(TL, 'all_blocks.json'), encoding='utf-8'))
zh = {}
missing_files = []
for p in sorted(glob.glob(os.path.join(TL, 'part_*.json'))):
    try:
        data = json.load(io.open(p, encoding='utf-8'))
    except Exception as e:
        missing_files.append((p, 'JSON error: %r' % (e,)))
        continue
    for k, v in data.items():
        zh[k] = v

print('blocks', len(blocks), 'translated', len(zh))


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\r', '').replace('\n', '\\n')


missing = []
lines = [u'# -*- coding: utf-8 -*-',
         u'# Scheherazade 简体中文 —— 教程章节（自动生成，勿手改 id）',
         u'']

for b in blocks:
    t = zh.get(b['id'])
    if not t:
        missing.append(b['id'])
        continue
    who = b['who']
    lines.append(u'translate chinese %s:' % b['id'])
    lines.append(u'')
    lines.append(u'    # %s' % esc(b['en']))
    if who:
        lines.append(u'    %s "%s"' % (who, esc(t)))
    else:
        lines.append(u'    "%s"' % esc(t))
    lines.append(u'')

if not os.path.isdir(os.path.dirname(OUT)):
    os.makedirs(os.path.dirname(OUT))
io.open(OUT, 'w', encoding='utf-8').write(u'\n'.join(lines))

print('missing', len(missing))
print('written', OUT, os.path.getsize(OUT))
for p, e in missing_files:
    print('BAD', p, e)
