#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合并 review/name-review/gN_zh.tsv → lang/zh_names.txt（校验原文与 gN.txt 一一对应）。

用法：
    python tools/merge_names.py            # 重新生成 lang/zh_names.txt
    python tools/merge_names.py --check    # 只比较当前 lang/zh_names.txt 是否与分片一致
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REVIEW = ROOT / "lang" / "review" / "name-review"
DEFAULT_OUT = ROOT / "lang" / "zh_names.txt"
GROUPS = range(1, 9)


def load_src(review_dir: Path, i: int) -> list[str]:
    p = review_dir / f"g{i}.txt"
    with open(p, encoding="utf-8-sig") as f:
        return [l.rstrip("\r\n") for l in f if l.strip()]


def load_zh(review_dir: Path, i: int):
    p = review_dir / f"g{i}_zh.tsv"
    if not p.exists():
        return None
    rows = []
    with open(p, encoding="utf-8-sig") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip("\r\n")
            if not line.strip():
                continue
            if "\t" not in line:
                raise SystemExit(f"g{i}_zh.tsv 第 {n} 行没有 TAB: {line!r}")
            k, v = line.split("\t", 1)
            rows.append((k, v.strip()))
    return rows


def generate(review_dir: Path) -> tuple[list[tuple[str, str]], list[str]]:
    total = ok = 0
    out: list[tuple[str, str]] = []
    problems: list[str] = []
    for i in GROUPS:
        src = load_src(review_dir, i)
        zh = load_zh(review_dir, i)
        if zh is None:
            problems.append(f"g{i} 缺输出")
            continue
        total += len(src)
        if len(src) != len(zh):
            problems.append(f"g{i} 行数不符 src={len(src)} zh={len(zh)}")
            continue
        for k, (o, t) in zip(src, zh):
            if k.strip() != o.strip():
                problems.append(f"g{i} 原文不符: {k!r} vs {o!r}")
                break
            if not t.strip():
                problems.append(f"g{i} 空译文: {k!r}")
                continue
            out.append((k, t))
            ok += 1
    print(f"源条目 {total} / 写出 {ok} / 文件 {review_dir}")

    # 可选：审校合并后的定稿修订（术语统一 / 对齐游戏内官中）
    override = review_dir / "final-overrides.tsv"
    if override.is_file():
        pos = {k: i for i, (k, _) in enumerate(out)}
        applied = 0
        for line in override.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            if "\t" not in line:
                problems.append(f"final-overrides.tsv 行缺少 TAB: {line!r}")
                continue
            k, v = line.split("\t", 1)
            v = v.strip()
            if k not in pos:
                problems.append(f"final-overrides.tsv 找不到条目: {k!r}")
                continue
            if not v:
                problems.append(f"final-overrides.tsv 译文为空: {k!r}")
                continue
            out[pos[k]] = (k, v)
            applied += 1
        print(f"  final-overrides.tsv 定稿修订 {applied} 条")
    return out, problems


def main() -> int:
    ap = argparse.ArgumentParser(description="合并名称审校分片为 zh_names.txt")
    ap.add_argument("--review-dir", default=str(DEFAULT_REVIEW))
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--check", action="store_true", help="只检查是否一致，不写文件")
    args = ap.parse_args()

    review_dir = Path(args.review_dir).expanduser().resolve()
    out_path = Path(args.out).expanduser().resolve()
    if not review_dir.is_dir():
        print(f"[x] 审校目录不存在: {review_dir}")
        return 1
    out, problems = generate(review_dir)
    text = "".join(f"{k}={v}\n" for k, v in out)
    if args.check:
        current = out_path.read_text(encoding="utf-8") if out_path.is_file() else None
        if current == text and not problems:
            print(f"[ok] {out_path.name} 与审校分片合并结果一致（{len(out)} 条）")
            return 0
        print(f"[x] {out_path.name} 与分片合并结果不一致（当前 {0 if current is None else len(current.splitlines())} 行，期望 {len(out)} 条）")
        return 1
    out_path.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {out_path}  {len(out)} entries")
    if problems:
        print(f"问题 {len(problems)} 条:")
        for p in problems[:20]:
            print("  -", p)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
