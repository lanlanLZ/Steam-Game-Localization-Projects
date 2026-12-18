# -*- coding: utf-8 -*-
"""合并各批次译文为最终映射。

输出:
  data/final_dialogue.json  {translate_block_id: 中文}
  data/final_strings.json   {法文 old 串: 中文}
用法: python tools/merge_translations.py [--allow-missing]
"""
import io
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCH_DIR = os.path.join(BASE, "data", "batches")
TR_DIR = os.path.join(BASE, "data", "translations")
OUT_D = os.path.join(BASE, "data", "final_dialogue.json")
OUT_S = os.path.join(BASE, "data", "final_strings.json")

# 人工修正: 原文只有标点时，翻译代理为了让校验器通过写了「静。」这类有语义的词
MANUAL_FIX = {
    "d14:1843": "……",
    "d16:1883": "……",
    "d16:1958": "……",
}
ELLIPSIS_RE = re.compile(r"^[.\u2026\s]*$")
NO_LETTER_RE = re.compile(r"[A-Za-z\u00c0-\u024f0-9]")


def load(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def main():
    allow_missing = "--allow-missing" in sys.argv
    manifest = load(os.path.join(BATCH_DIR, "manifest.json"))
    dialogue = {}
    strings = {}
    problems = []
    stats = []
    for b in manifest["batches"]:
        name = b["batch"]
        bp = os.path.join(BATCH_DIR, name + ".json")
        tp = os.path.join(TR_DIR, name + ".json")
        batch = load(bp)
        if not os.path.exists(tp):
            problems.append("%s 缺译文文件" % name)
            continue
        tr = load(tp)
        entries = batch["entries"]
        out = tr.get("entries", [])
        if tr.get("batch") != name:
            problems.append("%s batch 字段不匹配: %r" % (name, tr.get("batch")))
        if len(out) != len(entries):
            problems.append("%s 条数 %d != %d" % (name, len(out), len(entries)))
        m = {}
        for k, e in enumerate(out):
            if isinstance(e, dict) and "i" in e and isinstance(e.get("zh"), str):
                m[e["i"]] = e["zh"]
        n_ok = 0
        for e in entries:
            i = e["i"]
            zh = m.get(i)
            if zh is None:
                problems.append("%s 缺 i=%d" % (name, i))
                continue
            key = "%s:%d" % (name, i)
            if key in MANUAL_FIX:
                zh = MANUAL_FIX[key]
            elif not NO_LETTER_RE.search(e["fr"]) and ELLIPSIS_RE.match(e["fr"]):
                zh = u"……"
            if batch["kind"] == "dialogue":
                dialogue[e["id"]] = zh
            else:
                prev = strings.get(e["fr"])
                if prev is not None and prev != zh:
                    problems.append("%s i=%d 同一 old 串出现两种译文: %r / %r"
                                    % (name, i, prev, zh))
                strings[e["fr"]] = zh
            n_ok += 1
        stats.append((name, len(entries), n_ok))
    print("== 批次 ==")
    for name, a, b_ in stats:
        print("  %s: %d/%d" % (name, b_, a))
    print("dialogue: %d  string: %d" % (len(dialogue), len(strings)))
    if problems:
        print("问题 %d:" % len(problems))
        for p in problems[:40]:
            print("  -", p)
        if not allow_missing:
            print("FAIL")
            return 1
    with io.open(OUT_D, "w", encoding="utf-8") as f:
        f.write(json.dumps(dialogue, ensure_ascii=False, indent=1, sort_keys=True))
    with io.open(OUT_S, "w", encoding="utf-8") as f:
        f.write(json.dumps(strings, ensure_ascii=False, indent=1, sort_keys=True))
    print("写出", os.path.relpath(OUT_D, BASE), os.path.relpath(OUT_S, BASE))
    print("PASS" if not problems else "PASS(with missing)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
