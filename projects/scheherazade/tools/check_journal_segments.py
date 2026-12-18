# -*- coding: utf-8 -*-
"""检查日记长文本按行拆分后，每一段是否都有译文条目（不写游戏目录）。"""
import io
import os
import re
import sys

DUMP = r"__WORKSPACE__\cn_dump\text_types.txt"
TLDIR = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese"
OUT = r"__WORKSPACE__\cn_dump\journal_segments.txt"


def strip_lead(s):
    return s[len(s) - len(s.lstrip()):] if s.strip() else u""


def main():
    raw = io.open(DUMP, "r", encoding="utf-8").read().splitlines()
    target = None
    for line in raw:
        m = re.search(u'STR len=([0-9]+) (u".*")$', line)
        if not m:
            continue
        try:
            text = eval(m.group(2))
        except Exception:
            continue
        if u"Something awful" in text and u"Dear Diary" in text:
            target = text
            break
    if target is None:
        print("no target")
        return 1

    olds = set()
    for name in os.listdir(TLDIR):
        if not name.endswith(".rpy"):
            continue
        path = os.path.join(TLDIR, name)
        for line in io.open(path, "r", encoding="utf-8"):
            m = re.match(u'^\\s*old "(.*)"\\s*$', line)
            if m:
                olds.add(m.group(1).replace(u'\\\\"', u'"').replace(u"\\\\", u"\\"))

    nl = chr(10)
    out = []
    missing = 0
    total = 0
    for para in target.split(nl * 2):
        if not para.strip():
            continue
        segs = para.split(nl)
        for seg in segs:
            if not seg.strip():
                continue
            total += 1
            ok = seg in olds or seg.strip() in olds
            if not ok:
                missing += 1
            out.append((u"OK" if ok else u"MISS", seg))

    with io.open(OUT, "w", encoding="utf-8") as f:
        for tag, seg in out:
            f.write(tag + u" | " + seg[:120] + nl)
    print("segments=%d missing=%d -> %s" % (total, missing, OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
