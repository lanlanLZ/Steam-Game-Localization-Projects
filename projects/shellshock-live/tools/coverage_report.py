#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""统计一次游戏会话的汉化覆盖情况（读 BepInEx/LogOutput.log，需配置 EnableLog=True）。

用法：
    python tools/coverage_report.py --log "X:/path/to/ShellShock Live/BepInEx/LogOutput.log"
    python tools/coverage_report.py --log LogOutput.log --lang-dir lang --out report.txt
输出：
    - 本会话出现过的文本总数 / 已翻译 / 未翻译 / 未翻译中疑似 UI 文案数
    - 正则命中条数
    - 每张正式译表的总条数与本会话命中数
    - 未翻译且疑似 UI 文案（按出现顺序，最多列 200 条）
"""
from __future__ import annotations

import argparse
import collections
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LANG = ROOT / "lang"
CJK = re.compile(r"[\u4e00-\u9fff]")
NAME_HINT = re.compile(r"^[A-Za-z0-9_.\-\[\](){}| ]{1,24}$")


def session_lines(path: Path) -> list[str]:
    """只取最后一次会话（以 BepInEx 横幅为界）。"""
    txt = path.read_text(encoding="utf-8", errors="replace").split("\n")
    idx = [i for i, l in enumerate(txt) if "BepInEx 6.0.0" in l and "- ShellShockLive" in l]
    return txt[idx[-1]:] if idx else txt


def pairs(lines: list[str]) -> list[tuple[str, str]]:
    """Completed: 'src' => 'dst'"""
    out = []
    for l in lines:
        m = re.search(r"Completed: '(.*)' => '(.*)'$", l)
        if m:
            out.append((m.group(1), m.group(2)))
    return out


def regexes(lines: list[str]) -> list[tuple[str, str]]:
    out = []
    for l in lines:
        m = re.search(r"Regex lookup: '(.*)' => '(.*)'$", l)
        if m:
            out.append((m.group(1), m.group(2)))
    return out


def looks_like_ui(s: str) -> bool:
    if not s.strip():
        return False
    if CJK.search(s):
        return False
    if len(s) > 60:
        return False
    if re.fullmatch(r"[\d\s.,:%+\-x/]+", s, re.I):
        return False
    if s.endswith("'s Game"):
        return False
    return True


def load_dict(path: Path) -> dict[str, str]:
    d: dict[str, str] = {}
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if not line.strip() or "=" not in line:
                continue
            k, v = line.split("=", 1)
            d[k] = v
    return d


def main() -> int:
    ap = argparse.ArgumentParser(description="统计一次游戏会话的汉化覆盖率")
    ap.add_argument("--log", required=True, help="BepInEx/LogOutput.log 路径")
    ap.add_argument("--lang-dir", default=str(DEFAULT_LANG), help="正式译表目录，默认仓库 lang/")
    ap.add_argument("--out", default=None, help="可选：报告另存路径")
    a = ap.parse_args()

    log_path = Path(a.log).expanduser().resolve()
    lang_dir = Path(a.lang_dir).expanduser().resolve()
    if not log_path.is_file():
        print(f"[x] 找不到日志: {log_path}")
        return 1
    if not lang_dir.is_dir():
        print(f"[x] 找不到译表目录: {lang_dir}")
        return 1

    lines = session_lines(log_path)
    ps = pairs(lines)
    rx = regexes(lines)

    uniq: collections.OrderedDict[str, str] = collections.OrderedDict()
    for s, d in ps:
        uniq.setdefault(s, d)

    translated = {s: d for s, d in uniq.items() if s != d}
    untranslated = {s: d for s, d in uniq.items() if s == d}
    ui_gap = {s: d for s, d in untranslated.items() if looks_like_ui(s)}

    hit: dict[str, tuple[int, list[str]]] = {}
    for p in sorted(lang_dir.glob("zh_*.txt")):
        d = load_dict(p)
        used = [k for k in d if k in uniq]
        hit[p.name] = (len(d), used)

    buf = []
    buf.append(f"会话日志: {log_path}")
    buf.append("文本条数(去重): %d  已翻译: %d  未翻译: %d  其中疑似 UI 文案: %d"
               % (len(uniq), len(translated), len(untranslated), len(ui_gap)))
    buf.append("正则命中: %d 条(去重 %d)" % (len(rx), len({x for x in rx})))
    buf.append("")
    for name, (total, used) in hit.items():
        buf.append("%s: 共 %d 条，本会话命中 %d 条" % (name, total, len(used)))
    buf.append("")
    buf.append("== 未翻译且疑似 UI 文案（按出现顺序，前 200 条）==")
    for i, s in enumerate(ui_gap):
        if i >= 200:
            buf.append("... 还有 %d 条" % (len(ui_gap) - 200))
            break
        buf.append("  " + s)

    out = "\n".join(buf)
    print(out)
    if a.out:
        Path(a.out).write_text(out + "\n", encoding="utf-8", newline="\n")
        print("\n报告已写入", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
