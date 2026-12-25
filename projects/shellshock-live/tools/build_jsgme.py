#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由中间发布包 zip 生成 JSGME 版发布包。

JSGME（Jonesoft Generic Mod Enabler）规则：MODS/<模组名>/ 下目录结构与游戏根目录一致，
点“启用”复制进游戏根目录，点“停用”删除。本 Mod 本来只往游戏根新增文件，天然兼容。

用法：
    python tools/build_jsgme.py --input build/ShellShockLive-zhCN-Mod-v1.0.3.zip --version 1.0.3 --jsgme-exe "X:/path/to/JSGME.exe"
默认输出到项目 dist/ShellShockLive-zhCN-Mod-v<版本>-JSGME.zip（dist/ 已 gitignore）。
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD_DIR_NAME = "MODS/ShellShockLive 简中精修"
EXCLUDE_TOP_FILES = {"使用说明.txt", "卸载.bat"}
VERSION_RE = re.compile(r"^[0-9A-Za-z][0-9A-Za-z._-]*$")

README_TEMPLATE = """ShellShockLive 简中精修 Mod —— JSGME 版

【这是什么】
和正式包内容完全一样（BepInEx 6 + XUnity），只是改成 JSGME 的“模组文件夹”形式，
装/卸交给 JSGME 这个老牌通用模组启用器，不用手动往游戏目录里拖文件。

【前提】
@@JSGME_NOTE@@

【安装】
1. 把 JSGME.exe 放到游戏根目录：
      ...\\steamapps\\common\\ShellShock Live\\JSGME.exe
2. 把本压缩包里的 MODS 文件夹整个合并进游戏根目录
   （游戏目录里还没有 MODS 就直接放；已经有了就把里面的
    “ShellShockLive 简中精修” 文件夹拷进已有的 MODS 里）。
3. 双击 JSGME.exe（会弹 UAC，点“是”）。
4. 左边选中 “ShellShockLive 简中精修”，点中间的  >  启用。
   右边出现文件列表就说明复制完了。
5. 正常启动游戏（Steam 里点开始游戏即可）。
   第一次启动要 10–60 秒生成 interop，期间黑屏/未响应是正常的。

【卸载】
1. JSGME 里选中该模组，点  <  停用；
2. 双击本压缩包里的 “卸载与清理.bat”，把 BepInEx 运行时生成的
   interop / config / 日志 等残留删掉；
3. 想彻底干净，再删掉 JSGME.exe、MODS\\、JSGME.ini。
【为什么停用后还要清理】
JSGME 只记得“自己复制进去的那些文件”。而 BepInEx 第一次运行会在
BepInEx\\ 下现场生成 interop\\（几十 MB 的 dll）、config\\、日志，
这些不是 JSGME 放的，它停用时不会动，所以要脚本补一刀。

【已知问题】
- 字号：中文走思源黑体、英文走 Klavika，同一列表里中英混排会显得不齐。
- 动态串：极少数计数器类文本可能仍是英文。
- 在线游戏：本 mod 只改本地显示文本，不动游戏文件、不碰网络协议。

【风险说明】
这是注入式 Mod（启动时通过 winhttp.dll 加载 BepInEx，再由插件在渲染层替换文本），
不是替换游戏文本文件：不改 exe、不碰存档，Steam「验证文件完整性」不会把它还原。
游戏内置 Anti-Cheat Toolkit（ACTk）与自研 HackDetector；作者实测多局联机（大厅/房间/对局）
未出现作弊提示、未掉线，日志里只有一条
  [ACTk] Injection Detector: is not supported on current platform!
（ACTk 的注入检测组件在 IL2CPP 平台下不可用）。但毕竟是在线游戏，风险自负，介意勿用。
杀软可能误报 winhttp.dll（通用注入器载体），组件均为开源：BepInEx 6（LGPL-2.1）、
XUnity.AutoTranslator 5.6.3.1（MIT）、字体资产来自 XUnity.AutoTranslator 的 TMP_Font_AssetBundles 发行包。

【版本】
Mod v@@VER@@ ｜ 适配游戏 build 20701992（Unity 2021.3.45f2 + IL2CPP）
译表：界面 566 + 名称 402 + 官中审校 46 + 漏译/正则 141 行 + 别名 36 = 1191 行
"""

JSGME_NOTE_INCLUDED = (
    "本压缩包已内置 JSGME.exe（Jonesoft Generic Mod Enabler 2.6.0.157，免费软件，\n"
    "Copyright 2003-2010 JoneSoft），无需另外下载。"
)
JSGME_NOTE_MISSING = (
    "本压缩包未内置 JSGME.exe；请自行从其官方渠道获取 Jonesoft Generic Mod Enabler 2.6.0.157，\n"
    "把 JSGME.exe 放到游戏根目录后再按下面步骤操作。"
)

CLEAN_BAT = r"""@echo off
cd /d "%~dp0"
echo ============================================
echo   ShellShockLive 简中精修 - 清理 JSGME 停用后的残留
echo ============================================
echo 只删 BepInEx 运行时生成的东西，不会碰游戏原始文件。
echo.
choice /c YN /m "确认清理"
if errorlevel 2 goto END
if exist "BepInEx" rd /s /q "BepInEx"
for %%F in (winhttp.dll doorstop_config.ini .doorstop_version changelog.txt arialuni_sdf_u2019) do (
  if exist "%%F" del /f /q "%%F"
)
if exist "dotnet" rd /s /q "dotnet"
echo.
echo 清理完成。
:END
pause
"""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description="把中间发布 zip 重组成 JSGME 版发布包")
    ap.add_argument("--input", required=True, help="build_release.py 生成的中间 zip")
    ap.add_argument("--output", default=None, help="输出 zip 路径，默认项目 dist/ 下")
    ap.add_argument("--version", default="1.0.3", help="版本号，默认 1.0.3")
    ap.add_argument("--jsgme-exe", default=None, help="JSGME.exe 路径；不给则包内不含 JSGME")
    args = ap.parse_args()

    version = args.version
    if not VERSION_RE.match(version):
        print(f"[x] 版本号不合法: {version!r}")
        return 1
    src = Path(args.input).expanduser().resolve()
    if not src.is_file():
        print(f"[x] 找不到中间包: {src}")
        return 1
    dst = Path(args.output).expanduser().resolve() if args.output else (ROOT / "dist" / f"ShellShockLive-zhCN-Mod-v{version}-JSGME.zip")
    dst.parent.mkdir(parents=True, exist_ok=True)
    jsgme = Path(args.jsgme_exe).expanduser().resolve() if args.jsgme_exe else None
    has_jsgme = bool(jsgme and jsgme.is_file())
    if args.jsgme_exe and not has_jsgme:
        print(f"[x] 指定的 JSGME.exe 不存在: {jsgme}")
        return 1

    with zipfile.ZipFile(src) as zin:
        infos = zin.infolist()
        tops = {n.split("/")[0] for n in zin.namelist() if n.strip("/")}
        if len(tops) != 1:
            print(f"[x] 正式包顶层目录不唯一: {sorted(tops)!r}")
            return 1
        top = tops.pop() + "/"
        if not any(n.startswith(top + "winhttp.dll") for n in zin.namelist()):
            print("[x] 输入看起来不是本项目的正式中间包（顶层缺少 winhttp.dll）")
            return 1
        entries = 0
        with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
            for info in infos:
                name = info.filename
                if not name.startswith(top) or name == top:
                    continue
                relname = name[len(top):]
                if not relname or relname in EXCLUDE_TOP_FILES:
                    continue
                zout.writestr(MOD_DIR_NAME + "/" + relname, zin.read(name))
                entries += 1
            readme = README_TEMPLATE.replace("@@VER@@", version).replace(
                "@@JSGME_NOTE@@", JSGME_NOTE_INCLUDED if has_jsgme else JSGME_NOTE_MISSING
            )
            zout.writestr("JSGME使用说明.txt", readme)
            bat = CLEAN_BAT.replace("\r\n", "\n").replace("\n", "\r\n")
            zout.writestr("卸载与清理.bat", bat.encode("gbk"))
            entries += 2
            if has_jsgme:
                zout.write(jsgme, "JSGME.exe")
                entries += 1
            else:
                print("[warn] 未提供 --jsgme-exe，包内将不含 JSGME.exe")

    print(f"zip 完成: {dst} ({dst.stat().st_size / 1048576.0:.1f} MB, {entries} 条目)")
    print(f"模组目录: {MOD_DIR_NAME}/  (会被 JSGME 复制进游戏根目录)")
    print(f"SHA-256: {sha256_file(dst)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
