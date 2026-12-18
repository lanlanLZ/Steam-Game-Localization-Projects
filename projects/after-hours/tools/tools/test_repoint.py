"""Experiment: copy texture 0's PNG to EOF, repoint png_ptr there, keep FORM len unchanged."""
import struct, os, shutil

SRC = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
OUT = r"__WORKSPACE__\data_tex.win"
TXTR = 4404480

def read_png_len(f, off):
    f.seek(off)
    assert f.read(8) == b"\x89PNG\r\n\x1a\n", "bad png sig at %d" % off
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
        f.seek(TXTR + 4)
        L, c = struct.unpack("<II", f.read(8))
        assert (L, c) == (755650456, 318), (L, c)
        f.seek(TXTR + 12)
        ptr0 = struct.unpack("<I", f.read(4))[0]
        f.seek(ptr0)
        scaled, png_ptr = struct.unpack("<II", f.read(8))
        plen = read_png_len(f, png_ptr)
        print("tex0 struct@%d png_ptr=%d png_len=%d scaled=%d" % (ptr0, png_ptr, plen, scaled))

        f.seek(png_ptr)
        data = f.read(plen)

        f.seek(0, 2)
        eof = f.tell()
        off = (eof + 3) & ~3
        if off != eof:
            f.write(b"\0" * (off - eof))
        f.write(data)
        print("appended copy at %d (len %d), new eof %d" % (off, len(data), off + len(data)))

        f.seek(ptr0 + 4)
        f.write(struct.pack("<I", off))
    print("wrote", OUT, os.path.getsize(OUT))

if __name__ == "__main__":
    main()
