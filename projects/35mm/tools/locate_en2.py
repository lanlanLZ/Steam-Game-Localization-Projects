"""Locate mapped EN strings in PC assets using normalized matching (handles real vs literal CRLF,
leading/trailing whitespace variants). Outputs enriched hit list with actual raw string bytes."""
import csv
import json
import os
import struct

BASE = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"
MAP = r"__PROJECT_ROOT__\03_素材与数据\ns_analysis\pc_to_ns_map.tsv"
STRINGS = r"__PROJECT_ROOT__\03_素材与数据\35mm_analysis\strings_all.json"
OUT = r"__PROJECT_ROOT__\04_工具\en_hits2.json"


def norm(s: str) -> str:
    s = s.replace('\\r\\n', '\n').replace('\\r', '\n').replace('\\n', '\n')
    s = s.replace('\r\n', '\n').replace('\r', '\n')
    return ' '.join(s.split())  # collapse all whitespace incl newlines


def parse_objtable(path):
    d = open(path, 'rb').read()
    strt, meta_size, = 0, struct.unpack_from('>I', d, 0)[0]
    version, data_offset = struct.unpack_from('>I', d, 8)[0], struct.unpack_from('>I', d, 12)[0]
    p = 20
    e = d.index(b'\0', p); p = (e + 1 + 3) & ~3
    p += 4
    type_count = struct.unpack_from('<i', d, p)[0]; p += 4
    if type_count != 0:
        raise SystemExit(f'{path}: type_count={type_count}')
    p += 4
    object_count = struct.unpack_from('<i', d, p)[0]; p += 4
    objs = []
    for _ in range(object_count):
        path_id, byte_start, byte_size, type_id = struct.unpack_from('<iIIi', d, p)
        class_id, destroyed = struct.unpack_from('<HH', d, p + 16)
        p += 20
        a = data_offset + byte_start
        objs.append((a, a + byte_size, path_id, class_id, type_id))
    objs.sort(key=lambda x: x[0])
    return d, objs


def obj_containing(objs, off):
    lo, hi = 0, len(objs) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        a, b, pid, cid, tid = objs[mid]
        if off < a:
            hi = mid - 1
        elif off >= b:
            lo = mid + 1
        else:
            return (pid, cid, tid, a, b)
    return None


def main():
    rows = list(csv.DictReader(open(MAP, encoding='utf-8'), delimiter='\t'))
    mapped = [r for r in rows if r['ns_zh'].strip()]

    files = {}
    for f in sorted(os.listdir(BASE)):
        fp = os.path.join(BASE, f)
        if not os.path.isfile(fp):
            continue
        if f.startswith('level') or f.endswith('.assets') or f in ('mainData', 'resources.assets'):
            files[f] = parse_objtable(fp)
    print('files', len(files))

    idx = json.load(open(STRINGS, encoding='utf-8'))
    norm_index = {}
    for f, arr in idx.items():
        d = files[f][0]
        for pos, ln, s in arr:
            n = norm(s)
            if not n:
                continue
            norm_index.setdefault(n, []).append((f, pos, ln, s))

    allhit = []
    missing = []
    for r in mapped:
        n = norm(r['pc_text'])
        cand = norm_index.get(n)
        if not cand:
            missing.append(r)
            continue
        for f, pos, ln, raw in cand:
            off = pos + 4
            objs = files[f][1]
            obj = obj_containing(objs, off)
            if obj is None:
                print('  ! string not inside any object:', f, off, repr(raw[:40]))
                continue
            allhit.append(dict(pc_id=int(r['pc_id']), text_inv=r['pc_text'], raw=raw, file=f,
                               pos=pos, off=off, length=ln, zh=r['ns_zh'], obj=obj))
    print('matched mapped rows', len({h['pc_id'] for h in allhit}), '/', len(mapped), 'missing', len(missing))
    print('occurrences', len(allhit))
    from collections import Counter
    print('per file', Counter(h['file'] for h in allhit).most_common())
    for r in missing[:20]:
        print('  MISS', r['pc_id'], r['first_file'], repr(r['pc_text'][:60]))

    # whitespace/CRLF variants among raw vs inventory
    var = Counter()
    for h in allhit:
        raw, inv = h['raw'], h['text_inv']
        tag = []
        if raw != inv:
            if raw.strip() != inv.strip():
                tag.append('core-diff')
            if raw.startswith(' ') and not inv.startswith(' '):
                tag.append('lead-space')
            if raw.endswith('\n') and not inv.endswith('\n') and not inv.endswith('\\n'):
                tag.append('trail-nl')
            if raw.endswith(' ') and not inv.endswith(' '):
                tag.append('trail-space')
            if '\r\n' in raw and '\\r\\n' in inv:
                tag.append('real-crlf')
        var[tuple(tag)] += 1
    print('variant stats', var.most_common(10))

    # check zh vs raw ending formats for later reconstruction
    json.dump(allhit, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('saved', OUT)


if __name__ == '__main__':
    main()
