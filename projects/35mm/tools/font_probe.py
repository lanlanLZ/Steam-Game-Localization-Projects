"""List Font (class 128) objects in Unity v9 assets; dump head bytes and printable strings."""
import os
import struct
import sys

BASE = r"__STEAM_DIR__\steamapps\common\35MM\35MM_Data"


def read_meta(f):
    with open(f, 'rb') as fh:
        head = fh.read(20)
        meta_size, file_size, version, data_offset = struct.unpack('>IIII', head[:16])
        fh.seek(20)
        meta = fh.read(meta_size)
    p = 0
    e = meta.index(b'\0', p); p = (e + 1 + 3) & ~3
    p += 4
    type_count = struct.unpack_from('<i', meta, p)[0]; p += 4
    assert type_count == 0, (f, type_count)
    p += 4
    object_count = struct.unpack_from('<i', meta, p)[0]; p += 4
    objs = []
    for _ in range(object_count):
        path_id, byte_start, byte_size, type_id = struct.unpack_from('<iIIi', meta, p)
        class_id, destroyed = struct.unpack_from('<HH', meta, p + 16)
        p += 20
        objs.append(dict(path_id=path_id, byte_start=byte_start, byte_size=byte_size,
                         type_id=type_id, class_id=class_id, destroyed=destroyed))
    return dict(meta_size=meta_size, file_size=file_size, version=version,
                data_offset=data_offset, objs=objs)


def printable(d):
    return ''.join(chr(c) if 32 <= c < 127 else '.' for c in d)


def main():
    targets = sys.argv[1:] or ['sharedassets0.assets', 'sharedassets1.assets']
    for name in targets:
        fp = os.path.join(BASE, name)
        info = read_meta(fp)
        fonts = [o for o in info['objs'] if o['class_id'] == 128]
        print(f'== {name}: objects={len(info["objs"])} fonts={len(fonts)} data_offset={info["data_offset"]}')
        with open(fp, 'rb') as fh:
            for o in fonts:
                fh.seek(info['data_offset'] + o['byte_start'])
                raw = fh.read(o['byte_size'])
                print(f'  pathID={o["path_id"]} size={o["byte_size"]} type_id={o["type_id"]}')
                print('   head:', raw[:120].hex(' '))
                print('   txt :', printable(raw[:200]))
                # search embedded TTF (00 01 00 00 00) or OTTO
                for sig in (b'\x00\x01\x00\x00\x00', b'OTTO', b'ttcf'):
                    i = raw.find(sig)
                    if i >= 0:
                        print(f'   sig {sig!r} at obj+{i}')


if __name__ == '__main__':
    main()
