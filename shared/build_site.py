#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""根据 index.json 生成纸墨手账风的展示页 index.html 与统计横幅 docs/assets/overview.svg。

用法：
    python shared/build_site.py
    python shared/build_site.py --check   # 只检查是否最新，不改文件

页面的静态样式和交互在 docs/assets/site.css、docs/assets/site.js；
HTML 模板在 templates/site/index.html。横幅的字形来自 shared/wenkai_glyphs.py
（霞鹜文楷 OFL 子集），不依赖查看者系统里是否安装了同款字体。
"""
from __future__ import annotations

import argparse
import html
import math
import random
import re
import sys
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape as xml_escape

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "site" / "index.html"
SITE = ROOT / "index.html"
OVERVIEW = ROOT / "docs" / "assets" / "overview.svg"
REPO_URL = "https://github.com/lanlanLZ/Steam-Game-Localization-Projects"

try:  # 字形子集和脚本放在同一目录
    from wenkai_glyphs import GLYPHS
except Exception:  # pragma: no cover - 缺子集时退回系统字体
    GLYPHS = {}

USED: set[str] = set()

# 纸墨配色：米色纸底、墨黑线、粉彩点缀（与角标项目的统计图同一套）
PAPER = "#FBF6EA"
CARD = "#FFFDF6"
INK = "#26221C"
SUB = "#6B6457"
RULE = "#D9CDB4"
HILITE = "#FFF6DE"
BLUE = "#8FC7E8"
BLUE_T = "#2E7FB0"
AMBER = "#F5C46B"
AMBER_T = "#B98423"
GREEN = "#9BD7A8"
GREEN_T = "#3F8F5E"
FONT = "KaiTi, STKaiti, 'LXGW WenKai', 'Kaiti SC', 'Noto Serif CJK SC', serif"


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def num(x: float) -> str:
    return f"{x:.2f}".rstrip("0").rstrip(".")


def rough_rect(x: float, y: float, w: float, h: float, r: float = 10, amp: float = 1.2, seed: int = 1) -> str:
    """带确定性抖动的圆角矩形路径，模仿手绘墨线。"""
    r = max(0.0, min(float(r), w / 2.0, h / 2.0))
    rnd = random.Random(seed)
    pts: list[tuple[float, float]] = []

    def line(x1: float, y1: float, x2: float, y2: float, n: int) -> None:
        for i in range(n):
            t = i / n
            pts.append((x1 + (x2 - x1) * t + rnd.uniform(-amp, amp) * 0.25,
                        y1 + (y2 - y1) * t + rnd.uniform(-amp, amp) * 0.25))

    def arc(cx: float, cy: float, a0: float, a1: float, n: int) -> None:
        for i in range(n):
            a = a0 + (a1 - a0) * (i / n)
            rr = r + rnd.uniform(-amp, amp) * 0.35
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))

    line(x + r, y, x + w - r, y, 30)
    arc(x + w - r, y + r, -1.5708, 0, 6)
    line(x + w, y + r, x + w, y + h - r, 14)
    arc(x + w - r, y + h - r, 0, 1.5708, 6)
    line(x + w - r, y + h, x + r, y + h, 30)
    arc(x + r, y + h - r, 1.5708, 3.1416, 6)
    line(x, y + h - r, x, y + r, 14)
    arc(x + r, y + r, 3.1416, 4.7124, 6)
    pts.append(pts[0])
    return "M " + " L ".join(f"{p[0]:.2f} {p[1]:.2f}" for p in pts) + " Z"


def label(x: float, y: float, text: object, size: float = 14, color: str = SUB, weight: str = "400") -> str:
    """优先把文字画成文楷字形路径，跨平台显示一致；缺字时退回系统楷体。"""
    s = str(text)
    if not GLYPHS or any(ch not in GLYPHS for ch in s):
        return (f'<text x="{num(x)}" y="{num(y)}" fill="{color}" font-size="{num(size)}" font-weight="{weight}" '
                f'font-family="{FONT}">{xml_escape(s)}</text>')
    k = size / 1000.0
    stroke = 0 if weight in ("400", "normal") else (22 if weight in ("700", "bold") else 14)
    head = f'<g transform="translate({num(x)} {num(y)}) scale({k:.5f})" fill="{color}"'
    if stroke:
        head += f' stroke="{color}" stroke-width="{stroke}" stroke-linejoin="round"'
    parts = [head + ">"]
    adv = 0.0
    for ch in s:
        d, a = GLYPHS[ch]
        USED.add(ch)
        if d:
            parts.append(f'<use href="#g{ord(ch):X}" x="{num(adv)}"/>')
        adv += a
    parts.append("</g>")
    return "".join(parts)


def label_width(text: object, size: float) -> float:
    s = str(text)
    if GLYPHS and all(ch in GLYPHS for ch in s):
        return sum(GLYPHS[ch][1] for ch in s) * size / 1000.0
    return len(s) * size * 0.62


def _stats(payload: dict) -> dict:
    projects = payload.get("projects", [])
    counts = {tier: 0 for tier in ("A", "B", "C")}
    for project in projects:
        tier = project.get("tier")
        if tier in counts:
            counts[tier] += 1
    return {
        "total": len(projects),
        "A": counts["A"],
        "B": counts["B"],
        "C": counts["C"],
        "releases": sum(1 for project in projects if project.get("release_tag")),
        "updated": max((str(project.get("updated", "")) for project in projects), default="") or "—",
    }


def render_cards(payload: dict) -> str:
    """返回项目卡片的 HTML 片段（每张卡片靠 data-tier / data-search 供筛选）。"""
    cards: list[str] = []
    tier_short = {
        "A": "A 档 · 完整可复现",
        "B": "B 档 · 部分可复现",
        "C": "C 档 · 仅存档",
    }
    for project in payload.get("projects", []):
        tier = str(project.get("tier", "C"))
        slug = str(project.get("slug", ""))
        name = str(project.get("name", slug))
        name_en = str(project.get("name_en") or slug)
        appid = project.get("appid")
        version = str(project.get("version", ""))
        summary = str(project.get("summary", ""))
        engine = str(project.get("engine", ""))
        method = str(project.get("method", ""))
        release_tag = project.get("release_tag")

        project_url = f"{REPO_URL}/blob/main/projects/{quote(slug)}/README.md"
        if release_tag:
            release_url = f"{REPO_URL}/releases/tag/{quote(str(release_tag), safe='-._~')}"
            release_html = (
                f'<a class="card-link card-link-release" href="{_esc(release_url)}" '
                f'target="_blank" rel="noopener">下载补丁 <span aria-hidden="true">↗</span></a>'
            )
        else:
            release_html = '<span class="card-link is-disabled">暂不提供成品</span>'

        appid_text = f"AppID {appid}" if appid is not None else "AppID 未记录"
        search_blob = " ".join(
            str(part) for part in (name, name_en, appid or "", engine, method, tier, version, summary, slug)
        ).lower()
        cards.append(
            "\n".join(
                [
                    f'          <article class="project-card tier-{_esc(tier)}" data-tier="{_esc(tier)}" data-search="{_esc(search_blob)}">',
                    '            <span class="ink-outline" aria-hidden="true"></span>',
                    '            <div class="card-top">',
                    f'              <span class="tier-pill"><i></i>{_esc(tier_short.get(tier, tier))}</span>',
                    f'              <span class="card-version">v{_esc(version)}</span>',
                    '            </div>',
                    f'            <h3 class="card-title"><a href="{_esc(project_url)}" target="_blank" rel="noopener">{_esc(name)}</a></h3>',
                    f'            <p class="card-sub"><span>{_esc(name_en)}</span><span class="card-appid">{_esc(appid_text)}</span></p>',
                    f'            <p class="card-summary">{_esc(summary)}</p>',
                    f'            <p class="card-engine"><span class="engine-label">引擎</span><span>{_esc(engine)}</span></p>',
                    '            <div class="card-foot">',
                    f'              <a class="card-link" href="{_esc(project_url)}" target="_blank" rel="noopener">项目说明 <span aria-hidden="true">↗</span></a>',
                    f"              {release_html}",
                    '            </div>',
                    '          </article>',
                ]
            )
        )
    return "\n".join(cards)


def render_overview_svg(payload: dict) -> str:
    """生成 README 与文档共用的 1200×300 纸墨风统计横幅（确定性输出）。"""
    global USED
    USED = set()
    stats = _stats(payload)
    total, a, b, c = stats["total"], stats["A"], stats["B"], stats["C"]
    releases, updated = stats["releases"], stats["updated"]

    aria = (
        f"工程库数据概览：{total} 个工程，A 档 {a} 个，B 档 {b} 个，C 档 {c} 个，"
        f"已发布 {releases} 个 Release 成品包，数据更新于 {updated}"
    )

    out: list[str] = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" '
        f'role="img" aria-label="{xml_escape(aria)}">'
    )
    out.append("  <title>Steam 游戏汉化工程库 · 数据概览</title>")
    # 米色纸底 + 抖动墨线外框
    out.append(
        f'  <path d="{rough_rect(3, 3, 1194, 294, 16, 1.4, 31)}" fill="{PAPER}" stroke="{INK}" '
        f'stroke-width="2.2" stroke-linejoin="round"/>'
    )

    # 标题区
    out.append("  " + label(46, 60, "汉化工程库概览", 34, INK, "700"))
    out.append("  " + label(46, 92, f"{total} 个工程 · A 档 {a} 个 · B 档 {b} 个 · C 档 {c} 个 · {releases} 个成品包", 15, SUB))
    out.append("  " + label(46, 120, f"译表、脚本和踩坑记录，都摊在这儿。数据来自 index.json · 更新于 {updated}", 12.5, SUB))

    # 右上角 A 档小标签（跟统计图的圆角描边小牌同一做法）
    out.append(
        f'  <path d="{rough_rect(906, 36, 248, 36, 18, 0.8, 43)}" fill="{HILITE}" stroke="{INK}" '
        f'stroke-width="1.3" stroke-linejoin="round"/>'
    )
    out.append(f'  <circle cx="928" cy="54" r="4.2" fill="none" stroke="{SUB}" stroke-width="1.4"/>')
    out.append("  " + label(940, 58.5, f"A 档 · 完整可复现：{a} 个", 13, INK))

    # 四张纸片数据卡
    metrics = [
        (str(total), "个工程", "工程总数", "份公开的工程档案", INK, INK, 51),
        (str(b), "个", "B 档 · 部分可复现", "译表、脚本、文档大多还在", BLUE, BLUE_T, 52),
        (str(c), "个", "C 档 · 仅存档", "能翻能看，不保证重建", AMBER, AMBER_T, 53),
        (str(releases), "个", "Releases", "可下载的成品包", GREEN, GREEN_T, 54),
    ]
    card_y, card_h, card_w = 146, 114, 268
    for i, (value, unit, title, sub, dot, value_color, seed) in enumerate(metrics):
        x = 40 + i * (card_w + 16)
        out.append(
            f'  <path d="{rough_rect(x, card_y, card_w, card_h, 12, 1.05, seed)}" fill="{CARD}" '
            f'stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
        )
        out.append(
            f'  <circle cx="{x + 25}" cy="{card_y + 25}" r="4.5" fill="{dot}" stroke="{INK}" stroke-width="0.9"/>'
        )
        out.append("  " + label(x + 38, card_y + 30, title, 14, SUB))
        out.append("  " + label(x + 20, card_y + 82, value, 40, value_color, "700"))
        out.append("  " + label(x + 20 + label_width(value, 40) + 8, card_y + 80, unit, 13, SUB))
        out.append("  " + label(x + 20, card_y + 101, sub, 12, SUB))

    # 页脚：虚线 + 档位说明
    out.append(f'  <line x1="46" y1="272" x2="1154" y2="272" stroke="{RULE}" stroke-width="1.2" stroke-dasharray="6 6"/>')
    caption = (
        "A 档暂未达到 · B 档需自备部分依赖 · C 档只作存档"
        if a == 0
        else "A 档完整可复现 · B 档需自备部分依赖 · C 档只作存档"
    )
    out.append("  " + label(46, 290, caption, 12, SUB))
    right_text = f"合计 {total} 个工程"
    out.append("  " + label(1154 - label_width(right_text, 12), 290, right_text, 12, SUB))
    out.append("</svg>")

    # 把用到的字形路径放进 <defs>，<use> 引用，跨平台一致
    body = "\n".join(out)
    defs = ""
    if USED:
        items = []
        for ch in sorted(USED):
            d, _a = GLYPHS[ch]
            if d:
                items.append(f'<path id="g{ord(ch):X}" d="{d}"/>')
        if items:
            defs = "<defs>" + "".join(items) + "</defs>\n"
    if defs:
        marker = body.index(">", body.index("<svg")) + 1
        body = body[:marker] + "\n" + defs + body[marker:]
    return body + "\n"


def render_index_html(payload: dict) -> str:
    stats = _stats(payload)
    template = TEMPLATE.read_text(encoding="utf-8")
    a_empty = stats["A"] == 0
    replacements = {
        "{{TOTAL}}": str(stats["total"]),
        "{{TIER_A}}": str(stats["A"]),
        "{{TIER_B}}": str(stats["B"]),
        "{{TIER_C}}": str(stats["C"]),
        "{{RELEASES}}": str(stats["releases"]),
        "{{UPDATED}}": html.escape(stats["updated"]),
        "{{TIER_A_STATUS}}": (
            "这一档还空着。等哪天真跑通了再放进来，不提前占位。"
            if a_empty else f"目前已有 {stats['A']} 个工程走到这一档，详情见上方项目卡片。"
        ),
        "{{TIER_ABOUT_TEXT}}": (
            f"旧工程缺的中间文件没有重做，找不到授权的旧译也没有硬放。所以当前 A 档 {stats['A']} 个、"
            f"B 档 {stats['B']} 个、C 档 {stats['C']} 个。以后把缺的补回来、重新跑通了，再往上调。"
        ),
        "{{PROJECT_CARDS}}": render_cards(payload),
    }
    missing = sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", template)) - set(replacements))
    if missing:
        raise ValueError("templates/site/index.html 中还有未提供的占位符: " + ", ".join(missing))
    output = template
    for key, value in replacements.items():
        output = output.replace(key, value)
    return output


def render(payload: dict) -> dict[str, str]:
    """返回 {相对仓库根的路径: 期望文件内容}，供生成与体检复用。"""
    return {
        "index.html": render_index_html(payload),
        "docs/assets/overview.svg": render_overview_svg(payload),
    }


def build(payload: dict, check_only: bool = False) -> list[str]:
    """生成或检查展示页与统计横幅；返回发生变化的相对路径列表。"""
    outputs = render(payload)
    stale: list[str] = []
    for rel, expected in outputs.items():
        path = ROOT / rel
        current = path.read_text(encoding="utf-8") if path.is_file() else None
        if current != expected:
            stale.append(rel)
            if not check_only:
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("w", encoding="utf-8", newline="\n") as handle:
                    handle.write(expected)
    return stale


def main() -> int:
    ap = argparse.ArgumentParser(description="生成展示页 index.html 与统计横幅 overview.svg")
    ap.add_argument("--check", action="store_true", help="只检查是否最新，不写入文件")
    args = ap.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build_index import index_payload, load_projects  # noqa: E402

    try:
        payload = index_payload(load_projects())
        stale = build(payload, check_only=args.check)
    except (ValueError, OSError) as exc:
        print(f"[x] {exc}")
        return 1
    if args.check:
        if stale:
            print("[x] 以下展示文件不是最新，请运行 python shared/build_site.py：" + ", ".join(stale))
            return 1
        print("[ok] index.html 与 docs/assets/overview.svg 均为最新")
        return 0
    if stale:
        print(f"[ok] 已更新 {', '.join(stale)}")
    else:
        print("[ok] index.html 与 docs/assets/overview.svg 已是最新")
    return 0


if __name__ == "__main__":
    sys.exit(main())
