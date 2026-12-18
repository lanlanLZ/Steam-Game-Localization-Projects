# -*- coding: utf-8 -*-
"""校验单个批次的译文文件。

用法:
    python tools/check_batch.py data/batches/d01.json data/translations/d01.json

规则（任一 error 即失败，退出码 1）:
  - 条目数、顺序、i 与输入一致；每条都有非空 zh
  - 不含换行/制表符；首尾无空格
  - {标签} 序列与原文完全一致（顺序、数量、大小写）
  - [插值] 序列与原文完全一致
  - % 格式符集合与原文一致
  - 译文包含中文；译文不得与法文原文相同
警告（不影响通过）: 长度比例异常、疑似残留法语
"""
import json
import io
import os
import re
import sys

TAG_RE = re.compile(r"\{[^{}]*\}")
INTERP_RE = re.compile(r"\[[^\[\]]*\]")
PCT_RE = re.compile(r"%[-+ 0#]*[0-9]*(?:\.[0-9]+)?[a-zA-Z%]")
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")


def load(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    if len(sys.argv) != 3:
        print("usage: python tools/check_batch.py <batch.json> <translation.json>")
        return 2
    batch = load(sys.argv[1])
    tr = load(sys.argv[2])
    src = batch["entries"]
    name = batch["batch"]

    errors = []
    warns = []

    if tr.get("batch") != name:
        errors.append("batch 字段不匹配: 期望 %s, 实际 %r" % (name, tr.get("batch")))
    out = tr.get("entries")
    if not isinstance(out, list):
        print("FAIL %s: 缺少 entries 列表" % name)
        return 1
    if len(out) != len(src):
        errors.append("条目数不一致: 期望 %d, 实际 %d" % (len(src), len(out)))

    n = min(len(out), len(src))
    for k in range(n):
        s = src[k]
        t = out[k]
        if not isinstance(t, dict):
            errors.append("#%d 条目不是对象" % k)
            continue
        if t.get("i") != s["i"]:
            errors.append("#%d i 不一致: 期望 %r, 实际 %r" % (k, s["i"], t.get("i")))
        fr = s["fr"]
        fr_core = INTERP_RE.sub("", TAG_RE.sub("", fr))
        zh = t.get("zh")
        if not isinstance(zh, str) or not zh.strip():
            errors.append("#%d (id=%s) 缺少译文" % (s["i"], s.get("id") or s["fr"][:20]))
            continue
        if ("\n" in zh or "\r" in zh or "\t" in zh):
            if not ("\n" in fr) or zh.count("\n") > fr.count("\n") or "\r" in zh or "\t" in zh:
                errors.append("#%d (id=%s) 译文含换行/制表符或换行数超过原文" % (s["i"], s.get("id") or ""))
        if zh != zh.strip(" \t"):
            errors.append("#%d (id=%s) 译文首尾有空白" % (s["i"], s.get("id") or ""))
        if zh == fr and any(c.isalpha() for c in fr_core):
            errors.append("#%d (id=%s) 译文与原文相同" % (s["i"], s.get("id") or ""))
        elif not CJK_RE.search(zh):
            # 原文本身只有省略号/标点（如 "..."）时，允许译成「……」等纯标点
            if re.search(r"[A-Za-z\u00c0-\u024f0-9]", fr_core):
                errors.append("#%d (id=%s) 译文中没有中文: %r"
                              % (s["i"], s.get("id") or "", zh[:30]))
        # 标签 / 插值 / 格式符
        tf = [x for x in TAG_RE.findall(fr) if not x.startswith("{#")]
        tz = [x for x in TAG_RE.findall(zh) if not x.startswith("{#")]
        if tf != tz:
            errors.append(
                "#%d (id=%s) 标签不一致: 原文 %r 译文 %r" % (s["i"], s.get("id") or "", tf, tz)
            )
        inf = INTERP_RE.findall(fr)
        inz = INTERP_RE.findall(zh)
        if inf != inz:
            errors.append(
                "#%d (id=%s) 插值不一致: 原文 %r 译文 %r" % (s["i"], s.get("id") or "", inf, inz)
            )
        pf = sorted(PCT_RE.findall(fr))
        pz = sorted(PCT_RE.findall(zh))
        if pf != pz:
            errors.append(
                "#%d (id=%s) %%格式符不一致: 原文 %r 译文 %r" % (s["i"], s.get("id") or "", pf, pz)
            )
        if len(fr) > 0:
            ratio = len(zh) / float(len(fr))
            if ratio < 0.15 or ratio > 1.60:
                warns.append("#%d 长度比例异常 %.2f: %r" % (s["i"], ratio, zh[:40]))
        if re.search(r"[a-zàâçéèêëîïôûùüÿœæ]{4,} [a-zàâçéèêëîïôûùüÿœæ]{3,}", zh):
            warns.append("#%d 疑似残留法语: %r" % (s["i"], zh[:60]))

    print("== %s ==" % name)
    print("条目: 输入 %d / 输出 %d" % (len(src), len(out)))
    if warns:
        print("警告 %d 条:" % len(warns))
        for w in warns[:12]:
            print("  W", w)
    if errors:
        print("错误 %d 条:" % len(errors))
        for e in errors[:25]:
            print("  E", e)
        if len(errors) > 25:
            print("  ... 还有 %d 条" % (len(errors) - 25))
        print("FAIL")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
