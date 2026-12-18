"""Do the skipped rows ever come back from the engine?

274 rows are marked skip because their English looks truncated ("hen hitting an
enemy...").  If the game hands us exactly that text, they are real strings and
would show English in game; if the game only ever asks for the intact form, the
skip is correct.  The probe log records what the engine actually resolved, so it
can settle this for the strings it happened to touch.
"""
import csv
import io
import re

LOG = r"__WORKSPACE__\_build\probe_keys.txt"
OUT = r"__WORKSPACE__\_build\skip_probe_check.txt"
CORPORA = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
           r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]


def norm(s):
    s = (s or "").replace("\r\n", "\n").replace("\r", "\n")
    s = re.sub(r"[ \t]+", " ", s)
    s = "\n".join(l.strip() for l in s.split("\n"))
    return s.strip()[:80].lower()


def main():
    skip = []
    ready = set()
    for p in CORPORA:
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if r["status"] == "skip":
                skip.append(r)
            else:
                ready.add(norm(r["en"]))

    resolved = []
    for line in io.open(LOG, encoding="utf-8", errors="replace"):
        k, _, v = line.rstrip("\n").partition("\t")
        if v:
            resolved.append(norm(v))
    rset = set(resolved)

    exact = [s for s in skip if norm(s["en"]) in rset]
    # also test the plausible intact form: same text with 1-3 chars prepended
    near = []
    for s in skip:
        n = norm(s["en"])
        if not n or n in rset:
            continue
        for add in ("w", "wh", "the ", "a ", "i ", "s ", "t ", "b ", "c ", "d "):
            if (add + n) in rset:
                near.append((s, add))
                break

    out = ["skipped rows: %d" % len(skip),
           "probe resolved values: %d" % len(resolved),
           "",
           "skipped text that the engine DID resolve as-is: %d" % len(exact),
           "skipped text that resolved only in an intact form: %d" % len(near),
           ]
    if exact:
        out.append("")
        out.append("== engine returned the truncated form (so it is the real string) ==")
        for s in exact[:20]:
            out.append("   %-6s %s" % (s["id"], s["en"][:90]))
    if near:
        out.append("")
        out.append("== engine returned the intact form (skip was right) ==")
        for s, add in near[:20]:
            out.append("   %-6s %s%s" % (s["id"], add, s["en"][:80]))
    io.open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print("\n".join(out[:6]))


if __name__ == "__main__":
    main()
