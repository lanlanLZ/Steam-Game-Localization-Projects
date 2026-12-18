"""Fix placeholder spacing, wrong vocabulary and voice in event messages.

Rules applied here:
  * no spaces around %-placeholders in Chinese (they break the layout);
  * "Tomes" is 古籍 (VT2), not 书籍;
  * "%s rescued/revived %s x%i" must read 救出了/复活了 and use ×, not "x";
  * trailing spaces removed.
"""
import csv
import sys

PATHS = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
         r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]

# keyed by the English source so it cannot hit the wrong row
FIX = {
    "$USER_NAME_OR_ID completed %s on %s": "$USER_NAME_OR_ID完成了%s（%s）",
    "$COUNT friends completed %s": "$COUNT位好友完成了%s",
    "%s discarded %i Tomes": "%s丢弃了%i本古籍",
    "%s picked up a Tome": "%s捡起了一本古籍",
    "%s is joining the game": "%s正在加入游戏",
    "EXPERIENCE": "%d点经验值",
    "Unlocked": "%i/%i已解锁",
    "%s rescued %s x%i": "%s救出了%s ×%i",
    "%s revived %s x%i": "%s复活了%s ×%i",
}


def main():
    total = 0
    for path in PATHS:
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        n = 0
        for r in rows:
            if r["status"] != "ready":
                continue
            new = FIX.get(r["en"])
            if new is None:
                new = r["zh"].strip()
            if new != r["zh"]:
                r["zh"] = new
                n += 1
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(path, "fixed", n)
        total += n
    print("total", total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
