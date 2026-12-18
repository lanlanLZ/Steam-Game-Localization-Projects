#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 build_release.py 生成的中间发布包（非 JSGME 包）安装进游戏目录：只新增，不覆盖。

用法：
    python tools/install_mod.py build/ShellShockLive-zhCN-Mod-v1.0.3.zip --target "X:/path/to/ShellShock Live"
    python tools/install_mod.py build/ShellShockLive-zhCN-Mod-v1.0.3.zip --target "X:/path/to/copy" --appid
安全策略：
  - 目标目录必须含 ShellShockLive.exe；建议先在副本上测试。
  - 写入前做冲突检查：目标已存在且内容不同的文件一律不覆盖，直接中止。
  - 相同文件跳过（可重复执行）；--appid 仅供非 Steam 库的测试副本写 steam_appid.txt。
卸载用 uninstall_mod.py。
"""
from __future__ import annotations

import argparse
import shutil
import sys
import zipfile
from pathlib import Path, PurePosixPath

ALLOWED_TOP = {"winhttp.dll", "doorstop_config.ini", ".doorstop_version", "changelog.txt",
               "arialuni_sdf_u2019", "BepInEx", "dotnet", "Translation", "使用说明.txt", "卸载.bat"}


def same_file(path: Path, data: bytes) -> bool:
    if not path.is_file():
        return False
    if path.stat().st_size != len(data):
        return False
    return path.read_bytes() == data


def main() -> int:
    ap = argparse.ArgumentParser(description="把中间发布包安装进游戏目录（只新增、不覆盖）")
    ap.add_argument("zip_path", help="build_release.py 生成的中间 zip")
    ap.add_argument("--target", required=True, help="目标游戏目录（必须含 ShellShockLive.exe）")
    ap.add_argument("--appid", action="store_true", help="额外写 steam_appid.txt=326460（测试副本用）")
    args = ap.parse_args()

    zip_path = Path(args.zip_path).expanduser().resolve()
    target = Path(args.target).expanduser().resolve()
    if not zip_path.is_file():
        print(f"[x] 找不到发布包 zip: {zip_path}")
        return 1
    if not (target / "ShellShockLive.exe").is_file():
        print(f"[x] 目标目录里没有 ShellShockLive.exe: {target}")
        return 1

    plan: list[tuple[str, bytes]] = []
    with zipfile.ZipFile(zip_path) as z:
        names = [n for n in z.namelist() if not n.endswith("/")]
        if not names:
            print("[x] zip 是空的")
            return 1
        tops = {n.split("/")[0] for n in names}
        strip = len(tops) == 1 and all("/" in n for n in names)
        base = next(iter(tops)) + "/" if strip else ""
        rel_names = [n[len(base):] if strip else n for n in names]
        if not all(n.split("/")[0] in ALLOWED_TOP for n in rel_names) or not any(n == "winhttp.dll" for n in rel_names):
            print("[x] 这不是 build_release.py 的中间包（顶层应只含 winhttp.dll/BepInEx/dotnet 等）；JSGME 包请用 JSGME 安装")
            return 1
        for raw_name, rel in zip(names, rel_names):
            posix = PurePosixPath(rel)
            if posix.is_absolute() or ".." in posix.parts or "\\" in rel or not rel:
                print(f"[x] 压缩包内路径不安全，已拒绝: {rel!r}")
                return 1
            plan.append((rel, z.read(raw_name)))

    if args.appid:
        plan.append(("steam_appid.txt", b"326460\n"))

    # 第一轮：冲突检查，任何不一致都在写盘前中止
    writes: list[tuple[str, bytes]] = []
    skipped = 0
    for rel, data in plan:
        dst = target.joinpath(*PurePosixPath(rel).parts)
        if dst.exists():
            if dst.is_dir():
                print(f"[x] 目标路径是目录而包内是文件，拒绝继续: {dst}")
                return 1
            if same_file(dst, data):
                skipped += 1
                continue
            print(f"[x] 目标已存在且内容不同，拒绝覆盖: {dst}")
            print("    请确认该文件是否属于本 Mod；如果是旧版升级，请先完整卸载旧版后再装。")
            return 1
        writes.append((rel, data))

    top_before = {p.name for p in target.iterdir()}
    for rel, data in writes:
        dst = target.joinpath(*PurePosixPath(rel).parts)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
    top_after = {p.name for p in target.iterdir()}
    added_top = sorted(top_after - top_before)
    print(f"[ok] 包: {zip_path.name}")
    print(f"[ok] 装到: {target}")
    print(f"[新增] 文件 {len(writes)} 个；跳过相同文件 {skipped} 个；新增顶层项: {', '.join(added_top) if added_top else '(无)'}")
    print(f"[提示] 卸载预览: python tools/uninstall_mod.py \"{target}\"")
    return 0


if __name__ == "__main__":
    sys.exit(main())
