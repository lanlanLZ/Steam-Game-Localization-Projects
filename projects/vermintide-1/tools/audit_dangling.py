"""Classify the 'unfinished' rows by what actually makes them look unfinished.

Instead of guessing neighbours by id (which is table order, not sentence order),
look at the English tail itself:
  A. ends with a comma / dash / colon      -> a real continuation must exist;
  B. ends with a conjunction or preposition -> same;
  C. starts with a truncated word (no vowel-led whole word) -> extraction damage;
  D. starts with an ellipsis              -> authored trailing-off line.
"""
import csv
import re

FILES = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
         r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]

DANGLING = re.compile(r"(,|;|:|\u2014|-|\band|\bthe|\bto|\bof|\bwith|\bfor|\bmy|\byour)\s*$",
                      re.IGNORECASE)


def load():
    for path in FILES:
        for r in csv.DictReader(open(path, encoding="utf-8")):
            if r["status"] == "ready":
                yield r


def main():
    dangling = []
    ellipsis = []
    for r in load():
        s = r["en"].strip()
        if s.endswith("..."):
            ellipsis.append(r)
        elif DANGLING.search(s):
            dangling.append(r)

    print("A. dangling tail (comma/dash/conjunction):", len(dangling))
    for r in dangling[:25]:
        print("   %-6s %-58s | %s" % (r["id"], r["en"][-58:], r["zh"][-30:]))

    print()
    print("B. authored trailing-off (ends with ...):", len(ellipsis))
    for r in ellipsis[:15]:
        print("   %-6s %-58s | %s" % (r["id"], r["en"][-58:], r["zh"][-30:]))


if __name__ == "__main__":
    main()
