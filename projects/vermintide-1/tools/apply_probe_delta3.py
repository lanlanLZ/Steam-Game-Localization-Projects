"""Three skipped rows were proven live by the probe, so they need translations.

  brace of pistols -> a lowercase item label the engine really returns
  handgun          -> same
  to               -> the `interaction_to` fragment; it is glued in front of a
                      prompt, so translating it would read as "可拾取…". Left as
                      is on purpose: an English "to" in one composed prompt is
                      less wrong than a stray Chinese character.
"""
import csv

CORPORA = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
           r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]

FIX = {
    "brace of pistols": "一对手枪",
    "handgun": "手枪",
}


def main():
    total = 0
    for path in CORPORA:
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        n = 0
        for r in rows:
            if r["status"] == "skip" and r["en"] in FIX:
                r["zh"] = FIX[r["en"]]
                r["source"] = "human"
                r["status"] = "ready"
                r["note"] = "lowercase item label, confirmed live by VCNProbe"
                n += 1
        if n:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader()
                w.writerows(rows)
        print(path.split("\\")[-1], "restored", n)
        total += n
    print("total", total)


if __name__ == "__main__":
    main()
