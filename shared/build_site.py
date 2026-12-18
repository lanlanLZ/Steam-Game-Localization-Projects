#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""根据 index.json 数据生成展示页 index.html 与统计横幅 docs/assets/overview.svg。

用法：
    python shared/build_site.py
    python shared/build_site.py --check   # 只检查是否最新，不改文件

页面的静态样式和交互在 docs/assets/site.css、docs/assets/site.js；
HTML 模板在 templates/site/index.html。所有图标、横幅都是仓库里的本地文件。
"""
from __future__ import annotations

import argparse
import html
import sys
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "site" / "index.html"
SITE = ROOT / "index.html"
OVERVIEW = ROOT / "docs" / "assets" / "overview.svg"
REPO_URL = "https://github.com/lanlanLZ/Steam-Game-Localization-Projects"

TIER_SHORT = {
    "A": "A 档 · 完整可复现",
    "B": "B 档 · 部分可复现",
    "C": "C 档 · 仅存档",
}
TIER_METRIC_LABEL = {
    "A": "A 档 · 完整可复现",
    "B": "B 档 · 部分可复现",
    "C": "C 档 · 仅存档",
}
TIER_COLOR = {"A": "#4ade80", "B": "#66c0f4", "C": "#e6a860"}
TIER_GRADIENT = {"A": "barA", "B": "barB", "C": "barC"}
SANS_STACK = "'Segoe UI','PingFang SC','Microsoft YaHei','Noto Sans CJK SC','Noto Sans SC',sans-serif"


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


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
                    '            <div class="card-top">',
                    f'              <span class="tier-pill"><i></i>{_esc(TIER_SHORT.get(tier, tier))}</span>',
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
    """生成 README 与文档共用的 1200×300 统计横幅（纯字符串，确定性输出）。"""
    stats = _stats(payload)
    total, a, b, c = stats["total"], stats["A"], stats["B"], stats["C"]
    releases, updated = stats["releases"], stats["updated"]

    bar_x, bar_y, bar_w, bar_h = 500, 192, 644, 14
    segments: list[str] = []
    nonzero = [(tier, {"A": a, "B": b, "C": c}[tier]) for tier in ("A", "B", "C") if {"A": a, "B": b, "C": c}[tier] > 0]
    if nonzero and total > 0:
        gap = 4 if len(nonzero) > 1 else 0
        usable = bar_w - gap * (len(nonzero) - 1)
        widths = [int(round(usable * count / total)) for _, count in nonzero]
        widths[-1] += usable - sum(widths)
        cursor = bar_x
        for (tier, _), width in zip(nonzero, widths):
            segments.append(
                f'      <rect x="{cursor}" y="{bar_y}" width="{width}" height="{bar_h}" fill="url(#{TIER_GRADIENT[tier]})"/>'
            )
            cursor += width + gap
    segments_svg = "\n".join(segments) if segments else (
        f'      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="#1a2d43"/>'
    )

    metrics = [
        (500, str(total), "个汉化工程", "#f1f7ff"),
        (662, str(b), TIER_METRIC_LABEL["B"], "#66c0f4"),
        (824, str(c), TIER_METRIC_LABEL["C"], "#e6a860"),
        (986, str(releases), "个 Release 成品包", "#4ade80"),
    ]
    metric_svg = []
    for x, value, label, color in metrics:
        metric_svg.append(
            "\n".join(
                [
                    f'    <text x="{x}" y="96" font-size="52" font-weight="700" letter-spacing="-1" fill="{color}">{xml_escape(value)}</text>',
                    f'    <text x="{x}" y="127" font-size="15" fill="#9cb3cb">{xml_escape(label)}</text>',
                    f'    <rect x="{x}" y="145" width="26" height="3" rx="1.5" fill="{color}" opacity="0.75"/>',
                ]
            )
        )

    caption = (
        "A 档暂未达到 · B 档需自备部分依赖 · C 档只作存档"
        if a == 0
        else "A 档完整可复现 · B 档需自备部分依赖 · C 档只作存档"
    )
    aria = (
        f"工程库数据概览：{total} 个工程，A 档 {a} 个，B 档 {b} 个，C 档 {c} 个，"
        f"已发布 {releases} 个 Release 成品包，数据更新于 {updated}"
    )
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" role="img" aria-label="' + xml_escape(aria) + '">',
        "  <title>Steam 游戏汉化工程库 · 数据概览</title>",
        "  <defs>",
        '    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">',
        '      <stop offset="0" stop-color="#11243a"/>',
        '      <stop offset="0.52" stop-color="#0c1829"/>',
        '      <stop offset="1" stop-color="#08111e"/>',
        "    </linearGradient>",
        '    <linearGradient id="frame" x1="0" y1="0" x2="1" y2="1">',
        '      <stop offset="0" stop-color="#4a8fbd" stop-opacity="0.75"/>',
        '      <stop offset="0.5" stop-color="#1f3a55"/>',
        '      <stop offset="1" stop-color="#1a3048"/>',
        "    </linearGradient>",
        '    <linearGradient id="barA" x1="0" y1="0" x2="1" y2="0">',
        '      <stop offset="0" stop-color="#2fae65"/>',
        '      <stop offset="1" stop-color="#4ade80"/>',
        "    </linearGradient>",
        '    <linearGradient id="barB" x1="0" y1="0" x2="1" y2="0">',
        '      <stop offset="0" stop-color="#2a6f97"/>',
        '      <stop offset="1" stop-color="#66c0f4"/>',
        "    </linearGradient>",
        '    <linearGradient id="barC" x1="0" y1="0" x2="1" y2="0">',
        '      <stop offset="0" stop-color="#b97a3c"/>',
        '      <stop offset="1" stop-color="#e6a860"/>',
        "    </linearGradient>",
        '    <radialGradient id="glow" cx="50%" cy="50%" r="50%">',
        '      <stop offset="0" stop-color="#66c0f4" stop-opacity="0.32"/>',
        '      <stop offset="1" stop-color="#66c0f4" stop-opacity="0"/>',
        "    </radialGradient>",
        '    <radialGradient id="warm" cx="50%" cy="50%" r="50%">',
        '      <stop offset="0" stop-color="#e6a860" stop-opacity="0.16"/>',
        '      <stop offset="1" stop-color="#e6a860" stop-opacity="0"/>',
        "    </radialGradient>",
        '    <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">',
        '      <circle cx="1.5" cy="1.5" r="1" fill="#9fc9ea" opacity="0.10"/>',
        "    </pattern>",
        '    <clipPath id="barClip"><rect x="500" y="192" width="644" height="14" rx="7"/></clipPath>',
        "  </defs>",
        '  <rect x="1" y="1" width="1198" height="298" rx="22" fill="url(#bg)" stroke="url(#frame)" stroke-width="1.5"/>',
        '  <rect x="1" y="1" width="1198" height="298" rx="22" fill="url(#dots)"/>',
        '  <circle cx="1090" cy="18" r="190" fill="url(#glow)" opacity="0.6"/>',
        '  <circle cx="70" cy="290" r="150" fill="url(#warm)" opacity="0.55"/>',
        '  <g font-family="' + SANS_STACK + '">',
        '    <rect x="56" y="36" width="168" height="28" rx="14" fill="#10263b" stroke="#235070"/>',
        '    <circle cx="73" cy="50" r="3.5" fill="#66c0f4"/>',
        '    <text x="84" y="54.5" font-size="12.5" font-weight="600" letter-spacing="0.8" fill="#9dd9fb">STEAM 汉化工程库</text>',
        '    <text x="56" y="116" font-size="42" font-weight="700" letter-spacing="-0.5" fill="#f2f8ff">工程库概览</text>',
        '    <text x="56" y="151" font-size="17" fill="#a9bfd6">译表、脚本和踩坑记录，都摊在这儿。</text>',
        f'    <text x="56" y="180" font-size="13" fill="#6f8aa6">数据来自 index.json · 更新于 {xml_escape(updated)}</text>',
        '    <rect x="56" y="205" width="244" height="36" rx="18" fill="#0c1828" stroke="#2a4058"/>',
        '    <circle cx="76" cy="223" r="4.5" fill="none" stroke="#6c86a3" stroke-width="1.5"/>',
        f'    <text x="89" y="228" font-size="13.5" fill="#b9cbe0">A 档 · 完整可复现：{xml_escape(str(a))} 个</text>',
        '    <line x1="472" y1="38" x2="472" y2="262" stroke="#1c334b" stroke-width="1"/>',
        "\n".join(metric_svg),
        '    <rect x="500" y="192" width="644" height="14" rx="7" fill="#16283d"/>',
        '    <g clip-path="url(#barClip)">',
        segments_svg,
        "    </g>",
        '    <circle cx="504" cy="232" r="4" fill="#617b97"/>',
        f'    <text x="514" y="237" font-size="14.5" fill="#9cb3cb">A 档 · {xml_escape(str(a))} 个</text>',
        '    <circle cx="642" cy="232" r="4" fill="#66c0f4"/>',
        f'    <text x="652" y="237" font-size="14.5" fill="#bfe6fb">B 档 · {xml_escape(str(b))} 个</text>',
        '    <circle cx="784" cy="232" r="4" fill="#e6a860"/>',
        f'    <text x="794" y="237" font-size="14.5" fill="#f0c591">C 档 · {xml_escape(str(c))} 个</text>',
        f'    <text x="1144" y="237" font-size="13.5" text-anchor="end" fill="#6f8aa6">合计 {xml_escape(str(total))} 个工程</text>',
        f'    <text x="500" y="269" font-size="12.5" fill="#5f7a96">{xml_escape(caption)}</text>',
        "  </g>",
        "</svg>",
    ]
    return "\n".join(lines) + "\n"


def render_index_html(payload: dict) -> str:
    stats = _stats(payload)
    template = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "{{TOTAL}}": str(stats["total"]),
        "{{TIER_A}}": str(stats["A"]),
        "{{TIER_B}}": str(stats["B"]),
        "{{TIER_C}}": str(stats["C"]),
        "{{RELEASES}}": str(stats["releases"]),
        "{{UPDATED}}": html.escape(stats["updated"]),
        "{{PROJECT_CARDS}}": render_cards(payload),
    }
    output = template
    for key, value in replacements.items():
        output = output.replace(key, value)
    if "{{" in output or "}}" in output:
        raise ValueError("templates/site/index.html 中还有未替换的占位符")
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
