"""Helpers for editing a GameMaker data.win in place (append + pointer patch)."""
import struct

FORM_HDR = 4
GEN8_TAG = 8
GEN8_LEN = 12

class GMFile:
    def __init__(self, path, mode="r+b"):
        self.path = path
        self.f = open(path, mode)
        self.f.seek(FORM_HDR)
        self.form_len = struct.unpack("<I", self.f.read(4))[0]
        self.f.seek(GEN8_LEN)
        self.gen8_len = struct.unpack("<I", self.f.read(4))[0]
        self.first_chunk = 8 + 8 + self.gen8_len          # 192 for this title
        self.chunks = self._walk()

    def _walk(self):
        out = []
        p = self.first_chunk
        end = 8 + self.form_len
        while p < end:
            self.f.seek(p)
            tag = self.f.read(4)
            ln = struct.unpack("<I", self.f.read(4))[0]
            out.append((p, tag, ln))
            p += 8 + ln
        assert p == end, (p, end)
        return out

    def chunk(self, tag):
        for off, t, ln in self.chunks:
            if t == tag:
                return off, ln
        raise KeyError(tag)

    def read(self, off, n):
        self.f.seek(off)
        return self.f.read(n)

    def u32(self, off):
        return struct.unpack("<I", self.read(off, 4))[0]

    def u16(self, off):
        return struct.unpack("<H", self.read(off, 2))[0]

    def write_u32(self, off, val):
        self.f.seek(off)
        self.f.write(struct.pack("<I", val))

    def write_u16(self, off, val):
        self.f.seek(off)
        self.f.write(struct.pack("<H", val))

    def write(self, off, data):
        self.f.seek(off)
        self.f.write(data)

    def append_payload(self, blob, grow_tag=b"AUDO", align=16):
        """Append blob at EOF, grow the last chunk's length and FORM length by the same delta."""
        off, ln = self.chunk(grow_tag)
        assert off + 8 + ln == 8 + self.form_len, "chunk is not last"
        self.f.seek(0, 2)
        eof = self.f.tell()
        pad = (-eof) % align
        self.f.write(b"\0" * pad + blob)
        delta = pad + len(blob)
        self.write_u32(off + 4, ln + delta)
        self.chunks = [(o, t, (ln + delta if o == off else l)) for (o, t, l) in self.chunks]
        self.form_len += delta
        self.write_u32(FORM_HDR, self.form_len)
        return eof + pad

    def container_start(self, tag):
        off, ln = self.chunk(tag)
        return off + 8, ln

    def close(self):
        self.f.close()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
