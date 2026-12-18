"""For each suspiciously truncated row, check whether the intact string is
already present (and translated) elsewhere in the corpora.

If it is, the truncated row is a duplicate whose key can never be requested and
it should be marked skip.  If it is not, the row needs its key repaired instead.
"""
import csv

FILES = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
         r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]

# (id, damaged english, guessed intact prefix)
SUSPECT = [
    ("235", "aid the Warehouses", "R"),
    ("236", "akk Az Un Karin", ""),
    ("238", "art III", "Act III"),
    ("239", "assault was but a taste", "The "),
    ("241", "azak Drekmakaz", ""),
    ("248", "ildwood Hagbane", "W"),
    ("250", "lame Beam", "F"),
    ("251", "laring Temper Sword", "F"),
    ("252", "lert The Town Watch", "A"),
    ("254", "lunderbuss", "B"),
    ("255", "nables/Disables", "E"),
    ("256", "ncient Allies", "A"),
    ("257", "onus Die", "B"),
]


def main():
    rows = []
    for path in FILES:
        for r in csv.DictReader(open(path, encoding="utf-8")):
            rows.append(r)
    idx = {}
    for r in rows:
        idx.setdefault(r["en"], []).append(r)

    for rid, damaged, guess in SUSPECT:
        if guess and guess[0].isupper() and len(guess) > 1:
            full = guess + damaged
        elif guess:
            full = guess + damaged
        else:
            full = None
        cur = idx.get(damaged, [None])[0]
        found = idx.get(full) if full else None
        ok = "?"
        if found:
            ok = found[0]["status"] + " / " + found[0]["zh"][:18]
        print("%-5s %-40s -> %-42s %s" % (
            rid, damaged[:40], (full or "(unknown)")[:42], ok))
        if cur:
            print("      current zh:", cur["zh"][:50])


if __name__ == "__main__":
    main()
