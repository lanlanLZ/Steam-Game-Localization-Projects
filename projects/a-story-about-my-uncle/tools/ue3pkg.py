"""Minimal UE3 (UDK v868) package reader: summary, chunks, names, imports, exports."""
import struct, zlib, os, sys

TAG = 0x9E2A83C1


class Pkg:
    def __init__(self, path):
        self.path = path
        self.data = open(path, 'rb').read()
        self.size = len(self.data)
        self._parse_summary()

    # ---------- helpers ----------
    def u32(self, off):
        return struct.unpack_from('<I', self.data, off)[0]

    def i32(self, off):
        return struct.unpack_from('<i', self.data, off)[0]

    def fstring(self, off, ansi=True):
        n = self.i32(off)
        if n == 0:
            return '', off + 4
        if n < 0:  # unicode
            n = -n
            s = self.data[off + 4: off + 4 + n * 2]
            try:
                txt = s.decode('utf-16-le', 'replace')
            except Exception:
                txt = repr(s)
            return txt.split('\0')[0], off + 4 + n * 2
        s = self.data[off + 4: off + 4 + n]
        return s.split(b'\0')[0].decode('latin-1'), off + 4 + n

    # ---------- summary ----------
    def _parse_summary(self):
        d = self.data
        self.tag = self.u32(0)
        self.version = self.u32(4)
        self.file_version = self.version & 0xFFFF
        self.licensee = self.version >> 16
        o = 8
        self.headers_size = self.i32(o); o += 4
        self.package_group, o = self.fstring(o)
        self.package_flags = self.u32(o); o += 4
        self.name_count = self.i32(o); o += 4
        self.name_offset = self.i32(o); o += 4
        self.export_count = self.i32(o); o += 4
        self.export_offset = self.i32(o); o += 4
        self.import_count = self.i32(o); o += 4
        self.import_offset = self.i32(o); o += 4
        self.depends_offset = self.i32(o); o += 4
        self.f38, self.f3C, self.f40 = struct.unpack_from('<iii', d, o); o += 12
        self.unk38 = self.i32(o); o += 4
        self.guid = d[o:o + 16]; o += 16
        gen_count = self.i32(o); o += 4
        self.generations = [struct.unpack_from('<ii', d, o + 8 * i) for i in range(gen_count)]
        o += 8 * gen_count
        self.engine_version = self.i32(o); o += 4
        self.cooker_version = self.i32(o); o += 4
        self.compression_flags = self.i32(o); o += 4
        chunk_count = self.i32(o); o += 4
        self.chunks = []
        for _ in range(chunk_count):
            uo, us, co, cs = struct.unpack_from('<iiii', d, o)
            self.chunks.append((uo, us, co, cs))
            o += 16
        self.u3unk60 = self.i32(o); o += 4
        self.summary_end = o

    # ---------- name table ----------
    def parse_names(self, entry_prefix=8):
        names = []
        o = self.name_offset
        for i in range(self.name_count):
            start = o
            o += entry_prefix
            n = self.i32(o)
            o += 4
            raw = self.data[o:o + n]
            o += n
            name = raw.split(b'\0')[0].decode('latin-1', 'replace')
            names.append((name, start))
        self.names = names
        self.name_table_end = o
        return names

    # ---------- decompression ----------
    def decompress_chunks(self):
        """Return list of (uncompressed_offset, bytes). Requires codec support."""
        out = []
        for (uo, us, co, cs) in self.chunks:
            if cs == us:
                out.append((uo, self.data[co:co + us]))
                continue
            block = self._decompress_chunk(co, cs, us)
            out.append((uo, block))
        return out

    def _decompress_chunk(self, co, cs, us):
        d = self.data
        tag = self.u32(co)
        if tag != TAG:
            raise ValueError('bad chunk tag at %x: %08x' % (co, tag))
        block_size = self.u32(co + 4)
        sum_comp = self.u32(co + 8)
        sum_uncomp = self.u32(co + 12)
        n = (us + block_size - 1) // block_size if block_size else 0
        pairs = [struct.unpack_from('<ii', d, co + 16 + 8 * i) for i in range(n)]
        data_off = co + 16 + 8 * n
        res = bytearray()
        p = data_off
        for (bc, bu) in pairs:
            raw = d[p:p + bc]; p += bc
            if bc == bu:
                res += raw
            else:
                if self.compression_flags == 1:
                    res += zlib.decompress(raw)
                elif self.compression_flags == 2:
                    res += lzo1x_decompress(raw, bu)
                else:
                    raise ValueError('unsupported compression flags %d' % self.compression_flags)
        return bytes(res)

    def summary_line(self):
        return ('%-22s size=%9d ver=%d/%d hdr=%9d flags=%08x names=%5d@%8d exp=%5d@%8d imp=%5d@%8d '
                'dep=%8d f38=%d f3C=%d f40=%d u38=%d gen=%d eng=%d cook=%d comp=%d chunks=%d u60=%d se=%d' % (
                    os.path.basename(self.path), self.size, self.file_version, self.licensee,
                    self.headers_size, self.package_flags, self.name_count, self.name_offset,
                    self.export_count, self.export_offset, self.import_count, self.import_offset,
                    self.depends_offset, self.f38, self.f3C, self.f40, self.unk38,
                    len(self.generations), self.engine_version, self.cooker_version,
                    self.compression_flags, len(self.chunks), self.u3unk60, self.summary_end))


if __name__ == '__main__':
    for p in sys.argv[1:]:
        try:
            k = Pkg(p)
            print(k.summary_line())
        except Exception as e:
            print(p, 'ERR', type(e).__name__, e)
