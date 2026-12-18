# -*- coding: utf-8 -*-
"""Parse Ren'Py .rpa v3 index (xor with key) and report image dimensions."""
import zlib, cPickle as pickle, struct, re, sys, collections

RPA = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\data.rpa"

def read_index(path):
    f = open(path, "rb")
    header = f.readline()
    m = re.match(r"RPA-(\d)\.(\d) (.*?)\s*$", header)
    rest = m.group(3).split()
    offset = int(rest[0], 16)
    key = int(rest[1], 16) if len(rest) > 1 else 0
    f.seek(offset)
    index = pickle.loads(zlib.decompress(f.read()))
    if key:
        for k in index.keys():
            if len(index[k][0]) == 2:
                index[k] = [(o ^ key, d ^ key) for o, d in index[k]]
            else:
                index[k] = [(o ^ key, d ^ key, s) for o, d, s in index[k]]
    return index

def dims(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        return "png", w, h
    if data[:2] == b"\xff\xd8":
        i = 2
        while i < len(data) - 9:
            if data[i] != "\xff":
                i += 1
                continue
            marker = ord(data[i+1])
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i+5:i+9])
                return "jpg", w, h
            if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            seglen = struct.unpack(">H", data[i+2:i+4])[0]
            i += 2 + seglen
        return "jpg", None, None
    return "?", None, None

index = read_index(RPA)
print "index entries: %d" % len(index)
names = sorted(index.keys())
imgs = [n for n in names if n.lower().endswith((".jpg", ".png", ".webp", ".jpeg"))]
print "image entries: %d" % len(imgs)

f = open(RPA, "rb")
dims_by = {}
for n in imgs:
    off, dlen = index[n][0][0], index[n][0][1]
    f.seek(off)
    head = f.read(min(dlen, 200000))
    kind, w, h = dims(head)
    if w:
        dims_by[n] = (kind, w, h)

print "resolved dims: %d" % len(dims_by)
cnt = collections.Counter((v[1], v[2]) for v in dims_by.values())
print "=== top resolutions ==="
for (w, h), c in cnt.most_common(12):
    print "  %dx%d : %d" % (w, h, c)

print "=== sample backgrounds ==="
for n in sorted(dims_by):
    ln = n.lower()
    if "backg" in ln or ln.startswith("images/bg"):
        print "  %-55s %s %dx%d" % (n, dims_by[n][0], dims_by[n][1], dims_by[n][2])

print "=== largest 10 ==="
for n, v in sorted(dims_by.items(), key=lambda kv: kv[1][1] * kv[1][2], reverse=True)[:10]:
    print "  %-55s %dx%d" % (n, v[1], v[2])
