#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""卸载 ShellShockLive 简中修正 Mod：只清理本 Mod 安装时新增的文件/目录。

用法：
    python tools/uninstall_mod.py "X:/path/to/ShellShock Live"           # 仅预览
    python tools/uninstall_mod.py "X:/path/to/ShellShock Live" --yes     # 执行删除

删除清单（均为本 Mod 安装器新增项）：
    winhttp.dll / doorstop_config.ini / .doorstop_version / changelog.txt
    arialuni_sdf_u2019 / steam_appid.txt / 使用说明.txt / 卸载.bat / Translation
    dotnet/ / BepInEx/  （整个目录递归删除）
注意：如果你在同一游戏目录还装过别的 BepInEx Mod，请勿使用 --yes，改为按清单手动处理。
本脚本不会删除 JSGME.exe / MODS/ / JSGME.ini。
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ADDED_FILES = ["winhttp.dll", "doorstop_config.ini", ".doorstop_version", "changelog.txt",
               "arialuni_sdf_u2019", "steam_appid.txt", "使用说明.txt", "卸载.bat"]
ADDED_DIRS = ["dotnet", "BepInEx", "Translation"]


def main() -> int:
    ap = argparse.ArgumentParser(description="卸载 ShellShockLive 简中修正 Mod（默认仅预览）")
    ap.add_argument("target", help="游戏目录（必须含 ShellShockLive.exe）")
    ap.add_argument("--yes", action="store_true", help="确认执行删除；不加只预览")
    args = ap.parse_args()

    target = Path(args.target).expanduser().resolve()
    if not (target / "ShellShockLive.exe").is_file():
        print(f"[x] 目标目录里没有 ShellShockLive.exe: {target}")
        return 1

    plan: list[Path] = []
    for name in ADDED_FILES:
        p = target / name
        if p.exists():
            plan.append(p)
    for name in ADDED_DIRS:
        p = target / name
        if p.is_dir():
            plan.append(p)

    print(f"将删除以下 {len(plan)} 项（都在 {target} 下）:")
    for p in plan:
        print("  ", p)
    print("注意：dotnet / BepInEx / Translation 会整目录删除；若你还装过其他 BepInEx Mod 请勿继续。")
    if not args.yes:
        print("\n未加 --yes，仅预览，不执行。")
        return 0
    if not any((target / n).exists() for n in (".doorstop_version", "doorstop_config.ini", "winhttp.dll")):
        print("[x] 没发现本 Mod 的标记文件（.doorstop_version / doorstop_config.ini / winhttp.dll），拒绝删除")
        return 1
    for p in plan:
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()
    print("[ok] 已卸载本 Mod 新增文件；游戏原文件未改动")
    return 0


if __name__ == "__main__":
    sys.exit(main())
