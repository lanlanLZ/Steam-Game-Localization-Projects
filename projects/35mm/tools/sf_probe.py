"""Probe Unity 4.6 (SerializedFile v9) .assets files: header, metadata, object table, data layout."""
import struct
import sys
import os

BASE = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"


def be32(d, o):
    return struct.unpack_from('>I', d, o)[0]


def parse(path, verbose=False):
    d = open(path, 'rb').read()
    size = len(d)
    meta_size, file_size, version, data_offset = struct.unpack_from('>IIII', d, 0)
    endian = d[16]
    assert version == 9, (path, version)
    assert file_size == size, (path, file_size, size)
    # metadata starts at 20
    p = 20
    # unity version cstr
    e = d.index(b'\0', p)
    unity = d[p:e].decode('ascii', 'replace')
    p = (e + 1 + 3) & ~3
    platform = struct.unpack_from('<i', d, p)[0]; p += 4
    type_count = struct.unpack_from('<i', d, p)[0]; p += 4
    assert type_count == 0, (path, 'type_count', type_count)
    big_id = struct.unpack_from('<i', d, p)[0]; p += 4
    object_count = struct.unpack_from('<i', d, p)[0]; p += 4
    entries = []
    for i in range(object_count):
        path_id, byte_start, byte_size, type_id = struct.unpack_from('<iIIi', d, p)
        class_id, is_destroyed = struct.unpack_from('<HH', d, p + 16)
        p += 20
        entries.append(dict(path_id=path_id, byte_start=byte_start, byte_size=byte_size,
                            type_id=type_id, class_id=class_id, is_destroyed=is_destroyed))
    # externals
    ext_count = struct.unpack_from('<i', d, p)[0]; p += 4
    externals = []
    for _ in range(ext_count):
        e = d.index(b'\0', p); temp = d[p:e].decode('ascii', 'replace'); p = (e + 1 + 3) & ~3
        guid = d[p:p + 16]; p += 16
        typ = struct.unpack_from('<i', d, p)[0]; p += 4
        e = d.index(b'\0', p); pathstr = d[p:e].decode('ascii', 'replace'); p = (e + 1 + 3) & ~3
        externals.append((temp, typ, pathstr))
    # userInformation (version >= 5)
    e = d.index(b'\0', p); userinfo = d[p:e].decode('ascii', 'replace'); p = (e + 1 + 3) & ~3
    if p != 20 + meta_size:
        print(f'  !! metadata parse end {p} != {20 + meta_size}')
    # data area checks
    data_size = size - data_offset
    tot = 0
    bad = []
    gaps = []
    entries_sorted = sorted(entries, key=lambda x: x['byte_start'])
    pos = 0
    for en in entries_sorted:
        if en['byte_start'] > pos:
            gaps.append((pos, en['byte_start'] - pos))
            pos = en['byte_start']
        if en['byte_start'] != pos:
            bad.append((en['path_id'], en['byte_start'], pos))
        end = en['byte_start'] + en['byte_size']
        if end > data_size:
            bad.append((en['path_id'], 'overflow', end, data_size))
        pos = (end + 7) & ~7
        tot += en['byte_size']
    tail = data_size - pos
    print(f'{os.path.basename(path):20s} size={size:12,d} meta={meta_size:8,d} dataoff={data_offset:8,d} '
          f'objects={object_count:5d} data={data_size:12,d} objs_bytes={tot:12,d} gaps={len(gaps)} '
          f'tail={tail} bad={len(bad)} ext={ext_count} platform={platform} unity={unity}')
    if verbose:
        if gaps[:5]:
            print('   gaps', gaps[:5])
        if bad[:5]:
            print('   bad', bad[:5])
        print('   externals', [x[2] for x in externals])
        print('   first objs', [(e['path_id'], e['byte_start'], e['byte_size'], e['class_id']) for e in entries_sorted[:5]])
    return entries


if __name__ == '__main__':
    files = sorted(os.listdir(BASE))
    targets = [f for f in files if f.endswith('.assets') or f in ('mainData',)]
    for f in targets:
        parse(os.path.join(BASE, f), verbose=('-v' in sys.argv))
