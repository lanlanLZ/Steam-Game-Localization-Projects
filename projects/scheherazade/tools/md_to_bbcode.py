# -*- coding: utf-8 -*-
"""Convert the markdown forum post to Discuz BBCode."""
import io
import re

SRC = r"__WORKSPACE__\scheherazade_cn\docs\论坛发帖-其乐.md"
DST = r"__WORKSPACE__\scheherazade_cn\docs\论坛发帖-其乐-BBCode.txt"

lines = io.open(SRC, "r", encoding="utf-8").read().split("\n")
out = []
inlist = False
incode = False
inquote = False
incomment = False


def close_all():
    global inlist, inquote
    if inlist:
        out.append("[/list]")
        inlist = False
    if inquote:
        out.append("[/quote]")
        inquote = False


for ln in lines:
    s = ln.rstrip()
    if s.startswith("<!--"):
        incomment = True
    if incomment:
        if s.rstrip().endswith("-->"):
            incomment = False
        continue
    if s.startswith("```"):
        close_all()
        out.append("[code]" if not incode else "[/code]")
        incode = not incode
        continue
    if incode:
        out.append(s)
        continue
    if not s.strip():
        close_all()
        out.append("")
        continue
    if s.startswith("---"):
        close_all()
        out.append("[hr]")
        continue

    m = re.match(r"^(#{1,3})\s+(.*)$", s)
    if m:
        close_all()
        size = {1: "5", 2: "4", 3: "3"}[len(m.group(1))]
        out.append("[b][size=%s]%s[/size][/b]" % (size, m.group(2)))
        continue

    if s.startswith("> "):
        if not inquote:
            out.append("[quote]")
            inquote = True
        out.append(s[2:])
        continue

    m = re.match(r"^(?:[\u00b7\-]|\*)\s+(.*)$", s)
    if m:
        if not inlist:
            out.append("[list]")
            inlist = True
        out.append("[*]" + m.group(1))
        continue

    close_all()
    out.append(s)

close_all()

txt = "\n".join(out)
txt = re.sub(r"\*\*(.+?)\*\*", r"[b]\1[/b]", txt)
txt = re.sub(r"`([^`]+)`", r"[color=#555]\1[/color]", txt)
txt = re.sub(r"\{\{(.+?)\}\}", r"【\1】", txt)
txt = re.sub(r"\n{3,}", "\n\n", txt)

io.open(DST, "w", encoding="utf-8", newline="\n").write(txt)
print("chars", len(txt), "lines", txt.count("\n"))
