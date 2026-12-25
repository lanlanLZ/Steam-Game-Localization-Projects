#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从模板新建一个项目骨架（只创建文件，不联网、不删除任何内容）。

用法：
    python shared/new_project.py my-game --name "某游戏 简中汉化" --name-en "My Game"
    python shared/new_project.py my-game --name "某游戏 简中汉化" --tier A --status active
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates" / "project"
PROJECTS = ROOT / "projects"
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TIERS = ("A", "B", "C")
STATUSES = ("released", "active", "frozen", "archived")


def replace_placeholders(text: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def main() -> int:
    ap = argparse.ArgumentParser(description="从模板新建一个项目骨架")
    ap.add_argument("slug", help="项目短名，小写字母/数字/连字符，例如 my-game")
    ap.add_argument("--name", required=True, help="项目显示名")
    ap.add_argument("--name-en", default="", help="游戏英文名（可留空）")
    ap.add_argument("--appid", type=int, default=None, help="Steam AppID（可留空）")
    ap.add_argument("--engine", default="待填写", help="引擎/形态")
    ap.add_argument("--method", default="待填写", help="汉化技术路线")
    ap.add_argument("--tier", choices=TIERS, default="C", help="可复现档位，默认 C")
    ap.add_argument("--status", choices=STATUSES, default="active", help="状态，默认 active")
    ap.add_argument("--version", default="0.1.0", help="初始版本号")
    ap.add_argument("--summary", default="待补充", help="一句话简介")
    args = ap.parse_args()

    slug = args.slug
    if not SLUG_RE.match(slug):
        print("[x] slug 只能使用小写字母、数字和连字符，且不能以连字符开头/结尾")
        return 1
    target = PROJECTS / slug
    if target.exists():
        print(f"[x] 目标已存在，拒绝覆盖: {target}")
        return 1
    if not TEMPLATES.is_dir():
        print(f"[x] 模板目录不存在: {TEMPLATES}")
        return 1
    for name in ("README.md", "NOTICE.md"):
        if not (TEMPLATES / name).is_file():
            print(f"[x] 缺少模板文件: {TEMPLATES / name}")
            return 1

    today = dt.date.today().isoformat()
    display_name = args.name.strip()
    if not display_name:
        print("[x] --name 不能为空")
        return 1

    meta = {
        "schema_version": 1,
        "slug": slug,
        "name": display_name,
        "name_en": args.name_en.strip(),
        "appid": args.appid,
        "engine": args.engine,
        "method": args.method,
        "tier": args.tier,
        "status": args.status,
        "version": args.version,
        "release_tag": None,
        "updated": today,
        "summary": args.summary,
        "license": {"code": "MIT", "translations": "CC-BY-NC-SA-4.0"},
    }

    values = {
        "slug": slug,
        "name": display_name,
        "name_en": args.name_en.strip() or display_name,
        "appid": str(args.appid) if args.appid is not None else "待填写",
        "engine": args.engine,
        "method": args.method,
        "tier": args.tier,
        "status": args.status,
        "version": args.version,
        "updated": today,
        "summary": args.summary,
    }

    if args.appid is not None:
        for other in sorted(PROJECTS.glob("*/project.json")):
            try:
                other_data = json.loads(other.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if other_data.get("appid") == args.appid:
                print(f"[x] AppID {args.appid} 已被 {other.parent.name} 使用，拒绝重复")
                return 1

    rendered_templates = {}
    for name in ("README.md", "NOTICE.md"):
        text = replace_placeholders((TEMPLATES / name).read_text(encoding="utf-8"), values)
        leftovers = sorted(set(re.findall(r"\{\{[^{}]+\}\}", text)))
        if leftovers:
            print(f"[x] 模板 {name} 仍有未替换占位符: {', '.join(leftovers)}")
            return 1
        rendered_templates[name] = text

    (target / "docs").mkdir(parents=True)
    (target / "lang").mkdir()
    (target / "tools").mkdir()
    (target / "config").mkdir()
    (target / "review").mkdir()

    (target / "project.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    for name in ("README.md", "NOTICE.md"):
        (target / name).write_text(rendered_templates[name], encoding="utf-8", newline="\n")

    (target / "tools" / "README.md").write_text(
        f"# {display_name} · 工具说明\n\n（待补充：每个脚本的用途、依赖与运行示例。编写时请用相对路径与命令行参数，不要写死本机路径。）\n",
        encoding="utf-8", newline="\n",
    )
    (target / "lang" / "README.md").write_text(
        "# 译表说明\n\n（待补充：主表、补丁表、别名表的格式与合并顺序。）\n",
        encoding="utf-8", newline="\n",
    )
    (target / "config" / ".gitkeep").write_text("", encoding="utf-8")
    print(f"[ok] 已创建项目骨架: projects/{slug}")
    print("下一步：")
    print(f"  1. 编辑 projects/{slug}/project.json 与 README.md")
    print("  2. python shared/build_index.py")
    print("  3. python shared/check_repo.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
