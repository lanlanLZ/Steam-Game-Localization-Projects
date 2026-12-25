#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""提交前体检：检查仓库结构、project.json、译表格式、大文件/二进制/本机路径/疑似密钥。

用法：
    python shared/check_repo.py
退出码 0 = 通过（可带警告）；1 = 有错误。
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS_DIR = ROOT / "projects"

sys.dont_write_bytecode = True  # 避免体检脚本自己生成 __pycache__ 干扰检查
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_index import (  # noqa: E402
    BEGIN, END, INDEX, README, load_project, index_payload, render_markdown,
    replace_readme_section,
)
from build_site import render as render_site_outputs  # noqa: E402

REQUIRED_ROOT = [
    "README.md", "LICENSE", "LICENSE-Translations.md", "NOTICE.md", "index.json", ".gitignore",
    "index.html", "docs/assets/overview.svg", "docs/assets/logo.svg",
    "docs/assets/site.css", "docs/assets/site.js", "templates/site/index.html",
]
REQUIRED_PROJECT_FILES = ["project.json", "README.md", "NOTICE.md"]
FORBIDDEN_EXTS = {
    ".exe", ".dll", ".sys", ".pdb", ".so", ".dylib", ".zip", ".7z", ".rar", ".tar", ".gz",
    ".pak", ".bundle", ".assets", ".resS", ".unity3d", ".psarc", ".vpk", ".bin", ".dat",
    ".pyc", ".pyo", ".pyd", ".rpyc", ".ttf", ".otf", ".woff", ".woff2",
    ".rpa", ".upk", ".uasset", ".umap", ".locres", ".win",
}
FORBIDDEN_DIR_NAMES = {"00_勘察", "01_发布包", "构建中间", "vendor", "原版备份", "原始备份"}
MAX_BYTES = 5 * 1024 * 1024
TEXT_SUFFIXES = {
    ".md", ".py", ".json", ".txt", ".tsv", ".csv", ".ini", ".cfg", ".bat", ".cmd", ".yml", ".yaml",
    ".gitignore", ".gitattributes", ".lua", ".rpy", ".xml", ".cs", ".c", ".h", ".ps1", ".mod", ".package", ".example",
    ".html", ".css", ".js", ".svg",
}
LOCAL_PATH_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?!X:[\\/])[A-Za-z]:[\\/][A-Za-z0-9_.\u4e00-\u9fff -]"
    r"|(?<![A-Za-z0-9_.:/\-])/(?:Users|home)/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*"
    r"|(?<![A-Za-z0-9_])\\\\[A-Za-z0-9_.-]+\\[A-Za-z0-9_.$\-]+",
    re.IGNORECASE,
)
SECRET_RE = re.compile(
    r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----"
)
LANG_FILE_RE = re.compile(r"^[a-z0-9][a-z0-9_\-]*\.txt$")


def iter_repo_files():
    """只检查会进 git 的文件：已跟踪 + 未跟踪但未被 .gitignore 忽略的。"""
    try:
        completed = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            check=True, capture_output=True,
        )
        rels = sorted({Path(raw.decode("utf-8", "surrogateescape")) for raw in completed.stdout.split(b"\0") if raw})
        for rel in rels:
            p = ROOT / rel
            if p.is_file():
                yield p, rel
        return
    except (OSError, subprocess.SubprocessError):
        pass
    skip_dirs = {".git", "__pycache__", ".venv", "venv"}
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if any(part in skip_dirs for part in rel.parts) or p.suffix.lower() in {".pyc", ".pyo"}:
            continue
        yield p, rel


def split_translation_line(line: str) -> tuple[str, str] | None:
    """按第一个未转义的 '=' 拆成 key/value；key 里的 \\= 视为普通字符。"""
    slashes = 0
    for i, ch in enumerate(line):
        if ch == "\\":
            slashes += 1
            continue
        if ch == "=" and slashes % 2 == 0:
            return line[:i], line[i + 1:]
        slashes = 0
    return None


def check_translation_file(path: Path) -> tuple[int, list[str]]:
    errs: list[str] = []
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        errs.append("带 UTF-8 BOM（应为无 BOM）")
    text = raw.decode("utf-8")
    if "\r" in text:
        errs.append("含 CRLF/CR（应为 LF）")
    keys: dict[str, int] = {}
    entries = 0
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        pair = split_translation_line(line)
        if pair is None:
            errs.append(f"第 {i} 行缺少未转义的 '='：{line[:40]!r}")
            continue
        k, v = pair
        if not k.strip():
            errs.append(f"第 {i} 行 key 为空")
        if not v.strip():
            errs.append(f"第 {i} 行 value 为空：{k[:30]!r}")
        if k in keys:
            errs.append(f"key 重复（第 {keys[k]} 行与第 {i} 行）：{k[:40]!r}")
        keys[k] = i
        entries += 1
    return entries, errs


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    notes: list[str] = []

    for name in REQUIRED_ROOT:
        if not (ROOT / name).is_file():
            errors.append(f"缺少根文件: {name}")

    # 文件级检查
    file_count = 0
    total_bytes = 0
    for p, rel in iter_repo_files():
        file_count += 1
        total_bytes += p.stat().st_size
        parts = set(rel.parts)
        if parts & FORBIDDEN_DIR_NAMES:
            errors.append(f"出现不应进仓库的目录: {rel}")
        if p.name.startswith("original-backup") or "original-backup" in rel.parts:
            errors.append(f"出现原版备份目录: {rel}")
        if p.suffix.lower() in FORBIDDEN_EXTS:
            errors.append(f"出现二进制/压缩包（不应进 git）: {rel}")
        if p.stat().st_size > MAX_BYTES:
            errors.append(f"文件超过 {MAX_BYTES // 1024 // 1024} MiB：{rel}（{p.stat().st_size} B）")
        if p.name == "local_paths.json":
            errors.append(f"出现本机路径配置: {rel}")
        if p.suffix.lower() in TEXT_SUFFIXES or p.name in TEXT_SUFFIXES:
            try:
                text = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                warnings.append(f"文本文件不是合法 UTF-8，已按替换字符扫描: {rel}")
                text = p.read_bytes().decode("utf-8", errors="replace")
            for m in LOCAL_PATH_RE.finditer(text):
                line_no = text.count("\n", 0, m.start()) + 1
                errors.append(f"疑似本机绝对路径: {rel}:{line_no}: {m.group(0)[:40]!r}")
            for m in SECRET_RE.finditer(text):
                errors.append(f"疑似密钥特征: {rel}: {m.group(0)[:12]}...")

    # 项目级检查：逐个收集错误，某个项目元数据坏掉不阻断其他项目
    projects = []
    project_meta_ok = True
    project_files = sorted(PROJECTS_DIR.glob("*/project.json")) if PROJECTS_DIR.is_dir() else []
    with_meta = {pj.parent.name for pj in project_files}
    if PROJECTS_DIR.is_dir():
        for child in sorted(PROJECTS_DIR.iterdir()):
            if child.is_dir() and child.name not in with_meta:
                errors.append(f"{child.relative_to(ROOT)}: 缺少 project.json")
    seen_slugs: set[str] = set()
    for pj in project_files:
        try:
            projects.append(load_project(pj, seen_slugs))
        except (ValueError, json.JSONDecodeError, OSError) as e:
            errors.append(f"project.json 校验失败: {e}")
            project_meta_ok = False
    projects.sort(key=lambda d: d["slug"])

    for proj in projects:
        slug = proj["slug"]
        pdir = PROJECTS_DIR / slug
        for name in REQUIRED_PROJECT_FILES:
            if not (pdir / name).is_file():
                errors.append(f"{slug}: 缺少 {name}")
        if proj["tier"] in {"A", "B"}:
            lang_dir = pdir / "lang"
            trans_dir = pdir / "translations"
            has_lang = lang_dir.is_dir() and any(lang_dir.glob("*.txt"))
            has_trans = trans_dir.is_dir() and any(p.is_file() for p in trans_dir.rglob("*"))
            if not has_lang and not has_trans:
                errors.append(f"{slug}: 档位 {proj['tier']} 需要 lang/*.txt 或 translations/ 译文文件")
            if not (pdir / "tools").is_dir():
                warnings.append(f"{slug}: 档位 {proj['tier']} 建议包含 tools/ 目录以便复现")
        for lang_file in sorted((pdir / "lang").glob("*.txt")) if (pdir / "lang").is_dir() else []:
            if not LANG_FILE_RE.match(lang_file.name):
                warnings.append(f"{slug}: 译表文件名不规范: {lang_file.name}")
            try:
                entries, errs = check_translation_file(lang_file)
            except UnicodeDecodeError:
                errors.append(f"{slug}: {lang_file.name} 不是合法 UTF-8")
                continue
            for e in errs:
                errors.append(f"{slug}/{lang_file.name}: {e}")
            notes.append(f"{slug}: {lang_file.name}  {entries} 条")
        if proj["tier"] == "A":
            warnings.append(f"{slug}: 档位 A 请确认已按文档从零验证构建流程")

    # 索引/README 是否最新（只有元数据全部可读时才做全量一致性比较）
    if not project_meta_ok:
        warnings.append("存在无法读取的 project.json，已跳过索引/README/展示页一致性检查")
    if project_meta_ok and projects and INDEX.is_file() and README.is_file():
        index_text = json.dumps(index_payload(projects), ensure_ascii=False, indent=2) + "\n"
        if INDEX.read_text(encoding="utf-8") != index_text:
            errors.append("index.json 不是最新，请运行 python shared/build_index.py")
        try:
            readme_text = README.read_text(encoding="utf-8")
            from build_index import apply_readme_updates
            if apply_readme_updates(readme_text, projects) != readme_text:
                errors.append("README.md 顶部徽章或项目一览不是最新，请运行 python shared/build_index.py")
        except ValueError as e:
            errors.append(str(e))
        try:
            for rel, expected in render_site_outputs(index_payload(projects)).items():
                site_file = ROOT / rel
                current = site_file.read_text(encoding="utf-8") if site_file.is_file() else None
                if current != expected:
                    errors.append(f"{rel} 不是最新，请运行 python shared/build_index.py")
        except (ValueError, OSError) as e:
            errors.append(f"展示页/统计横幅生成检查失败: {e}")

    print("=" * 56)
    print(" Steam-Game-Localization-Projects 仓库体检")
    print("=" * 56)
    print(f"文件 {file_count} 个，合计 {total_bytes / 1024:.1f} KiB；项目 {len(projects)} 个")
    for line in notes:
        print("  ·", line)
    if warnings:
        print(f"\n警告（{len(warnings)}）:")
        for w in warnings:
            print("  [!]", w)
    if errors:
        print(f"\n错误（{len(errors)}）:")
        for e in errors:
            print("  [x]", e)
        print("\n[FAIL] 未通过体检")
        return 1
    print("\n[PASS] 体检通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
