# -*- coding: utf-8 -*-
"""把根目录残留的字符串 JSON 收进 data/strings，并清掉临时垃圾文件。"""
import io
import os

ROOT = u"__WORKSPACE__"
DEST = os.path.join(ROOT, u"scheherazade_cn", u"data", u"strings")
JUNK = [u"D?DeepSeekWorkcn_all_tmp157_dump.txt"]

MOVED = []


def main():
    if not os.path.isdir(DEST):
        os.makedirs(DEST)

    for name in sorted(os.listdir(ROOT)):
        p = os.path.join(ROOT, name)
        if os.path.isfile(p) and name.startswith(u"cn_") and name.endswith(u".json"):
            dst = os.path.join(DEST, name)
            if os.path.exists(dst):
                os.remove(dst)
            os.rename(p, dst)
            MOVED.append(name)

    for name in JUNK:
        p = os.path.join(ROOT, name)
        if os.path.exists(p):
            os.remove(p)
            MOVED.append(name + u" (deleted)")

    # 修正工具脚本里的引用。
    repl = []
    for name in MOVED:
        if not name.endswith(u".json"):
            continue
        repl.append((u"__WORKSPACE__\\\\" + name,
                     u"__WORKSPACE__\\\\scheherazade_cn\\\\data\\\\strings\\\\" + name))
        repl.append((u"__WORKSPACE__/" + name,
                     u"__WORKSPACE__/scheherazade_cn/data/strings/" + name))

    changed = 0
    for base, _, files in os.walk(os.path.join(ROOT, u"scheherazade_cn", u"tools")):
        for fn in files:
            if not fn.lower().endswith((u".py", u".ps1", u".rpy")):
                continue
            path = os.path.join(base, fn)
            try:
                raw = io.open(path, "r", encoding="utf-8").read()
            except Exception:
                continue
            new = raw
            for a, b in repl:
                new = new.replace(a, b)
            if new != raw:
                io.open(path, "w", encoding="utf-8").write(new)
                changed += 1

    print("moved=%d refs_updated=%d" % (len(MOVED), changed))
    for n in MOVED:
        print("  " + n)


if __name__ == "__main__":
    main()
