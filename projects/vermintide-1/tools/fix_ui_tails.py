"""The last two UI strings: a bandwidth unit and an anti-aliasing mode."""
import csv

CSV = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"

FIX = {
    "37": "2兆比特/秒",
    "1585": "时间抗锯齿（TAA）",
}


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = 0
    for r in rows:
        if r["status"] == "todo" and r["id"] in FIX:
            r["zh"] = FIX[r["id"]]
            r["source"] = "human"
            r["status"] = "ready"
            r["note"] = r.get("note", "")
            n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("fixed", n)


if __name__ == "__main__":
    main()
