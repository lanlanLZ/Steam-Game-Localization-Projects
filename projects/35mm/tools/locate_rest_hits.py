"""Locate the remaining (unmapped) PC strings in the ORIGINAL assets and produce hits for the v5 patch."""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_assets as P

BASE = r"__PROJECT_ROOT__/01_原版备份/35MM_Data"
MAP = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis/pc_to_ns_map.tsv"
STRINGS = r"__PROJECT_ROOT__/03_素材与数据/35mm_analysis/strings_all.json"
REST = r"__PROJECT_ROOT__/04_工具/rest_map.json"
OUT = r"__PROJECT_ROOT__/04_工具/rest_hits.json"


def norm(s: str) -> str:
    s = s.replace('\\\\r\\\\n', '\n').replace('\\\\r', '\n').replace('\\\\n', '\n')
    s = s.replace('\r\n', '\n').replace('\r', '\n')
    return ' '.join(s.split()).lower()


def main():
    rest = {int(k): v for k, v in json.load(open(REST, encoding='utf-8')).items()}
    rows = list(csv.DictReader(open(MAP, encoding='utf-8'), delimiter='\t'))
    texts = {int(r['pc_id']): r['pc_text'] for r in rows}
    files = {}
    for f in sorted(os.listdir(BASE)):
        fp = os.path.join(BASE, f)
        if not os.path.isfile(fp):
            continue
        if f.startswith('level') or f.endswith('.assets') or f in ('mainData', 'resources.assets'):
            files[f] = P.parse_sf(open(fp, 'rb').read())
    idx = json.load(open(STRINGS, encoding='utf-8'))
    norm_index = {}
    for f, arr in idx.items():
        if f not in files:
            continue
        for pos, ln, s in arr:
            n = norm(s)
            if n:
                norm_index.setdefault(n, []).append((f, pos, ln, s))
    hits, missing = [], []
    for pc_id, zh in rest.items():
        inv = texts.get(pc_id, '')
        t = inv.replace('""', '"')
        n = norm(t)
        cand = norm_index.get(n)
        if not cand:
            for k, v in norm_index.items():
                if len(n) > 40 and (k.startswith(n[:40]) or n.startswith(k[:40])):
                    cand = v
                    break
        if not cand:
            missing.append((pc_id, inv[:60]))
            continue
        for f, pos, ln, raw in cand:
            do = files[f]['data_off']
            off = pos + 4
            obj = None
            for o in files[f]['objs']:
                a = do + o['byte_start']
                if a <= off < a + o['byte_size']:
                    obj = (a, a + o['byte_size'], o['path_id'], o['class_id'], o['type_id'])
                    break
            if obj is None:
                continue
            if obj[3] not in (132, 102, 114, 1):
                continue
            hits.append(dict(pc_id=pc_id, text_inv=inv, raw=raw, file=f, pos=pos, off=off,
                             length=ln, zh=zh, obj=obj))
    print('located pc_ids', len({h['pc_id'] for h in hits}), '/', len(rest), 'hits', len(hits))
    from collections import Counter
    print('per file', Counter(h['file'] for h in hits).most_common())
    print('per class', Counter(h['obj'][3] for h in hits).most_common())
    for m in missing:
        print('  MISS', m[0], repr(m[1]))
    json.dump(hits, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('saved', OUT)


if __name__ == '__main__':
    main()
