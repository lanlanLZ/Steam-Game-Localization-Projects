"""Locate mapped EN strings in PC assets: which file / offset / object contain them.
strings_all.json entries are (pos_of_length_field, length, text); text starts at pos+4.
"""
import csv
import json
import os
import struct

BASE = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"
MAP = r"__PROJECT_ROOT__\03_素材与数据\ns_analysis\pc_to_ns_map.tsv"
STRINGS = r"__PROJECT_ROOT__\03_素材与数据\35mm_analysis\strings_all.json"
OUT = r"__PROJECT_ROOT__\04_工具\en_hits.json"


def parse_objtable(path):
    d = open(path, 'rb').read()
    size = len(d)
    meta_size, file_size, version, data_offset = struct.unpack_from('>IIII', d, 0)
    p = 20
    e = d.index(b'\0', p)
    p = (e + 1 + 3) & ~3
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
    objs.sort()
    return d, size, data_offset, objs


def main():
    rows = list(csv.DictReader(open(MAP, encoding='utf-8'), delimiter='\t'))
    mapped = [r for r in rows if r['ns_zh'].strip()]
    print('mapped rows', len(mapped))

    files = {}
    for f in sorted(os.listdir(BASE)):
        fp = os.path.join(BASE, f)
        if not os.path.isfile(fp):
            continue
        if f.startswith('level') or f.endswith('.assets') or f in ('mainData', 'resources.assets'):
            files[f] = parse_objtable(fp)
    print('files', len(files))

    idx = json.load(open(STRINGS, encoding='utf-8'))
    need = {r['pc_text'] for r in mapped}
    lookup = {}
    for f, arr in idx.items():
        for pos, ln, s in arr:
            if s in need:
                lookup.setdefault(s, []).append((f, pos + 4, ln))

    hits, missing = {}, []
    for r in mapped:
        t = r['pc_text']
        if t in lookup:
            hits[t] = sorted(set(lookup[t]))
        else:
            missing.append(r)

    def obj_containing(f, off):
        d, size, data_offset, objs = files[f]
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

    # verify prefixes with corrected convention, find objects
    bad = 0
    allhit = []
    perfile = {}
    for t, occ in hits.items():
        for f, off, ln in occ:
            d = files[f][0]
            pre = struct.unpack_from('<i', d, off - 4)[0]
            if pre != len(t.encode('utf-8')):
                bad += 1
                print('  ! prefix', f, off, pre, len(t.encode('utf-8')), t[:50])
                continue
            obj = obj_containing(f, off)
            allhit.append(dict(text=t, file=f, off=off, length=ln, obj=obj))
            perfile[f] = perfile.get(f, 0) + 1
    print('found strings', len(hits), 'occurrences', len(allhit), 'bad prefix', bad)
    print('missing', len(missing))
    print('per file', sorted(perfile.items(), key=lambda x: -x[1]))

    # direct byte search for missing (only in that row's first_file + fallback all)
    still = []
    for r in missing:
        t = r['pc_text']
        enc = t.encode('utf-8')
        pat = struct.pack('<i', len(enc)) + enc
        found = False
        for f in ([r['first_file']] if r['first_file'] in files else []) + [x for x in files if x != r['first_file']]:
            d = files[f][0]
            i = d.find(pat)
            if i >= 0:
                obj = obj_containing(f, i + 4)
                allhit.append(dict(text=t, file=f, off=i + 4, length=len(enc), obj=obj))
                perfile[f] = perfile.get(f, 0) + 1
                found = True
                break
        if not found:
            still.append(r)
    print('after direct search: missing', len(still), 'total occurrences', len(allhit))
    for r in still[:40]:
        print('  MISS', r['pc_id'], r['first_file'], repr(r['pc_text'][:70]))

    json.dump(dict(hits=allhit, missing=[{k: r[k] for k in ('pc_id', 'category', 'first_file', 'pc_text', 'ns_zh')} for r in still]),
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('saved', OUT)


if __name__ == '__main__':
    main()
