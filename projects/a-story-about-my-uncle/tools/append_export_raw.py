# -*- coding: utf-8 -*-
"""Append-style repack for uncompressed UE3 packages (compressionFlags == 0).

The new object data goes to the end of the file and only its export row is
updated, so every other object keeps its offset.
"""
import struct


def build(p0, blob, export_index, out_path):
    data = bytearray(p0.data)
    e = p0.exports[export_index]
    table_off = e['table_off']            # logical == file offset for comp 0
    assert p0.compression_flags == 0
    new_off = len(data)
    data += blob
    # ser_size at +32, ser_off at +36 (see notes in 汉化工作-ASAMU.md)
    struct.pack_into('<i', data, table_off + 32, len(blob))
    struct.pack_into('<i', data, table_off + 36, new_off)
    open(out_path, 'wb').write(bytes(data))
    print('append: export %d -> off %d size %d, file %d' %
          (export_index, new_off, len(blob), len(data)))
    return len(data)
