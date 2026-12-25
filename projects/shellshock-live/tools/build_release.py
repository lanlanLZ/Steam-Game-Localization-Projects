#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建中间发布包：从已部署 Mod 的游戏目录（或同结构叠加层）抽取属于 Mod 的文件，
清洗配置、写入仓库的 5 张正式译表、生成卸载 bat，打成顶目录为
ShellShockLive_zhCN_Mod_v<版本>/ 的 zip。该 zip 是 build_jsgme.py 的输入，不直接对外分发。

用法（路径均为示例，换成你自己的）：
    python tools/build_release.py --source "X:/Steam/steamapps/common/ShellShock Live" --version 1.0.3
    python tools/build_release.py --source ../deployed-overlay --version 1.0.3 --out-dir build --readme docs/使用说明.txt --keep-stage
"""
from __future__ import annotations

import argparse
import hashlib
import io
import os
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LANG = ROOT / "lang"
TEXT_REL = Path("BepInEx") / "Translation" / "zh-CN" / "Text"
KEEP_TXT = ("zh_ui.txt", "zh_gap.txt", "zh_fix.txt", "zh_names.txt", "zh_alias.txt")
ROOT_FILES = ("winhttp.dll", "doorstop_config.ini", ".doorstop_version", "changelog.txt", "arialuni_sdf_u2019")
# 这些配置键一律清空，避免把本机调试端点或在线翻译凭据打进发布包
BLANK_KEYS = {
    "Endpoint", "FallbackEndpoint", "Url", "ApiKey", "Key", "ServiceUrl",
    "BaiduAppId", "BaiduAppSecret", "OcpApimSubscriptionKey", "GoogleAPIKey",
    "LingoCloudToken", "YandexAPIKey", "ExecutableLocation", "InstallationPath",
}
VERSION_RE = re.compile(r"^[0-9A-Za-z][0-9A-Za-z._-]*$")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def copytree(src: Path, dst: Path) -> None:
    if not src.is_dir():
        return
    shutil.copytree(src, dst, dirs_exist_ok=True)


def sanitize_auto_translator(path: Path) -> None:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    out: list[str] = []
    blank_keys = {key.lower(): key for key in BLANK_KEYS}
    overrides = {
        "enablesilentmode": ("EnableSilentMode", "True"),
        "enablesemsilent": ("EnableSilentMode", "True"),  # 旧版 XUnity 的兼容键
        "reloadtranslationsonfilechange": ("ReloadTranslationsOnFileChange", "True"),
        "outputuntranslatabletext": ("OutputUntranslatableText", "False"),
        "enabletextpathlogging": ("EnableTextPathLogging", "False"),
        "maxcharacterspertranslation": ("MaxCharactersPerTranslation", "2000"),
    }
    for line in lines:
        stripped = line.strip()
        if "=" in line and stripped and not stripped.startswith((";", "#", "[")):
            raw_key = line.split("=", 1)[0].strip()
            # 一些旧版/编辑器生成的配置会写成 Section.Key，同样按末段键名清洗
            key = raw_key.rsplit(".", 1)[-1].strip()
            prefix = raw_key[:-len(key)] if key != raw_key else ""
            if key.lower() in blank_keys:
                out.append(prefix + blank_keys[key.lower()] + "=")
                continue
            override = overrides.get(key.lower())
            if override:
                out.append(f"{prefix}{override[0]}={override[1]}")
                continue
        out.append(line)
    path.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


def sanitize_bepinex(path: Path) -> None:
    text = path.read_text(encoding="utf-8-sig")
    text = re.sub(r"(?mi)^([ \t]*LogLevels[ \t]*=[ \t]*)All[ \t]*(?=\r?$)", r"\1Info", text)
    path.write_text(text, encoding="utf-8", newline="\n")


def build_uninstall_bat() -> bytes:
    bat = "\r\n".join([
        "@echo off",
        'cd /d "%~dp0"',
        "echo ============================================",
        "echo   ShellShock Live 简中精修 Mod - 卸载",
        "echo ============================================",
        "echo 只删除本 Mod 部署时通常新增的文件；如还装过其他 BepInEx/XUnity Mod，请先备份。",
        "echo.",
        'choice /c YN /m "确认卸载"',
        "if errorlevel 2 goto END",
        "for %%F in (winhttp.dll doorstop_config.ini .doorstop_version changelog.txt arialuni_sdf_u2019) do (",
        '  if exist "%%F" del /f /q "%%F"',
        ")",
        'if exist "BepInEx" rd /s /q "BepInEx"',
        'if exist "dotnet" rd /s /q "dotnet"',
        'if exist "使用说明.txt" del /f /q "使用说明.txt"',
        "echo.",
        "echo 卸载完成；steam_appid.txt 与其他 Mod 文件未自动删除，请按需手动处理。",
        "echo 本脚本可手动删除。",
        ":END",
        "pause",
        "",
    ])
    return bat.encode("gbk")


def main() -> int:
    ap = argparse.ArgumentParser(description="由已部署环境与仓库译表构建中间发布包 zip")
    ap.add_argument("--source", required=True, help="已部署本 Mod 的游戏目录（或结构相同的叠加层目录）")
    ap.add_argument("--version", default="1.0.3", help="版本号，默认 1.0.3")
    ap.add_argument("--lang-dir", default=str(DEFAULT_LANG), help="译表目录，默认仓库 lang/")
    ap.add_argument("--out-dir", default=str(ROOT / "build"), help="输出中间目录，默认项目下 build/（已 gitignore）")
    ap.add_argument("--readme", default=None, help="可选：放进包的 使用说明.txt 路径")
    ap.add_argument("--keep-stage", action="store_true", help="保留 staging 目录")
    args = ap.parse_args()

    version = args.version
    if not VERSION_RE.match(version):
        print(f"[x] 版本号不合法: {version!r}")
        return 1
    source = Path(args.source).expanduser().resolve()
    lang_dir = Path(args.lang_dir).expanduser().resolve()
    out_dir = Path(args.out_dir).expanduser().resolve()
    if not source.is_dir():
        print(f"[x] --source 不存在或不是目录: {source}")
        return 1
    if not lang_dir.is_dir():
        print(f"[x] --lang-dir 不存在或不是目录: {lang_dir}")
        return 1
    if not (source / "BepInEx").is_dir() or not (source / "winhttp.dll").is_file():
        print("[x] --source 看起来不是已部署本 Mod 的游戏目录：需要 winhttp.dll 与 BepInEx/")
        return 1
    for n in ("BepInEx.cfg", "AutoTranslatorConfig.ini"):
        if not (source / "BepInEx" / "config" / n).is_file():
            print(f"[x] 缺少 BepInEx/config/{n}（请先运行一次游戏以生成配置，或按文档放好样例）")
            return 1
    for n in KEEP_TXT:
        if not (lang_dir / n).is_file():
            print(f"[x] 缺少译表: {lang_dir / n}")
            return 1
    dotnet = source / "dotnet"
    if not dotnet.is_dir():
        print(f"[x] 缺少自包含 .NET 运行时目录: {dotnet}")
        return 1
    if not (source / "BepInEx" / "plugins").is_dir():
        print("[x] 缺少 BepInEx/plugins/（XUnity 插件应装在这里）")
        return 1
    readme_path = Path(args.readme).expanduser().resolve() if args.readme else None
    if readme_path is not None and not readme_path.is_file():
        print(f"[x] --readme 指定的说明文件不存在: {readme_path}")
        return 1

    stage_name = f"ShellShockLive_zhCN_Mod_v{version}"
    stage = out_dir / stage_name
    zip_path = out_dir / f"ShellShockLive-zhCN-Mod-v{version}.zip"
    out_dir.mkdir(parents=True, exist_ok=True)
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)

    # 1) 根目录文件
    for name in ROOT_FILES:
        src = source / name
        if src.is_file():
            shutil.copy2(src, stage / name)
        else:
            print(f"  [warn] 源目录缺少根文件，已跳过: {name}")

    # 2) 自包含 .NET 运行时
    copytree(dotnet, stage / "dotnet")

    # 3) BepInEx：只带 core / plugins 与配置；跳过 patchers、interop、cache、日志等
    be = source / "BepInEx"
    for sub in ("core", "plugins"):
        if (be / sub).is_dir():
            copytree(be / sub, stage / "BepInEx" / sub)
    (stage / "BepInEx" / "config").mkdir(parents=True, exist_ok=True)
    for cfg in ("BepInEx.cfg", "AutoTranslatorConfig.ini"):
        shutil.copy2(be / "config" / cfg, stage / "BepInEx" / "config" / cfg)
    libzip = be / "unity-libs" / "2021.3.45.zip"
    if libzip.is_file():
        (stage / "BepInEx" / "unity-libs").mkdir(parents=True, exist_ok=True)
        shutil.copy2(libzip, stage / "BepInEx" / "unity-libs" / "2021.3.45.zip")
    else:
        print("  [warn] 源目录没有 BepInEx/unity-libs/2021.3.45.zip，包内将不包含离线 interop 缓存")

    # 4) 译表一律取自仓库 lang/，保证发布包与 git 中的正式表一致
    (stage / TEXT_REL).mkdir(parents=True, exist_ok=True)
    for name in KEEP_TXT:
        shutil.copy2(lang_dir / name, stage / TEXT_REL / name)

    # 5) 清洗配置
    sanitize_auto_translator(stage / "BepInEx" / "config" / "AutoTranslatorConfig.ini")
    sanitize_bepinex(stage / "BepInEx" / "config" / "BepInEx.cfg")

    # 6) 精简非必需件
    for rel in ("BepInEx/plugins/XUnity.ResourceRedirector", "BepInEx/plugins/README (AutoTranslator).md"):
        q = stage / rel
        if q.is_dir():
            shutil.rmtree(q)
        elif q.exists():
            q.unlink()

    # 7) 卸载脚本（GBK + CRLF，cmd 默认代码页）
    (stage / "卸载.bat").write_bytes(build_uninstall_bat())

    # 8) 可选说明文件
    if readme_path is not None:
        shutil.copy2(readme_path, stage / "使用说明.txt")

    total = sum(p.stat().st_size for p in stage.rglob("*") if p.is_file())
    print(f"staging 完成: {stage}  ({total / 1048576.0:.1f} MB)")

    # 9) 打 zip（包内顶层目录名带版本号）
    if zip_path.exists():
        zip_path.unlink()
    files = sorted(p for p in stage.rglob("*") if p.is_file())
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=True) as z:
        for p in files:
            arc = (Path(stage_name) / p.relative_to(stage)).as_posix()
            z.write(p, arc)
    print(f"zip 完成: {zip_path}  ({zip_path.stat().st_size / 1048576.0:.1f} MB, {len(files)} 条目, 顶层 {stage_name})")
    print(f"SHA-256: {sha256_file(zip_path)}")

    # 10) 默认清理 staging，只留 zip
    if not args.keep_stage:
        shutil.rmtree(stage)
        print("已清理 staging 目录（--keep-stage 可保留）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
