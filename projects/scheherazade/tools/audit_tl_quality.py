# -*- coding: utf-8 -*-
# 抽检已安装的剧情翻译：统计“译文与原文相同/译文仍无汉字”的块。
import codecs, glob, re

TL = r"__STEAM_DIR__/steamapps/common/Scheherazade/game/tl/chinese/"
pat_cmt = re.compile(r'^    # (.*)$')
pat_say = re.compile(r'^    (\S+) "(.*)"\s*$')

total = 0
same = 0
nolatin_free = 0
bad = []
for fn in sorted(glob.glob(TL + "*.rpy")):
    lines = codecs.open(fn, "r", "utf-8", "replace").read().split("\n")
    i = 0
    while i < len(lines):
        if lines[i].startswith("translate chinese ") and lines[i].endswith(":"):
            j = i + 1
            cmt = None
            body = None
            while j < len(lines) and (lines[j].startswith("    ") or lines[j] == ""):
                m = pat_cmt.match(lines[j])
                if m:
                    cmt = m.group(1)
                m2 = pat_say.match(lines[j])
                if m2:
                    body = m2.group(2)
                j += 1
            if body is not None:
                total += 1
                if cmt is not None and cmt.strip() == body.strip():
                    same += 1
                    if len(bad) < 10:
                        bad.append((fn.split("/")[-1], body[:60]))
                if not re.search(u"[\u4e00-\u9fff]", body):
                    nolatin_free += 1
                i = j
                continue
        i += 1

print("total_say_blocks", total)
print("identical_to_source", same)
print("no_cjk_translation", nolatin_free)
for b in bad:
    print("BAD", b[0], repr(b[1]))
