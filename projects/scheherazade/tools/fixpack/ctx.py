# -*- coding: utf-8 -*-
import os, re, io, sys

D = r"__WORKSPACE__/_tmp/dis_all"
pat = re.compile(sys.argv[1] if len(sys.argv) > 1 else r"drivenMainOnly\s*=")
with io.open("ctx_" + re.sub(r"\W+", "_", pat.pattern)[:30] + ".txt", "w", encoding="utf-8") as out:
    for name in sorted(os.listdir(D)):
        if not name.endswith(".txt"):
            continue
        lines = io.open(os.path.join(D, name), encoding="utf-8", errors="replace").read().split("\n")
        label = "?"
        for i, line in enumerate(lines):
            m = re.match(r"\s*label\s+(\w+)", line)
            if m:
                label = m.group(1)
            if pat.search(line):
                out.write("%-28s %-26s line %-6d %s\n" % (name, label, i + 1, line.strip()))
print("ok")
