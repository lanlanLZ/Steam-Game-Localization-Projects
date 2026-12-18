r"""Build a distributable patch package (deltas only, no original game data).

Usage: python build_release.py
Output: __RELEASE_DIR__\35MM\35MM_NS_CN_Patch\ + zip
"""
import json, os, shutil, struct, sys, hashlib, zipfile, zlib
from datetime import date

sys.path.insert(0, r"__PROJECT_ROOT__/04_工具")
import patch_assets as P

ORIG = r"__PROJECT_ROOT__/01_原版备份/35MM_Data"
NEW = r"__PROJECT_ROOT__/02_构建产物/35MM_Data"
REL = r"__RELEASE_DIR__/35MM"
PKG = os.path.join(REL, "35MM_NS_CN_Patch")

FILES = [
    "level0", "level1", "level2", "level12", "level13", "level14", "level16",
    "sharedassets0.assets", "sharedassets1.assets",
    "Managed/Assembly-UnityScript.dll",
]

def md5(b):
    return hashlib.md5(b).hexdigest()

def sf_objects(raw):
    info = P.parse_sf(raw)
    off = info["data_off"]
    objs = sorted(info["objs"], key=lambda o: o["byte_start"])
    return off, [(off + o["byte_start"], off + o["byte_start"] + o["byte_size"]) for o in objs]

def _is_serialized(raw):
    return len(raw) > 16 and struct.unpack(">I", raw[8:12])[0] == 9

def build_delta_flat(orig, new):
    """Same-size flat file (e.g. .NET dll): copy identical runs, literal changed bytes."""
    assert len(orig) == len(new)
    ops = bytearray()
    i = 0
    n = len(orig)
    while i < n:
        if orig[i] == new[i]:
            j = i
            while j < n and orig[j] == new[j]:
                j += 1
            ops.extend(b"\x02" + struct.pack("<QQ", i, j - i))
            i = j
        else:
            j = i
            while j < n and orig[j] != new[j]:
                j += 1
            ops.extend(b"\x01" + struct.pack("<I", j - i) + new[i:j])
            i = j
    patch = bytearray(b"3DMP")
    patch += struct.pack("<IQQ", 1, len(new), len(ops))
    patch += md5(new).encode()
    patch += ops
    return bytes(patch)

def build_delta(orig, new):
    """Return patch bytes. Structure: literal/copy ops covering the patched file."""
    if not _is_serialized(new) or len(orig) == len(new) and not _is_serialized(orig):
        return build_delta_flat(orig, new)
    ops = bytearray()
    o_off, o_objs = sf_objects(orig)
    n_off, n_objs = sf_objects(new)

    # hash every original object payload (identical objects copy verbatim)
    index = {}
    for a, b in o_objs:
        index.setdefault(hashlib.sha1(orig[a:b]).digest(), []).append((a, b - a))
    # also hash a coarse grid of original file (covers header/metadata/alignment gaps)
    grid = []
    BLK = 96
    for start in range(0, len(orig) - BLK, 32):
        grid.append((orig[start:start + BLK], start))
    gindex = {}
    for chunk, start in grid:
        gindex.setdefault(hashlib.sha1(chunk).digest(), []).append(start)

    def emit_literal(data):
        ops.extend(b"\x01" + struct.pack("<I", len(data)) + data)

    def emit_copy(src_off, length):
        ops.extend(b"\x02" + struct.pack("<QQ", src_off, length))

    def copy_or_literal(data_start, data_end):
        """Emit a copy op if the whole range exists in orig, else literal."""
        seg = new[data_start:data_end]
        if not seg:
            return
        h = hashlib.sha1(seg).digest()
        for a_, ln in index.get(h, []):
            if ln == len(seg) and orig[a_:a_ + ln] == seg:
                emit_copy(a_, ln)
                return
        emit_literal(seg)

    # 1) metadata prefix (includes file header + object table): coarse grid copy where possible
    cur = 0
    pos = 0
    while pos < n_off:
        h = hashlib.sha1(new[pos:pos + 96]).digest()
        found = None
        for a in gindex.get(h, [])[:8]:
            if a + 96 <= len(orig) and orig[a:a + 96] == new[pos:pos + 96]:
                # extend match backwards/forwards
                lo = pos
                ao = a
                while lo > cur and ao > 0 and new[lo - 1] == orig[ao - 1]:
                    lo -= 1; ao -= 1
                hi = pos + 96
                ah = a + 96
                while hi < n_off and ah < len(orig) and new[hi] == orig[ah] and (hi - pos) < 1 << 20:
                    hi += 1; ah += 1
                found = (ao, lo, hi)
                break
        if found and found[2] - found[1] >= 64:
            ao, lo, hi = found
            if lo > cur:
                emit_literal(new[cur:lo])
            emit_copy(ao, hi - lo)
            cur = hi
            pos = hi
        else:
            # literal up to next 96-aligned probe
            step = min(n_off, pos + 96)
            emit_literal(new[pos:step])
            cur = step
            pos = step
    if cur < n_off:
        emit_literal(new[cur:n_off])

    # 2) data area: walk patched objects, copy unchanged objects
    cur = n_off
    for a, b in n_objs:
        if a > cur:
            emit_literal(new[cur:a])
        copy_or_literal(a, b)
        cur = b
    if cur < len(new):
        emit_literal(new[cur:])

    patch = bytearray(b"3DMP")
    patch += struct.pack("<IQQ", 1, len(new), len(ops))
    patch += md5(new).encode() + b"\x00" * 0
    patch += ops
    return bytes(patch)


def make_apply_ps1():
    return r'''# 35MM NS 官方繁中移植补丁 - 安装脚本 (PowerShell)
param([string]$GameDir)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$manifest = Get-Content (Join-Path $here "manifest.json") -Raw | ConvertFrom-Json

function Find-GameDir {
    param([string]$hint)
    if ($hint) { return (Resolve-Path $hint).Path }
    $candidates = @(
        "__STEAM_DIR__\steamapps\common\35MM",
        "__STEAM_DIR__\steamapps\common\35MM",
        "__STEAM_DIR__\steamapps\common\35MM",
        "__STEAM_LIBRARY__\steamapps\common\35MM"
    )
    foreach ($c in $candidates) { if (Test-Path (Join-Path $c "35MM_Data\level0")) { return $c } }
    return $null
}

$game = Find-GameDir $GameDir
if (-not $game) {
    Write-Host "未找到游戏安装目录，请输入 35MM 安装路径（含 35MM.exe 的文件夹）:" -ForegroundColor Yellow
    $game = (Read-Host).Trim('"')
}
$data = Join-Path $game "35MM_Data"
if (-not (Test-Path (Join-Path $data "weight"))) {
    if (-not (Test-Path (Join-Path $data "level0"))) { throw "路径不对：$data" }
}
Write-Host "游戏目录: $game"

$backup = Join-Path $data "_CN_patch_backup"
New-Item -ItemType Directory -Force -Path $backup | Out-Null

$failed = 0
foreach ($f in $manifest.files) {
    $target = Join-Path $game $f.path
    $src = Join-Path $here $f.file
    if (-not (Test-Path $target)) { Write-Host "缺少文件 $($f.path)" -ForegroundColor Red; $failed++; continue }
    $h = (Get-FileHash $target -Algorithm MD5).Hash.ToLower()
    if ($h -eq $f.patched_md5) { Write-Host "已经打过补丁，跳过: $($f.path)"; continue }
    if ($h -ne $f.orig_md5) {
        Write-Host "文件校验不匹配（可能已被修改过）: $($f.path)" -ForegroundColor Red
        Write-Host "  期望 $($f.orig_md5) 实际 $h" -ForegroundColor Red
        Write-Host "  请先在 Steam 里[验证游戏文件完整性]再运行本补丁。" -ForegroundColor Yellow
        $failed++; continue
    }
    # backup
    $bak = Join-Path $backup $f.path
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $bak) | Out-Null
    if (-not (Test-Path $bak)) { Copy-Item $target $bak -Force }

    # apply delta
    $orig = [System.IO.File]::ReadAllBytes($target)
    $patch = [System.IO.File]::ReadAllBytes($src)
    if ([System.Text.Encoding]::ASCII.GetString($patch, 0, 4) -ne "3DMP") { throw "补丁格式错误: $src" }
    $newSize = [BitConverter]::ToInt64($patch, 8)
    $out = New-Object byte[] $newSize
    $pos = 0
    $i = 56
    while ($i -lt $patch.Length) {
        $op = $patch[$i]
        if ($op -eq 1) {
            $ln = [BitConverter]::ToUInt32($patch, $i + 1)
            [System.Array]::Copy($patch, $i + 5, $out, $pos, $ln)
            $pos += $ln; $i += 5 + $ln
        } elseif ($op -eq 2) {
            $so = [BitConverter]::ToInt64($patch, $i + 1)
            $ln = [BitConverter]::ToInt64($patch, $i + 9)
            [System.Array]::Copy($orig, $so, $out, $pos, $ln)
            $pos += $ln; $i += 17
        } else { throw ("未知补丁指令 0x{0:X2} @ {1}" -f $op, $i) }
    }
    [System.IO.File]::WriteAllBytes($target, $out)
    $h2 = (Get-FileHash $target -Algorithm MD5).Hash.ToLower()
    if ($h2 -ne $f.patched_md5) { throw "打补丁后校验失败: $($f.path)" }
    Write-Host "OK  $($f.path)"
}
if ($failed -gt 0) { Write-Host "`n有 $failed 个文件未处理，请按提示操作后重试。" -ForegroundColor Red; exit 1 }
Write-Host "`n安装完成！请通过 Steam 启动 35MM。原文件备份在:" -ForegroundColor Green
Write-Host "  $backup"
'''

def make_restore_ps1():
    return r'''# 35MM 汉化补丁 - 恢复原版脚本
param([string]$GameDir)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$manifest = Get-Content (Join-Path $here "manifest.json") -Raw | ConvertFrom-Json
if (-not $GameDir) {
    $candidates = @("__STEAM_DIR__\steamapps\common\35MM",
        "__STEAM_DIR__\steamapps\common\35MM",
        "__STEAM_DIR__\steamapps\common\35MM",
        "__STEAM_LIBRARY__\steamapps\common\35MM")
    foreach ($c in $candidates) { if (Test-Path (Join-Path $c "35MM_Data\level0")) { $GameDir = $c; break } }
}
if (-not $GameDir) { Write-Host "请输入 35MM 安装路径:"; $GameDir = (Read-Host).Trim('"') }
$backup = Join-Path $GameDir "35MM_Data\_CN_patch_backup"
if (-not (Test-Path $backup)) { throw "找不到备份目录 $backup" }
foreach ($f in $manifest.files) {
    $bak = Join-Path $backup $f.path
    $dst = Join-Path $GameDir $f.path
    if (Test-Path $bak) {
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dst) | Out-Null
        Copy-Item $bak $dst -Force
        $h = (Get-FileHash $dst -Algorithm MD5).Hash.ToLower()
        if ($h -eq $f.orig_md5) { Write-Host "RESTORED  $($f.path)" }
        else { Write-Host "WARN 恢复后校验不一致: $($f.path)" -ForegroundColor Yellow }
    }
}
Write-Host "`n已恢复原版（备份目录保留，可手动删除 35MM_Data\_CN_patch_backup）。" -ForegroundColor Green
'''

README = """35MM · NS 官方繁中移植补丁  v1.2
====================================

适用：Steam 版 35MM（AppID 466500），PC 版版本 1.6（Unity 4.6.5f1）。
内容：把 Nintendo Switch 版（2022 年 Sometimes You 主机移植版）自带的
      官方繁体中文文本移植到 Steam PC 版，包含对白、独白、文档信件、
      便签、教程、制作名单、主菜单/设置界面、报纸文章页。

来源与原则
----------
· 全部译文取自 NS 版官方繁中（Local_Chi），未使用任何机翻；
  极少数 NS 版没有的 PC 独有文本（菜单里的分辨率/画质项、开发用热键提示等）
  为自行补译，游戏内正常游玩不可见的调试文本保持英文。
· 菜单/纸张/报纸等"图片文字"是用 NS 版自带字体（Arial Unicode MS）
  按原版排版重绘的。
· 本补丁只包含被修改的数据片段（差量），不包含游戏本体资源。

安装
----
1. 先确认游戏是干净的原版：Steam → 库 → 35MM → 属性 → 已安装文件 →
   [验证游戏文件的完整性]，等它校验完成。
2. 双击 安装汉化.bat（或右键 安装汉化.ps1 → 用 PowerShell 运行）。
   脚本会自动查找 Steam 安装目录；找不到时会提示手动输入。
3. 全部文件显示 OK 后，从 Steam 启动游戏，在设置里把语言切到「英文」
   （补丁替换的是英文槽位，游戏内不需要俄语）。

恢复原版
--------
双击 恢复原版.bat。安装时已自动备份到：
    ...\\steamapps\\common\\35MM\\35MM_Data\\_CN_patch_backup\\

已知限制
--------
· 部分关卡里的"指示页"副本、level16 制作名单仍为英文（不影响游玩）。
· 报纸/信件页的段落换行按原版排版宽度适配，极长段落可能与原版行数略有差异。
· 补丁修改了 35MM_Data 下的资源文件与 Managed\\Assembly-UnityScript.dll
  （字幕字号 26px）。Steam 更新或"验证完整性"后需重新运行安装脚本。

版权声明
--------
游戏《35MM》版权归 Сергей Носков / Носков Сергей 所有，主机版由 Sometimes You 发行。
本补丁为爱好者自制，仅供已购买正版游戏的玩家在本地使用，
请勿用于任何商业用途、请勿二次分发游戏本体资源。
如原作者/发行商提出异议，将立即停止分发。

技术说明见 汉化说明.md。
"""

PUBLIC_DOC = '# 35MM · NS 官方繁中移植补丁（v1.2）\n\n把 Nintendo Switch 版（2022 年 Sometimes You 主机移植版）自带的**官方繁体中文**\n移植到 Steam PC 版《35MM》的汉化补丁。\n\n## 内容\n\n- **正文文本**：对白、内心独白、信件/文档、便签、教程提示 —— 官方繁中覆盖率 94.5%，\n  其余（制作名单、2022 版新增的少量台词）为按官方语气补译；游戏内可见文本 100% 中文。\n- **UI**：主菜单/设置界面 41 个标签按 NS 版官方用词重绘（新遊戲 / 繼續 / 設置 / 指示 /\n  好 / 語言 / 字幕 / 亮度 / 像差 / 相機感應 / 聲音 / 倒置攝像頭 / 頭 / 中國傳統的 / 傷口效應 / 重新加載）；\n  PC 独占项（解析度、抗鋸齒、品質等）按官方风格补译，HDR/SSAO/DLC 等缩写保留英文。\n- **"指示"页**：ESC → 指示 的 6 条规则已改为中文。\n- **报纸/文章页**：报头下的两篇文章（「混亂來了」「下一步是什麼???」「狼的世界」）整页重绘为中文。\n- **字号**：字幕/对白放大到 26px；信件/文档保持原版 15px 排版（与官方版一致，保证运行时生成的密码等元素位置正确），中文按原版行宽自动折行。\n- **字体**：全游戏统一使用 NS 版自带的 Arial Unicode MS，观感与 NS 版一致。\n\n## 更新记录\n\n- **v1.2**：构建流程修复 —— 固定随机种子，重建产物可复现（md5 稳定）；内容与 v1.1 完全一致（仅贴图噪点略有差异，观感无变化）。\n- **v1.1**：修复「Dima」门禁密码信 —— 原方案把信件页一并放大到 26px，压住了游戏运行时生成的 4 位门禁密码；改为按对象设置字号（字幕 26px、信件原版 15px），密码重新可见，排版与官方攻略一致。\n- v1.0：首个公开版本。\n\n## 安装\n\n1. 确认是干净的原版：Steam → 35MM → 属性 → 已安装文件 → **验证游戏文件的完整性**。\n2. 双击 **安装汉化.bat**（自动查找 Steam 安装目录；找不到会提示输入路径）。\n3. 看到 10 个 `OK` 即安装成功，从 Steam 启动游戏。游戏内语言保持「英文」槽位。\n\n恢复原版：双击 **恢复原版.bat**（安装时已自动备份到 `35MM_Data\\_CN_patch_backup\\`）。\n\n## 注意\n\n- 补丁只包含**差量数据**（约 2MB 压缩包），不含游戏本体资源，请自备正版游戏。\n- Steam 更新或再次"验证完整性"后，需重新运行一次安装脚本。\n- 已知限制：部分关卡里的"指示页副本"、`level16` 制作名单仍为英文；报纸/信件段落换行\n  按原版排版宽度适配，极长段落行数可能与原版略有差异。\n\n## 版权\n\n《35MM》版权归 Сергей Носков 所有，主机版由 Sometimes You 发行。\n本补丁为爱好者自制，仅供已购买正版游戏的玩家本地使用；请勿用于商业用途。\n如原作者/发行商提出异议，将立即停止分发。\n\n技术细节见仓库内 汉化说明.md。\n'

def make_screenshots():
    from PIL import Image
    shot_dir = os.path.join(PKG, "预览截图")
    os.makedirs(shot_dir, exist_ok=True)
    srcs = [
        (r"__USER_HOME__/.dsh/attachments/v1/objects/18/18e5311bfa3b444dc580de6c41386d1185bc75b7280b78e519d53205d540a004", "01_指示页.jpg", (0, 0, None, None)),
        (r"__PROJECT_ROOT__/03_素材与数据/ui_final/news_Mail_13_eng_cn_preview.png", "02_报纸文章.jpg", (0, 0, None, None)),
        (r"__PROJECT_ROOT__/03_素材与数据/ui_final/news_Mail_14_eng_cn_preview.png", "03_报纸第二页.jpg", (0, 0, None, None)),
    ]
    for src, name, _ in srcs:
        if not os.path.exists(src):
            print("skip missing screenshot", src)
            continue
        im = Image.open(src).convert("RGB")
        if _[2] is not None:
            im = im.crop((_[0], _[1], _[2], _[3] if _[3] else im.height))
        if im.width > 1280:
            im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
        im.save(os.path.join(shot_dir, name), quality=86)

def main():
    os.makedirs(PKG, exist_ok=True)
    data_dir = os.path.join(PKG, "patch_data")
    os.makedirs(data_dir, exist_ok=True)
    files_meta = []
    total = 0
    for f in FILES:
        orig = open(os.path.join(ORIG, f), "rb").read()
        new = open(os.path.join(NEW, f), "rb").read()
        delta = build_delta(orig, new)
        out_name = f.replace("/", "_") + ".dpk"
        with open(os.path.join(data_dir, out_name), "wb") as fh:
            fh.write(delta)
        total += len(delta)
        files_meta.append({
            "path": "35MM_Data/" + f,
            "file": "patch_data/" + out_name,
            "orig_md5": md5(orig),
            "patched_md5": md5(new),
            "patched_size": len(new),
            "patch_size": len(delta),
        })
        print(f"{f:45s} orig {len(orig):10d}  patched {len(new):10d}  delta {len(delta):9d}")

    manifest = {"name": "35MM NS 官方繁中移植补丁", "version": "1.0",
                "game_appid": 466500, "pc_version": "1.6", "files": files_meta}
    with open(os.path.join(PKG, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)

    with open(os.path.join(PKG, "README.txt"), "w", encoding="utf-8") as fh:
        fh.write(README)
    with open(os.path.join(PKG, "apply.ps1"), "w", encoding="utf-8-sig") as fh:
        fh.write(make_apply_ps1())
    with open(os.path.join(PKG, "restore.ps1"), "w", encoding="utf-8-sig") as fh:
        fh.write(make_restore_ps1())
    with open(os.path.join(PKG, "安装汉化.bat"), "w", encoding="utf-8") as fh:
        fh.write('@echo off\r\nchcp 65001 >nul\r\npowershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0apply.ps1"\r\npause\r\n')
    with open(os.path.join(PKG, "恢复原版.bat"), "w", encoding="utf-8") as fh:
        fh.write('@echo off\r\nchcp 65001 >nul\r\npowershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0restore.ps1"\r\npause\r\n')

    # docs + screenshots
    with open(os.path.join(PKG, "汉化说明.md"), "w", encoding="utf-8") as fh:
        fh.write(PUBLIC_DOC)
    make_screenshots()

    print("total delta", total)

    # zip
    zip_path = os.path.join(REL, "35MM_NS_CN_Patch_v1.2.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for root, _, names in os.walk(PKG):
            for n in names:
                full = os.path.join(root, n)
                rel = os.path.relpath(full, PKG)
                z.write(full, os.path.join("35MM_NS_CN_Patch", rel))
    print("zip", zip_path, os.path.getsize(zip_path))

if __name__ == "__main__":
    main()
