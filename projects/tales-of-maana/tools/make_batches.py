# -*- coding: utf-8 -*-
"""生成翻译批次文件 data/batches/*.json

用法:
    python tools/make_batches.py

输入: data/zz_template.json (canonical 模板), data/en_blocks.json (英译参照)
输出: data/batches/manifest.json, d01.json..., s01.json...
"""
import json
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(DATA, "batches")

DIALOGUE_MAX = 150  # 单批正文条数软上限（文件不拆）


def load(name):
    with io.open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def dump(path, obj):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")


def chapter_of(file):
    m = re.match(r"story/(chapter_\d+)/", file)
    if m:
        return m.group(1)
    if file == "script.rpy":
        return "prologue"
    if file.startswith("scripts/"):
        return "interface"
    if file in ("options.rpy", "screens.rpy"):
        return "interface"
    return "other"


def main():
    os.makedirs(OUT, exist_ok=True)
    tpl = load("zz_template.json")
    en = load("en_blocks.json")

    # EN 映射
    en_by_id = {}
    en_by_fr = {}
    for r in en:
        if r["type"] == "dialogue" and r.get("id"):
            en_by_id[r["id"]] = r["zh"]
        elif r["type"] == "string":
            en_by_fr[r["fr"]] = r["zh"]

    dialogue = [r for r in tpl if r["type"] == "dialogue"]
    strings = [r for r in tpl if r["type"] == "string" and r["file"] != "common.rpy"]

    # ---- 按叙事顺序排列正文 ----
    def dkey(r):
        f = r["file"]
        if f == "script.rpy":
            return (0, f, int(r["line"] or 0), 0)
        if f.startswith("story/"):
            return (1, f, int(r["line"] or 0), 0)
        return (2, f, int(r["line"] or 0), 0)

    dialogue.sort(key=dkey)

    # 按文件分组（保持顺序）
    files_order = []
    by_file = {}
    for idx, r in enumerate(dialogue):
        f = r["file"]
        if f not in by_file:
            by_file[f] = []
            files_order.append(f)
        by_file[f].append(r)

    # 批内 prev/next（同文件）
    def enrich(r, flist, i_in_file):
        prev_fr = flist[i_in_file - 1]["fr"] if i_in_file > 0 else ""
        next_fr = flist[i_in_file + 1]["fr"] if i_in_file + 1 < len(flist) else ""
        return {
            "id": r["id"],
            "file": r["file"],
            "line": int(r["line"] or 0),
            "speaker": r.get("speaker") or "",
            "fr": r["fr"],
            "en": en_by_id.get(r["id"], ""),
            "prev_fr": prev_fr,
            "next_fr": next_fr,
        }

    batches = []
    cur = {"files": [], "entries": []}
    for f in files_order:
        flist = by_file[f]
        if cur["entries"] and len(cur["entries"]) + len(flist) > DIALOGUE_MAX:
            batches.append(cur)
            cur = {"files": [], "entries": []}
        base = len(cur["entries"])
        cur["files"].append(f)
        for j, r in enumerate(flist):
            e = enrich(r, flist, j)
            e["i"] = base + j
            cur["entries"].append(e)
        # 全局 i 在合并时重排，这里仅用于批次内局部引用
    if cur["entries"]:
        batches.append(cur)

    # 全局编号
    gid = 0
    manifest = {"dialogue_total": len(dialogue), "strings_total": len(strings), "batches": []}
    for bi, b in enumerate(batches, 1):
        name = "d%02d" % bi
        out_entries = []
        for e in b["entries"]:
            e2 = dict(e)
            e2["i"] = gid
            gid += 1
            out_entries.append(e2)
        ch = chapter_of(b["files"][0])
        obj = {
            "batch": name,
            "kind": "dialogue",
            "chapter": ch,
            "files": b["files"],
            "count": len(out_entries),
            "entries": out_entries,
        }
        dump(os.path.join(OUT, name + ".json"), obj)
        manifest["batches"].append(
            {"batch": name, "kind": "dialogue", "count": len(out_entries), "files": b["files"]}
        )
        print("%s  %4d  %s" % (name, len(out_entries), ", ".join(os.path.basename(x) for x in b["files"])))

    # ---- 字符串批次 ----
    string_groups = [
        ("s01", ["screens.rpy", "options.rpy", "script.rpy"]),
        (
            "s02",
            [
                "scripts/110_characters.rpy",
                "scripts/203_achievement_backend.rpy",
                "scripts/902_chapter_screen.rpy",
                "scripts/903_campaign_select.rpy",
                "scripts/904_project_progress.rpy",
                "scripts/907_credits_screen.rpy",
            ],
        ),
        ("s03", ["scripts/905_chronologie.rpy", "scripts/906_achievements.rpy"]),
        ("s04", None),  # story/*.rpy 里的菜单选项字符串（按文件顺序）
    ]
    s_gid = 0
    for name, flist_names in string_groups:
        if flist_names is None:
            flist_names = [
                f
                for f in files_order
                if f.startswith("story/")
                and any(r["file"] == f for r in strings)
            ]
        entries = []
        for f in flist_names:
            for r in strings:
                if r["file"] != f:
                    continue
                entries.append(
                    {
                        "i": s_gid,
                        "file": f,
                        "line": int(r["line"] or 0),
                        "fr": r["fr"],
                        "en": en_by_fr.get(r["fr"], ""),
                    }
                )
                s_gid += 1
        obj = {
            "batch": name,
            "kind": "string",
            "chapter": "interface",
            "files": flist_names,
            "count": len(entries),
            "entries": entries,
        }
        dump(os.path.join(OUT, name + ".json"), obj)
        manifest["batches"].append(
            {"batch": name, "kind": "string", "count": len(entries), "files": flist_names}
        )
        print("%s  %4d  %s" % (name, len(entries), ", ".join(os.path.basename(x) for x in flist_names)))

    dump(os.path.join(OUT, "manifest.json"), manifest)
    print("\ntotal: dialogue=%d strings=%d batches=%d" % (gid, s_gid, len(manifest["batches"])))


if __name__ == "__main__":
    main()
