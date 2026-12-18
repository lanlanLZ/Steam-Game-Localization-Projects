$ErrorActionPreference = 'Stop'
$src = '__STEAM_DIR__\steamapps\common\Scheherazade\game'
$root = '__WORKSPACE__\scheherazade_cn'
$dist = Join-Path $root 'dist\Scheherazade_CN_v1.0'
$enc = New-Object System.Text.UTF8Encoding($false)

if (Test-Path $dist) { Remove-Item $dist -Recurse -Force }
New-Item -ItemType Directory -Force -Path (Join-Path $dist 'game\tl\chinese') | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $dist 'game\fonts') | Out-Null

$zz = @'
# -*- coding: utf-8 -*-
# 舍赫拉查德（1931: Scheherazade at the Library of Pergamum）简体中文补丁
# 运行支持：字体替换 / 默认语言 / Text 与菜单翻译 / 字体加载兜底
# 字体：Noto Sans SC（SIL Open Font License 1.1）
# 本文件可以删除，删除后即恢复英文原版（同时删除 tl\chinese 与 fonts 下的两个字体）。

init -10 python:

    _cn_font_regular = "fonts/cn.ttf"
    _cn_font_bold = "fonts/cn_bold.ttf"

    _cn_font_names = [
        "georgia.ttf",
        "Rockwell.ttf",
        "PRISTINA.TTF",
        "segoesc.ttf",
        "DejaVuSans.ttf",
        "Quicksand-Regular.ttf",
        "Quicksand-Bold.ttf",
    ]

    for _cn_fn in _cn_font_names:
        for _cn_b in (False, True):
            for _cn_i in (False, True):
                if _cn_b:
                    config.font_replacement_map[(_cn_fn, _cn_b, _cn_i)] = (_cn_font_bold, False, _cn_i)
                else:
                    config.font_replacement_map[(_cn_fn, _cn_b, _cn_i)] = (_cn_font_regular, False, _cn_i)


init -9 python:

    # 玩家没有主动选过语言时默认中文。
    if renpy.game.preferences.language is None:
        renpy.game.preferences.language = "chinese"

    # 界面文本没有用 _() 包起来，统一在 Text 显示层走一次翻译表。
    import renpy.text.text as _cn_text_mod

    if not hasattr(_cn_text_mod, "_cn_text_patched"):

        _cn_text_orig_init = _cn_text_mod.Text.__init__

        def _cn_text_init(self, text, *args, **kwargs):
            try:
                if isinstance(text, (str, unicode)) and renpy.game.preferences.language == "chinese":
                    _s = text
                    if isinstance(_s, str):
                        try:
                            _s = _s.decode("utf-8")
                        except Exception:
                            _s = None
                    if _s is not None:
                        text = _cn_translate_text(_s)
            except Exception:
                pass
            _cn_text_orig_init(self, text, *args, **kwargs)

        _cn_text_mod.Text.__init__ = _cn_text_init
        _cn_text_mod._cn_text_patched = True

    # 角色名牌等 style 用了未登记的字体名，在字体加载层兜底重定向。
    import renpy.text.font as _cn_font_mod

    if not hasattr(_cn_font_mod, "_cn_load_face_patched"):

        _cn_orig_load_face = _cn_font_mod.load_face

        def _cn_load_face(fn):
            try:
                if renpy.game.preferences.language == "chinese" and fn != _cn_font_regular:
                    fn = _cn_font_regular
            except Exception:
                pass
            return _cn_orig_load_face(fn)

        _cn_font_mod.load_face = _cn_load_face
        _cn_font_mod._cn_load_face_patched = True

    # 菜单选项走 config.say_menu_text_filter，不经过 Text。
    if not hasattr(renpy.config, "_cn_menu_filter_installed"):

        _cn_orig_menu_filter = renpy.config.say_menu_text_filter

        def _cn_menu_filter(s):
            try:
                if renpy.game.preferences.language == "chinese" and isinstance(s, (str, unicode)):
                    return renpy.translation.translate_string(s)
            except Exception:
                pass
            if _cn_orig_menu_filter is not None:
                return _cn_orig_menu_filter(s)
            return s

        renpy.config.say_menu_text_filter = _cn_menu_filter
        renpy.config._cn_menu_filter_installed = True
'@
[System.IO.File]::WriteAllText((Join-Path $dist 'game\zz_cn.rpy'), $zz + "`n", $enc)

# patterns：删除其中「调试日志」段落（原文件 166-205 行，含 __WORKSPACE__ 路径）
$patLines = [System.IO.File]::ReadAllLines((Join-Path $src 'zz_cn_patterns.rpy'), [System.Text.Encoding]::UTF8)
$keep = @()
for ($i = 0; $i -lt $patLines.Count; $i++) {
    $no = $i + 1
    if ($no -ge 166 -and $no -le 205) { continue }
    $keep += $patLines[$i]
}
$pat = ($keep -join "`n")
if ($pat -match 'DeepSeekWork|DSH_CN_LOG|live_text') { throw 'patterns still has dev references' }
[System.IO.File]::WriteAllText((Join-Path $dist 'game\zz_cn_patterns.rpy'), $pat + "`n", $enc)

Copy-Item (Join-Path $src 'fonts\cn.ttf') (Join-Path $dist 'game\fonts\cn.ttf') -Force
Copy-Item (Join-Path $src 'fonts\cn_bold.ttf') (Join-Path $dist 'game\fonts\cn_bold.ttf') -Force
Get-ChildItem (Join-Path $src 'tl\chinese\*.rpy') | ForEach-Object {
    Copy-Item $_.FullName (Join-Path $dist ('game\tl\chinese\' + $_.Name)) -Force
}

$rpy = (Get-ChildItem (Join-Path $dist 'game\tl\chinese\*.rpy')).Count
"dist_rpy=$rpy"
"dist_size_MB={0:N1}" -f ((Get-ChildItem $dist -Recurse -File | Measure-Object Length -Sum).Sum / 1MB)
