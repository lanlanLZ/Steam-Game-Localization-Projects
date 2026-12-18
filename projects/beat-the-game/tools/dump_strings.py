# -*- coding: utf-8 -*-
"""列出某个 MonoBehaviour 里所有「长度前缀 + UTF-8 + 4字节对齐」的字符串。"""
import sys, os, struct
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy

ROOT = r"__PROJECT_ROOT__"
ORIG = os.path.join(ROOT, "00_勘察", "_orig")

def main(pid, lo=0, hi=None):
    env = UnityPy.load(os.path.join(ORIG, "level4.orig"))
    sf = list(env.files.values())[0]
    raw = sf.objects[int(pid)].get_raw_data()
    hi = hi or len(raw)
    i = lo
    while i < hi - 4:
        ln = struct.unpack_from("<i", raw, i)[0]
        if 1 <= ln <= 400 and i + 4 + ln <= len(raw):
            b = raw[i+4:i+4+ln]
            try:
                s = b.decode("utf-8")
                ok = all((32 <= ord(c) < 127) or c in "\n\r\t" or ord(c) > 0x7f for c in s)
            except UnicodeDecodeError:
                ok = False
            if ok:
                print(f"{i:7d} len={ln:4d} {s!r}")
                i += 4 + ln + ((-ln) % 4)
                continue
        i += 1

if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], int(a[1]) if len(a) > 1 else 0, int(a[2]) if len(a) > 2 else None)
