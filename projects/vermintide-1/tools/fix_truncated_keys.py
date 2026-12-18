"""Clean up the 13 UI rows whose English lost its first characters.

Two cases:
  * the intact string already exists and is translated -> the truncated row is a
    dead duplicate, mark it skip;
  * the intact string does not exist -> the row's *key* is wrong, restore the
    missing prefix so the engine can actually find it, and keep the translation.

236 ("akk Az Un Karin") and 241 ("azak Drekmakaz") cannot be repaired with
confidence, so they are left alone with a note.
"""
import csv

CSV = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"

# key repairs: id -> (damaged english, repaired english)
REKEY = [
    ("238", "art III", "Act III"),
    ("239", "assault was but a taste", "The assault was but a taste"),
    ("250", "lame Beam", "Flame Beam"),
    ("255", "nables/Disables", "Enables/Disables"),
    ("256", "ncient Allies", "Ancient Allies"),
]

# dead duplicates: id -> (english, note)
SKIP = [
    ("235", "aid the Warehouses", "truncated duplicate of 'Raid the Warehouses'"),
    ("248", "ildwood Hagbane", "truncated duplicate of 'Wildwood Hagbane'"),
    ("251", "laring Temper Sword", "truncated duplicate of 'Flaring Temper Sword'"),
    ("252", "lert The Town Watch", "truncated duplicate of 'Alert The Town Watch'"),
    ("254", "lunderbuss", "truncated duplicate of 'Blunderbuss'"),
    ("257", "onus Die", "truncated duplicate of 'Bonus Die'"),
]

# cannot repair confidently
NOTE = [
    ("236", "akk Az Un Karin"),
    ("241", "azak Drekmakaz"),
]


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))

    for rid, old, new in REKEY:
        for r in rows:
            if r["id"] == rid and r["en"].startswith(old):
                r["en"] = new + r["en"][len(old):]
                r["note"] = "key repaired (leading chars lost in extraction)"
                print("rekeyed", rid, "->", r["en"][:46])

    for rid, old, note in SKIP:
        for r in rows:
            if r["id"] == rid and r["en"] == old:
                r["status"] = "skip"
                r["note"] = note
                print("skipped", rid)

    for rid, old in NOTE:
        for r in rows:
            if r["id"] == rid and r["en"] == old:
                r["note"] = "english truncated at the front; original unrecoverable"

    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("written")


if __name__ == "__main__":
    main()
