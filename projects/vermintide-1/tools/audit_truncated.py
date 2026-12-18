"""Truncation detector, take three.

A row is a truncated copy only when some longer row ends with its text AND the
character sitting immediately before that suffix is *not* a space.  "Fierce
Flame River Staff" ends with "Flame River Staff", but the join is a space, so
that row is a legitimate standalone name.  "Raid the Warehouses" ends with
"aid the Warehouses" and the join is a letter, which is real truncation.
"""
import csv

FILES = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
         r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]


def main():
    rows = []
    for path in FILES:
        for r in csv.DictReader(open(path, encoding="utf-8")):
            rows.append({"id": r["id"], "en": r["en"], "zh": r["zh"],
                         "status": r["status"], "file": path})

    by_tail = {}
    for r in rows:
        s = r["en"]
        if len(s) >= 10:
            by_tail.setdefault(s[-16:], []).append(r)

    hits = []
    for r in rows:
        if r["status"] != "ready":
            continue
        s = r["en"]
        if len(s) < 8 or len(s) > 120:
            continue
        for cand in by_tail.get(s[-16:], ()):
            if cand is r:
                continue
            c = cand["en"]
            if len(c) <= len(s) or not c.endswith(s) or c.startswith(s):
                continue
            before = c[len(c) - len(s) - 1]
            if before == " ":
                continue  # legitimate standalone string
            hits.append((r, cand, before))
            break

    print("truncated rows:", len(hits))
    for r, c, before in hits:
        prefix = c["en"][:len(c["en"]) - len(r["en"])]
        print("  %-6s %-44s <- lost %-12r" % (r["id"], r["en"][:44], prefix))

    with open(r"__WORKSPACE__\_build\truncated_rows.txt", "w", encoding="utf-8") as f:
        for r, c, before in hits:
            f.write("%s\t%s\t%s\t%s\n" % (r["id"], r["file"], r["en"], c))


if __name__ == "__main__":
    main()
