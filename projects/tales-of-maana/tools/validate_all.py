# -*- coding: utf-8 -*-
"""对所有已产出的批次跑 check_batch，汇总 PASS/FAIL。"""
import glob
import io
import json
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCH_DIR = os.path.join(BASE, "data", "batches")
TR_DIR = os.path.join(BASE, "data", "translations")

TAG_RE = re.compile(r"\{[^{}]*\}")
INTERP_RE = re.compile(r"\[[^\[\]]*\]")
PCT_RE = re.compile(r"%[-+ 0#]*[0-9]*(?:\.[0-9]+)?[a-zA-Z%]")
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
LETTER_RE = re.compile(r"[A-Za-z\u00c0-\u024f]")
# 允许保留原文的条目（品牌名/标题）
ALLOW_IDENTICAL = {"Tales of Maana: Lucy"}


def load(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def check(batch, tr):
    src = batch["entries"]
    out = tr.get("entries", [])
    errs = []
    warns = []
    if tr.get("batch") != batch["batch"]:
        errs.append("batch 字段不匹配")
    if len(out) != len(src):
        errs.append("条数 %d != %d" % (len(out), len(src)))
    n = min(len(out), len(src))
    for k in range(n):
        s = src[k]
        t = out[k]
        if not isinstance(t, dict) or t.get("i") != s["i"]:
            errs.append("#%d i 不一致" % k)
            continue
        fr = s["fr"]
        fr_core = INTERP_RE.sub("", TAG_RE.sub("", fr))
        zh = t.get("zh")
        if not isinstance(zh, str) or not zh.strip():
            errs.append("#%d 空译文" % s["i"])
            continue
        if ("\n" in zh or "\r" in zh or "\t" in zh):
            if not ("\n" in fr) or zh.count("\n") > fr.count("\n") or "\r" in zh or "\t" in zh:
                errs.append("#%d 含换行/制表或换行数超过原文" % s["i"])
        if zh != zh.strip(" \t"):
            errs.append("#%d 首尾空白" % s["i"])
        if zh == fr and any(c.isalpha() for c in fr_core) and fr.strip() not in ALLOW_IDENTICAL:
            errs.append("#%d 与原文相同" % s["i"])
        elif (not CJK_RE.search(zh) and LETTER_RE.search(fr_core)
              and fr.strip() not in ALLOW_IDENTICAL):
            errs.append("#%d 无中文: %r" % (s["i"], zh[:30]))
        tf = [x for x in TAG_RE.findall(fr) if not x.startswith("{#")]
        tz = [x for x in TAG_RE.findall(zh) if not x.startswith("{#")]
        if tf != tz:
            errs.append("#%d 标签不一致" % s["i"])
        if INTERP_RE.findall(fr) != INTERP_RE.findall(zh):
            errs.append("#%d 插值不一致" % s["i"])
        if sorted(PCT_RE.findall(fr)) != sorted(PCT_RE.findall(zh)):
            errs.append("#%d %%格式符不一致" % s["i"])
        if len(fr) and (len(zh) / float(len(fr)) < 0.15 or len(zh) / float(len(fr)) > 1.60):
            warns.append("#%d 长度比 %.2f" % (s["i"], len(zh) / float(len(fr))))
    return errs, warns


def main():
    manifest = load(os.path.join(BATCH_DIR, "manifest.json"))
    bad = 0
    missing = []
    for b in manifest["batches"]:
        name = b["batch"]
        tp = os.path.join(TR_DIR, name + ".json")
        if not os.path.exists(tp):
            missing.append(name)
            continue
        batch = load(os.path.join(BATCH_DIR, name + ".json"))
        try:
            tr = load(tp)
        except Exception as e:
            print("FAIL %s: JSON 解析失败 %s" % (name, e))
            bad += 1
            continue
        errs, warns = check(batch, tr)
        if errs:
            bad += 1
            print("FAIL %s (%d 条错误)" % (name, len(errs)))
            for e in errs[:6]:
                print("   E", e)
        else:
            print("PASS %s (%d 条, %d 警告)" % (name, b["count"], len(warns)))
    if missing:
        print("缺译文批次: %s" % " ".join(missing))
    print("== 汇总: %d 批通过, %d 批失败, %d 批缺失 =="
          % (len(manifest["batches"]) - bad - len(missing), bad, len(missing)))
    return 1 if (bad or (missing and "--allow-missing" not in sys.argv)) else 0


if __name__ == "__main__":
    sys.exit(main())
