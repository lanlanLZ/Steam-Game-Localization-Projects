"""Dump the full resolved English for the probe keys that our tables lack."""
import io

LOG = r"__WORKSPACE__\_build\probe_keys.txt"
OUT = r"__WORKSPACE__\_build\probe_missing_full.txt"

WANT = (
    "description_exotic_witch_hunter_wh_fencing_sword",
    "description_exotic_empire_soldier_es_1h_sword",
    "menu_settings_ps4_input_icons",
    "trinket_faster_revive_tier1_item_description",
    "interaction_to",
    "input_description_change_privacy",
    "dlc1_3_lb_vt_world_religion_ruinous_powers_tzeentch_title",
    "pickup_grimoire",
    "pickup_first_aid_kit",
    "pickup_healing_draught_potion",
    "pickup_frag_grenade_t1",
    "reroll",
    "number_of_players",
)


def main():
    seen = {}
    for line in io.open(LOG, encoding="utf-8", errors="replace"):
        k, _, v = line.rstrip("\n").partition("\t")
        if k in WANT and k not in seen:
            seen[k] = v
    out = []
    for k in WANT:
        out.append("KEY: %s" % k)
        out.append("VAL: %s" % seen.get(k, "(not in log)"))
        out.append("")
    io.open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
