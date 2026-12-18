#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 review/official-fix 的 chunk_N_fixed.tsv 合并成 XUnity 译表 zh_fix.txt（官中纠错）。

用法：
    python tools/merge_fixes.py            # 重新生成 lang/zh_fix.txt
    python tools/merge_fixes.py --check    # 只比较当前 lang/zh_fix.txt 是否与分片一致
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REVIEW = ROOT / "lang" / "review" / "official-fix"
DEFAULT_OUT = ROOT / "lang" / "zh_fix.txt"


def load_tsv(path: Path, mincols: int = 3):
    rows = []
    with open(path, encoding="utf-8-sig") as f:
        for ln, line in enumerate(f, 1):
            line = line.rstrip("\n").rstrip("\r")
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) < mincols:
                print(f"  [skip] {path.name}:{ln} 列数={len(parts)}")
                continue
            idx = parts[0].strip()
            if not idx.isdigit():
                continue  # 表头
            if mincols == 2:
                rows.append((idx, parts[1], None))
            else:
                rows.append((idx, parts[1], "\t".join(parts[2:])))
    return rows


def generate(review_dir: Path) -> tuple[list[str], int]:
    originals: dict[str, str] = {}
    for p in sorted(review_dir.glob("chunk_*.tsv")):
        if p.name.endswith("_fixed.tsv"):
            continue
        for idx, src, _ in load_tsv(p, mincols=2):
            originals[idx] = src
    print("原始条目:", len(originals))

    out: list[str] = []
    seen: set[str] = set()
    bad = 0
    stats = []
    for p in sorted(review_dir.glob("chunk_*_fixed.tsv")):
        rows = load_tsv(p)
        kept = 0
        for idx, src, dst in rows:
            if idx not in originals:
                print(f"  [bad-index] {p.name} {idx}")
                bad += 1
                continue
            if src != originals[idx]:
                print(f"  [src-mismatch] {idx}\n    got: {src[:60]!r}\n    exp: {originals[idx][:60]!r}")
                bad += 1
                continue
            if not dst.strip() or dst == src:
                continue
            key = src.replace("\n", "\\n")
            if key in seen:
                continue
            seen.add(key)
            val = dst.replace("\n", "\\n")
            out.append(f"{key}={val}")
            kept += 1
        stats.append((p.name, len(rows), kept))
    for name, n, kept in stats:
        print(f"  {name:<22} 提交 {n:3d} 条，采用 {kept:3d} 条")
    print("合并后:", len(out), "条；异常:", bad)

    # 可选：审校合并后的定稿修订（v1.0.2 术语统一等）；value 为空表示删除该条
    override = review_dir / "final-overrides.tsv"
    if override.is_file():
        rows = []
        for line in override.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            if "\t" not in line:
                print(f"[x] {override.name} 行缺少 TAB: {line!r}")
                return out, bad + 1
            k, v = line.split("\t", 1)
            rows.append((k, v))
        applied = 0
        for k, v in rows:
            idx = next((i for i, item in enumerate(out) if item.split("=", 1)[0] == k), None)
            if idx is None:
                print(f"[x] 定稿修订找不到条目: {k!r}")
                bad += 1
                continue
            if v == "":
                del out[idx]
            else:
                out[idx] = f"{k}={v}"
            applied += 1
        print(f"  final-overrides.tsv  定稿修订 {applied} 条（删除或改写）")
    print("定稿后:", len(out), "条；异常:", bad)
    return out, bad


def main() -> int:
    ap = argparse.ArgumentParser(description="合并官方审校分片为 zh_fix.txt")
    ap.add_argument("--review-dir", default=str(DEFAULT_REVIEW))
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--check", action="store_true", help="只检查是否一致，不写文件")
    args = ap.parse_args()

    review_dir = Path(args.review_dir).expanduser().resolve()
    out_path = Path(args.out).expanduser().resolve()
    if not review_dir.is_dir():
        print(f"[x] 审校目录不存在: {review_dir}")
        return 1
    out, bad = generate(review_dir)
    text = "\n".join(out) + "\n"
    if args.check:
        current = out_path.read_text(encoding="utf-8") if out_path.is_file() else None
        if current == text and bad == 0:
            print(f"[ok] {out_path.name} 与审校分片合并结果一致（{len(out)} 条）")
            return 0
        print(f"[x] {out_path.name} 与分片合并结果不一致（当前 {0 if current is None else len(current.splitlines())} 行，期望 {len(out)} 条）")
        return 1
    out_path.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {out_path}  {len(out)} entries")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
