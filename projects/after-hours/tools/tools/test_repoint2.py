"""Experiment 2: redirect tex0 png_ptr into appended area, and grow AUDO + FORM lengths to cover it."""
import struct, os, shutil

SRC = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
OUT = r"__WORKSPACE__\data_tex.win"
TXTR = 4404480
AUDO = 760054944

def png_len(f, off):
    f.seek(off)
    assert f.read(8) == b"\x89PNG\r\n\x1a\n"
    p = off + 8
    while True:
        f.seek(p)
        ln = struct.unpack(">I", f.read(4))[0]
        typ = f.read(4)
        p += 12 + ln
        if typ == b"IEND":
            return p - off

def main():
    shutil.copyfile(SRC, OUT)
    with open(OUT, "r+b") as f:
        form_len = struct.unpack("<I", f.read(8)[4:8])[0] if False else None
        f.seek(4)
        form_len = struct.unpack("<I", f.read(4))[0]
        f.seek(AUDO)
        a_tag = f.read(4); a_len = struct.unpack("<I", f.read(4))[0]
        print("FORM len", form_len, "AUDO tag", a_tag, "len", a_len)
        assert a_tag == b"AUDO"

        f.seek(TXTR + 12)
        ptr0 = struct.unpack("<I", f.read(4))[0]
        f.seek(ptr0)
        scaled, png_ptr = struct.unpack("<II", f.read(8))
        plen = png_len(f, png_ptr)
        f.seek(png_ptr)
        data = f.read(plen)
        print("tex0 png_ptr", png_ptr, "len", plen)

        f.seek(0, 2)
        eof = f.tell()
        off = (eof + 15) & ~15
        pad = off - eof
        blob = b"\0" * pad + data
        delta = len(blob)
        f.write(blob)
        print("appended at", off, "delta", delta, "new eof", off + len(data))

        f.seek(ptr0 + 4)
        f.write(struct.pack("<I", off))

        f.seek(AUDO + 4)
        f.write(struct.pack("<I", a_len + delta))
        f.seek(4)
        f.write(struct.pack("<I", form_len + delta))
    print("wrote", OUT, os.path.getsize(OUT))

if __name__ == "__main__":
    main()
