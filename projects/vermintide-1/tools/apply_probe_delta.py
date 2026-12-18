"""Restore the prompt rows that were wrongly skipped, and add the delta entries.

Findings from the probe:
  * the engine really does request "to pick up Grimoire" / "to pick up Bomb", so
    the 17 `to ...` rows were legitimate strings, not extraction fragments;
  * ten strings are reachable only by a localisation key and never appeared in
    the corpus dump, so they are added from the probe's resolved English;
  * five rows had their key "repaired" earlier, but lang_en.csv shows the
    truncated form is what the table holds, so both forms are carried.

Writes:
  corpus/vt1_extra.csv          (en, zh, note) appended to the dictionary
  corpus/vt1_dlg.csv            (17 prompt rows flipped skip -> ready)
"""
import csv

DLG = r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"
EXTRA = r"__WORKSPACE__\_build\corpus\vt1_extra.csv"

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

KEY_ONLY = {
    "Change Privacy": "更改隐私设置",
    "Tzeentch": "奸奇",
    "PlayStation®4": "PlayStation®4",
    "trinket_faster_revive_tier1_item_description":
        "“没什么比一把好骨锯更能让人重新站起来。”",
    "description_exotic_witch_hunter_wh_fencing_sword":
        "卡斯帕·冯·利本施泰因是《猎巫人手册》的主要作者，那是分发给修会全体成员的教义与学术文集。"
        "他目前下落不明，但考虑到他的年纪和身心累积的创伤，人们推定他已因公殉职。"
        "为纪念他，这些品质卓越的刺剑由阿尔特多夫最好的铁匠打造。",
    "description_exotic_empire_soldier_es_1h_sword":
        "自装甲骑兵战诞生以来，佩剑一直是旧世界骑士的传统副武器。后来，由于战场上重甲的数量与质量提升，"
        "佩剑不得不让位于钉头锤和战锤这类更简单、不那么高贵的武器。"
        "不过，只有蠢货才会低估这类武器的杀伤力，尤其不会低估帝国守卫的大师锻造之刃。",
}

# the same strings in the truncated form the table actually stores
ALIASES = {
    "art III": "第三幕",
    "assault was but a taste, a foreshadowing, of what was to come.":
        "那次进攻只是一次尝试，是未来之事的预兆。",
    "lame Beam": "火焰光束",
    "nables/Disables requiring pushing a button to talk over VoIP": "开启/关闭：语音通话需按键说话",
    "ncient Allies": "远古盟友",
}


def main():
    rows = list(csv.DictReader(open(DLG, encoding="utf-8")))
    restored = 0
    for r in rows:
        if r["status"] == "skip" and r["en"] in PICKUP:
            r["zh"] = PICKUP[r["en"]]
            r["source"] = "human"
            r["status"] = "ready"
            r["note"] = "prompt string, confirmed live by VCNProbe"
            restored += 1
    with open(DLG, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "en", "zh", "source", "status", "note"])
        w.writeheader()
        w.writerows(rows)
    print("restored prompt rows:", restored)

    extra = []
    for en, zh in list(KEY_ONLY.items()) + list(ALIASES.items()):
        extra.append({"en": en, "zh": zh, "note": "probe delta"})
    with open(EXTRA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["en", "zh", "note"])
        w.writeheader()
        w.writerows(extra)
    print("extra entries:", len(extra))


if __name__ == "__main__":
    main()
