"""Second pass: the remaining prompt rows live in the UI table, not the dialogue one."""
import csv

UI = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"

PICKUP = {
    "to pick up Improved Bomb": "拾取强化炸弹",
    "to pick up Improved Fire Bomb": "拾取强化燃烧弹",
    "to pick up Improved Smoke Bomb": "拾取强化烟雾弹",
    "to pick up Medical Supplies": "拾取医疗补给",
    "to pick up Potion of Speed": "拾取速度药水",
    "to pick up Sack": "拾取麻袋",
    "to replenish Ammunition": "补充弹药",
    "to pick up Ammunition": "拾取弹药",
    "to pick up Bomb": "拾取炸弹",
    "to pick up Endurance Badge": "拾取耐力徽章",
    "to pick up Grimoire": "拾取魔典",
    "to pick up Healing Draught": "拾取治疗药剂",
    "to pick up Incendiary Bomb": "拾取燃烧弹",
    "to pick up Skull": "拾取骷髅",
    "to pick up Smoke Bomb": "拾取烟雾弹",
    "to pick up Statuette": "拾取小雕像",
    "to pick up Torch": "拾取火把",
}


def main():
    rows = list(csv.DictReader(open(UI, encoding="utf-8")))
    n = 0
    for r in rows:
        if r["status"] == "skip" and r["en"] in PICKUP:
            r["zh"] = PICKUP[r["en"]]
            r["source"] = "human"
            r["status"] = "ready"
            r["note"] = "prompt string, confirmed live by VCNProbe"
            n += 1
    with open(UI, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("restored in UI:", n)

    left = [r["en"] for r in rows if r["status"] == "skip" and r["en"].startswith("to ")]
    print("still skipped 'to ...':", len(left))
    for x in left[:10]:
        print("   ", x)


if __name__ == "__main__":
    main()
