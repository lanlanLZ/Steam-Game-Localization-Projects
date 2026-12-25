#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扫描 projects/*/project.json，生成 index.json、刷新 README“项目一览”，
并重建展示页 index.html 与统计横幅 docs/assets/overview.svg。

用法：
    python shared/build_index.py
    python shared/build_index.py --check   # 只检查是否最新，不改文件
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from build_site import build as build_site_outputs

ROOT = Path(__file__).resolve().parent.parent
PROJECTS_DIR = ROOT / "projects"
README = ROOT / "README.md"
INDEX = ROOT / "index.json"
BEGIN = "<!-- BEGIN:PROJECTS -->"
END = "<!-- END:PROJECTS -->"
BADGES_BEGIN = "<!-- BEGIN:BADGES -->"
BADGES_END = "<!-- END:BADGES -->"

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TIER_LABEL = {"A": "A · 完整可复现", "B": "B · 部分可复现", "C": "C · 仅存档"}
STATUS_LABEL = {"released": "已发布", "active": "开发中", "frozen": "暂停维护", "archived": "已归档"}
REQUIRED_FIELDS = (
    "schema_version", "slug", "name", "name_en", "appid", "engine", "method",
    "tier", "status", "version", "release_tag", "updated", "summary",
)


def load_project(pj: Path, seen: set[str]) -> dict:
    """读取并校验单个 project.json；通过后登记 slug 并返回元数据。"""
    data = json.loads(pj.read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED_FIELDS if k not in data]
    if missing:
        raise ValueError(f"{pj.relative_to(ROOT)} 缺少字段: {', '.join(missing)}")
    slug = data["slug"]
    if not isinstance(slug, str) or not SLUG_RE.match(slug):
        raise ValueError(f"{pj.relative_to(ROOT)} slug 不合法: {slug!r}（只允许小写字母、数字、连字符）")
    if slug != pj.parent.name:
        raise ValueError(f"{pj.relative_to(ROOT)} 的 slug={slug!r} 与目录名 {pj.parent.name!r} 不一致")
    if slug in seen:
        raise ValueError(f"slug 重复: {slug}")
    if data["tier"] not in TIER_LABEL:
        raise ValueError(f"{slug}: tier 只能是 A/B/C，当前 {data['tier']!r}")
    if data["status"] not in STATUS_LABEL:
        raise ValueError(f"{slug}: status 只能是 {'/'.join(STATUS_LABEL)}")
    if not isinstance(data["schema_version"], int) or data["schema_version"] != 1:
        raise ValueError(f"{slug}: schema_version 必须为 1")
    if data["appid"] is not None and not isinstance(data["appid"], int):
        raise ValueError(f"{slug}: appid 必须是整数或 null")
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(data["updated"])):
        raise ValueError(f"{slug}: updated 必须是 YYYY-MM-DD")
    tag = data["release_tag"]
    if tag is not None and not (isinstance(tag, str) and tag.startswith(slug + "-v")):
        raise ValueError(f"{slug}: release_tag 必须以 {slug}-v 开头，或为 null")
    if not (pj.parent / "README.md").is_file():
        raise ValueError(f"{slug}: 缺少 README.md")
    if not (pj.parent / "NOTICE.md").is_file():
        raise ValueError(f"{slug}: 缺少 NOTICE.md")
    seen.add(slug)
    return data


def load_projects() -> list[dict]:
    """读取并做基础校验；返回按 slug 排序的项目元数据列表。"""
    projects: list[dict] = []
    seen: set[str] = set()
    if not PROJECTS_DIR.is_dir():
        return projects
    for pj in sorted(PROJECTS_DIR.glob("*/project.json")):
        projects.append(load_project(pj, seen))
    projects.sort(key=lambda d: d["slug"])
    return projects


def index_payload(projects: list[dict]) -> dict:
    rows = []
    for p in projects:
        rows.append({
            "slug": p["slug"],
            "name": p["name"],
            "name_en": p["name_en"],
            "appid": p["appid"],
            "engine": p["engine"],
            "method": p["method"],
            "tier": p["tier"],
            "status": p["status"],
            "version": p["version"],
            "release_tag": p["release_tag"],
            "updated": p["updated"],
            "summary": p["summary"],
            "path": f"projects/{p['slug']}",
        })
    return {
        "schema_version": 1,
        "generated_by": "shared/build_index.py",
        "project_count": len(rows),
        "projects": rows,
    }


def render_markdown(projects: list[dict]) -> str:
    if not projects:
        return "暂无项目。\n"
    lines = [
        "| 项目 | 简介 | 可复现档位 | 版本 | 状态 |",
        "|---|---|---|---|---|",
    ]
    for p in projects:
        name = p["name"].replace("|", "\\|")
        summary = p["summary"].replace("|", "\\|")
        link = f"projects/{p['slug']}/README.md"
        version = f"v{p['version']}" if p.get("version") else "—"
        tier = TIER_LABEL[p["tier"]]
        status = "无成品包" if p["status"] == "released" and not p.get("release_tag") else STATUS_LABEL[p["status"]]
        lines.append(f"| [{name}]({link}) | {summary} | {tier} | {version} | {status} |")
    lines.append("")
    lines.append("> 每个项目的安装方法、更新日志与已知问题见其 README；成品补丁请到 Releases 下载。")
    return "\n".join(lines) + "\n"


def replace_readme_section(text: str, block: str) -> str:
    start = text.find(BEGIN)
    end = text.find(END)
    if start == -1 or end == -1 or end < start:
        raise ValueError("README.md 缺少项目一览标记 <!-- BEGIN:PROJECTS --> / <!-- END:PROJECTS -->")
    return text[: start + len(BEGIN)] + "\n" + block + text[end:]


def render_readme_badges(projects: list[dict]) -> str:
    counts = {tier: sum(1 for p in projects if p.get("tier") == tier) for tier in ("A", "B", "C")}
    releases = sum(1 for p in projects if p.get("release_tag"))
    common = "style=for-the-badge&labelColor=26221C"
    def badge(alt: str, text: str, color: str) -> str:
        return f'  <img alt="{alt}" src="https://img.shields.io/badge/{text}-{color}?{common}">'
    lines = [
        '<p align="center">',
        '  <a href="https://lanlanlz.github.io/Steam-Game-Localization-Projects/"><img alt="在线展示页" src="https://img.shields.io/badge/展示页-在线浏览-2E7FB0?style=for-the-badge&labelColor=26221C"></a>',
        badge(f"{len(projects)} 个工程", f"工程-{len(projects)}_个", "6B6457"),
        badge(f"A 档 {counts['A']} 个", f"A_档-{counts['A']}_个", "3F8F5E"),
        badge(f"B 档 {counts['B']} 个", f"B_档-{counts['B']}_个", "2E7FB0"),
        badge(f"C 档 {counts['C']} 个", f"C_档-{counts['C']}_个", "A9761C"),
        badge(f"{releases} 个成品包", f"成品包-{releases}_个", "3F8F5E"),
        '</p>',
    ]
    return "\n".join(lines) + "\n"


def replace_readme_badges(text: str, projects: list[dict]) -> str:
    start = text.find(BADGES_BEGIN)
    end = text.find(BADGES_END)
    if start == -1 or end == -1 or end < start:
        raise ValueError("README.md 缺少顶部徽章标记 <!-- BEGIN:BADGES --> / <!-- END:BADGES -->")
    return text[: start + len(BADGES_BEGIN)] + "\n" + render_readme_badges(projects) + text[end:]


def apply_readme_updates(text: str, projects: list[dict]) -> str:
    return replace_readme_badges(replace_readme_section(text, render_markdown(projects)), projects)


def build_index(check_only: bool = False) -> int:
    projects = load_projects()
    payload = index_payload(projects)
    index_text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    readme_text = README.read_text(encoding="utf-8")
    new_readme = apply_readme_updates(readme_text, projects)

    stale: list[str] = []
    current_index = INDEX.read_text(encoding="utf-8") if INDEX.is_file() else None
    if current_index != index_text:
        stale.append("index.json")
        if not check_only:
            INDEX.write_text(index_text, encoding="utf-8", newline="\n")
    if new_readme != readme_text:
        stale.append("README.md")
        if not check_only:
            README.write_text(new_readme, encoding="utf-8", newline="\n")

    stale.extend(build_site_outputs(payload, check_only=check_only))

    if check_only:
        if stale:
            print("[x] 以下文件不是最新，请运行 python shared/build_index.py：" + ", ".join(stale))
            return 1
        print(f"[ok] index.json、README 徽章与项目一览、index.html 与统计横幅均为最新（{len(projects)} 个项目）")
        return 0
    if stale:
        print(f"[ok] 已更新 {', '.join(stale)}（{len(projects)} 个项目）")
    else:
        print(f"[ok] 已是最新（{len(projects)} 个项目）")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="生成索引、README 项目一览、展示页与统计横幅")
    ap.add_argument("--check", action="store_true", help="只检查是否最新，不写入文件")
    args = ap.parse_args()
    try:
        return build_index(check_only=args.check)
    except (ValueError, json.JSONDecodeError) as e:
        print(f"[x] {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
