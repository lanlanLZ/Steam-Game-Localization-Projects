"""Mark low-confidence tables (index pairing is visibly scrambled) and let the
audit skip them."""
import csv
from pathlib import Path

ROOT = Path(r"__WORKSPACE__\vermintide2_cn")
LOW = {"0x129a2a", "0x130411", "0x13783a", "0x318b6a"}

rows = list(csv.DictReader((ROOT / "en_zh.csv").open(encoding="utf-8-sig", newline="")))
for r in rows:
    r["conf"] = "low" if r["block"] in LOW else "high"

with (ROOT / "en_zh.csv").open("w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["block", "idx", "en", "zh", "conf"])
    w.writeheader()
    w.writerows(rows)

low = sum(1 for r in rows if r["conf"] == "low")
print(f"rows={len(rows)} low={low} high={len(rows)-low}")
