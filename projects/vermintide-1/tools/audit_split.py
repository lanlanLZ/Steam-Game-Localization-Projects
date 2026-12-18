"""Find rows that look like one half of a sentence split across two entries.

Three signals:
  * the English starts with an ellipsis or a space-ellipsis  -> obvious tail;
  * the English starts with a lowercase letter (and is not a known fragment);
  * the English ends without terminal punctuation, i.e. it runs on.

For each candidate the script tries to pair it with a neighbouring id and prints
the English join next to the Chinese join, so the pairing can be judged by eye.
"""
import csv
import re

FILES = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
         r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]

TERMINAL = '.!?"\')]}\u2026:\u3002\uff01\uff1f\u201d\u2019\uff09'


def load():
    rows = []
    for path in FILES:
        for r in csv.DictReader(open(path, encoding="utf-8")):
            if r["status"] != "ready":
                continue
            rows.append({"id": r["id"], "en": r["en"], "zh": r["zh"], "file": path})
    return rows


def looks_like_tail(en):
    s = en.strip()
    return s.startswith("..") or s.startswith("\u2026") or s.startswith(". ")


def looks_like_head(en):
    s = en.strip()
    if not s:
        return False
    return (s[0].islower() and not s.startswith("i ")) or s.endswith("...")


def runs_on(en):
    s = en.strip()
    return len(s) > 18 and not s.endswith(tuple(TERMINAL))


def main():
    rows = load()
    by_id = {}
    for i, r in enumerate(rows):
        by_id.setdefault(r["id"], []).append(i)

    tails = [r for r in rows if looks_like_tail(r["en"])]
    heads = [r for r in rows if looks_like_head(r["en"])]
    runons = [r for r in rows if runs_on(r["en"])]

    out = []
    out.append("== tails (start with ellipsis): %d" % len(tails))
    for r in tails:
        out.append("  %-6s %s" % (r["id"], r["en"][:70]))
        out.append("         %s" % r["zh"][:70])
    out.append("")
    out.append("== heads (lowercase start or trailing ...): %d" % len(heads))
    for r in heads:
        out.append("  %-6s %s" % (r["id"], r["en"][:70]))
        out.append("         %s" % r["zh"][:70])
    out.append("")
    out.append("== run-on (no terminal punctuation, len>18): %d" % len(runons))
    for r in runons[:60]:
        out.append("  %-6s %s" % (r["id"], r["en"][:70]))
        out.append("         %s" % r["zh"][:70])

    # try to pair each tail with an id just before it
    out.append("")
    out.append("== candidate joins ==")
    joined = 0
    for t in tails:
        tid = t["id"]
        if not tid.isdigit():
            continue
        n = int(tid)
        partner = None
        for d in range(1, 6):
            for pid in (str(n - d),):
                if pid in by_id:
                    p = rows[by_id[pid][0]]
                    if runs_on(p["en"]) or p["en"].strip().endswith(("...", ",", "-")):
                        partner = p
                        break
            if partner:
                break
        if partner:
            joined += 1
            out.append("  EN: %s || %s" % (partner["en"][-60:], t["en"][:60]))
            out.append("  ZH: %s || %s" % (partner["zh"][-40:], t["zh"][:40]))
            out.append("")
    out.append("pairable tails: %d" % joined)

    open(r"__WORKSPACE__\_build\split_audit.txt", "w", encoding="utf-8").write("\n".join(out))
    print("tails", len(tails), "heads", len(heads), "runons", len(runons), "paired", joined)


if __name__ == "__main__":
    main()
