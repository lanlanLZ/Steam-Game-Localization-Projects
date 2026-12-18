import os
import re
import struct
import unicodedata

ROOT = r"__PROJECT_ROOT__/03_素材与数据/Data"

def is_valid_utf8(b):
    try:
        b.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False

def lang_of(s):
    counts = {"han": 0, "kira": 0, "hangul": 0, "cyr": 0, "lat": 0}
    for ch in s:
        o = ord(ch)
        if 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF:
            counts["han"] += 1
        elif 0x3040 <= o <= 0x30FF or 0x31F0 <= o <= 0x31FF:
            counts["kira"] += 1
        elif 0xAC00 <= o <= 0xD7AF:
            counts["hangul"] += 1
        elif 0x0400 <= o <= 0x04FF:
            counts["cyr"] += 1
        elif ch.isascii() and ch.isalpha():
            counts["lat"] += 1
    if counts["hangul"] > 1:
        return "KOR"
    if counts["kira"] > 1:
        return "JAP"
    if counts["han"] > 1:
        return "CHI"
    if counts["cyr"] > 1:
        return "RUS"
    if counts["lat"] > 1:
        return "LAT"
    return "?"

def extract(path):
    data = open(path, "rb").read()
    out = []
    n = len(data) - 8
    for off in range(0, n, 4):
        ln = struct.unpack_from("<i", data, off)[0]
        if ln < 4 or ln > 8000:
            continue
        s = off + 4
        if s + ln > len(data):
            continue
        b = data[s:s + ln]
        if not is_valid_utf8(b):
            continue
        try:
            t = b.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if any(ord(c) < 32 and c not in "\r\n\t" for c in t):
            continue
        printable = sum(1 for c in t if c.isprintable() or c in "\r\n")
        if printable < len(t) * 0.95:
            continue
        out.append((off, ln, t, lang_of(t)))
    return out

for fname in ["level0", "level1"]:
    path = os.path.join(ROOT, fname)
    rows = extract(path)
    print(f"===== {fname}: {len(rows)} strings =====")
    for off, ln, t, lang in rows[:80]:
        disp = t.replace("\r\n", "\\r\\n")[:80]
        print(f"  @0x{off:06x} len={ln:5d} {lang:3s} {disp!r}")
    print()
