# -*- coding: utf-8 -*-
"""Append §18 (v1.3) to 汉化工作-ASAMU.md and refresh the status header."""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DOC = '__WORKSPACE__\\04_归档\\汉化总结-已合并-20261115\\汉化工作-ASAMU.md'

OLD_STATUS = u'**当前状态**：字幕层已全线汉化（8 个本地化地图包、480 条去重台词），自建中文 `UMultiFont`（24px、958 字）实机显示清晰。**菜单/HUD（Scaleform）尚未开始**。'
NEW_STATUS = (u'**当前状态（v1.3，2026-11-15 22:20）**：字幕层 + Scaleform 界面**全部汉化**——'
              u'480 条字幕、335 条界面文本（主菜单/选项/选择关卡/额外内容/HUD/语言/制作人员），'
              u'`fonts_en` 内 5 个 GFx 字体全部换成思源黑体补位字体，实机界面无方块。')

OLD_174 = u'### 17.4 仍未做'
NEW_174 = u'### 17.4 仍未做（→ 除「制作人员」需通关才可见外，全部在 §18 解决）'

SEC18 = u"""
## 18. v1.3：全界面汉化（2026-11-15 22:20）

### 18.1 v1.2 残留问题的成因

1. **关卡选择页左上 4 个白方块**：页面标题走 `[Fonts] HeadlineFont = Headline One HPLHS` → `fonts_en` **id=6**，v1.2 只换了 id=1/id=3，缺字形即方块。
2. **设置项/关卡名/按键名仍英文**：`ASAMU.int` 335 条里只译了 130 条菜单标签，其余 205 条仍是英文原文（`KeysOptionsLabel`、`MouseSensitivityLabel`、`MapWorkshopName`…）。
3. **语言列表英文**：`SupportedLanguages[0..15]` / `SupportedLanguagesINT[0..15]` 未译。

⇒ 结论：**要"全界面中文"，必须（a）翻译全部 335 条，(b) 替换 `fonts_en` 里全部 5 个字体**。

### 18.2 字体清单与映射（决定性的一步）

`ASAMU\Localization\INT\GFxUI.int`（616 B，UTF-16LE+BOM）：

```
[FontLib]
FontLib=asamufonts.fonts_en
FontLib=asamufonts.gfxfontlib

[Fonts]
BoldFont=Splendid Plan 9 Regular      -> fonts_en id=1  (28,003 B)
NormalFont=Florencesans SC            -> fonts_en id=3  (29,716 B)
NormalFontBold=Florencesans SC        -> fonts_en id=3
HeadlineFont=Headline One HPLHS       -> fonts_en id=6  (32,842 B)
ScreenFont=04b08                      -> fonts_en id=8  (5,725 B)
SubtitleFont=Hurufo Numero FC         -> fonts_en id=10 (31,572 B)
```

**5 个名字全部落在同一个 `fonts_en` 电影里** ⇒ 只要替换这 5 个 `DefineFont3`，
`gfxfontlib`(35839) 完全不用动，`DefineEditText` 也不用改（继续验证 §17.1 的结论）。

### 18.3 v1.3 做法

1. `_v13_scan.py`：从 `strings_en.json` 的 ui 段抽出 335 个键，统计未译 205 / 已译 130 / 缺失 0 → `work/_scan.txt`。
2. `_v13_make_zh.py`：`NEW` 字典补 205 条译文（设置项、按键绑定、地图名、HUD 教学、制作人员表、语言名），`{NL}` 还原成字面 `\\n`；
   脚本末尾自检占位符（`[X]`/`#X#`/`%s`/`\\n`）与英文源逐条一致，不一致直接报 PLACEHOLDER MISMATCH。
   → `work/ui_zh_all.json`（16,523 B，335 条）。
3. `build_v13.py`：读 JSON 替换 `ASAMU.int` → 收集用字做子集（`work/v13_subset.ttf` 187,856 B）→
   `build_padded_ttf.main(sub, pad, last=0xFFFF)`（`work/v13_pad.ttf` 391,068 B，65,504 槽）→
   `ffdec-cli -replace` 依次替换 **id=3、1、6、8、10** → `gfx_wrap.wrap(..., 35837)` 写回 `work/Startup_v13.upk`。
   `write_int()` 支持 `FORCE_STAGE=1`：只写 `work/ASAMU_v13.int`，先构建后安装。
4. `install_v13.py`（重写，旧版 `for src,dst in ((LOC,SRC_INT),...)` 参数反序，实际是把游戏文件复制回 work）：
   先备份到 `_backup_v13_<stamp>\\`，再复制并逐文件校验 size+md5，失败 exit 1。

### 18.4 构建数据

| 产物 | 大小 |
|---|---|
| `work/fonts_en.gfx`（原） | 129,277 B（29 标签，含 5 个 DefineFont3） |
| ffdec 替换 id=3 后 | 1,053,476 B |
| + id=1 | 1,979,396 B |
| + id=6 | 2,900,472 B |
| + id=8 | 3,848,652 B |
| + id=10 | 4,770,996 B |
| `work/Startup_v13.upk` | 51,471,836 B（Export 35837：ser 129,535 → 4,771,254；verify ok：70 chunk / 逻辑 99,859,289 B） |
| `work/ASAMU_v13.int` | 20,990 B（335 键，324 条含中文；13 条有意与英文同值：`VersionNumber=5188`、`MSAALabel`、`MSAAOptionsLabels[1..3]`、`SupportedLanguages[0]/[6]`、`SupportedLanguagesINT[0]/[6]`、`MenuTitleASAMULabel` 等） |

`_v13_check.py`：keys 335、chinese 324、pad.ttf glyphs 65,503、missing `[]`、out of index range `[]`。

### 18.5 安装与实机

- 备份：`__PROJECT_ROOT__\\_backup_v13_1115_221323\\`（原 `ASAMU.int` 25,150 B / `Startup.upk` 50,016,374 B）。
- 已装盘并校验：
  - `ASAMU\\Localization\\INT\\ASAMU.int` 20,990 B，md5 `46793fcd70b26d392893b69dcc549bbd`
  - `ASAMU\\CookedPC\\Startup.upk` 51,471,836 B，md5 `4887ef324b213e334bbd86c890baaec2`
- 实机确认：主菜单、选项各级、选择关卡、额外内容、暂停菜单、HUD 提示全部中文，无方块。

### 18.6 发布包

`build_release_v13.py`：复制 `发布\\ASAMU_中文字幕_v1.2` → `..._v1.3`，换入新 `ASAMU.int` + `Startup.upk`，
重算 `manifest.json`（11 文件 / 71,574,822 B），重写 `README.txt`（UTF-8 with BOM），改 `install.ps1` 成功提示，打包
`发布\\ASAMU_中文字幕_v1.3.zip` = **65,995,498 B**（testzip 通过）。

### 18.7 制作人员页（回答"为什么找不到"）

**结论：制作人员不是菜单页，只在通关结局自动滚动播放；菜单里确实没有入口。** 证据：

1. 字幕影片 `asamu_credits`（68,458 B GFX）在 **`ASAMUFrontEndFlash.upk` export 7** 和 **`TheCore.asamu` export 6768**（终局地图）各有一份；
   `TheCore.asamu` 里还有 `Credits Music` 音源 → 播放在终局。
2. 影片行为：`credits.y` 从 780 补间到 `-height-300`（`Tween(..., 45s)`），结束调 `ExternalInterface("ExitCredits")`；
   2,800 ms 无输入则 `ForceCredits` 提前收尾；`pressescTF` = "按住 [ESC] 跳过"。
3. `ASAMUFrontEndFlash.asamu_mainmenu` 里只有 `creditsback`（返回按钮）与 `menutitlecredits`（标题），落在时间轴 **frame 182/183**，
   **没有任何 credits 入口按钮**；`ASAMU.int [GFxASAMUMainMenu]` 里也没有 `CreditsLabel`/`CreditsTooltip` 键。
   UnrealScript 侧残留 `asamu.GFxASAMUMainMenu:CreditsBtn/CreditsLabel/CreditsTooltip`（见 `GlobalPersistentCookerData.upk`），是**废属性**。
4. 文本层已汉化：`ASAMU.int [GFxASAMUCredits]` 整节 29 条（`CrewLabel`/`ArtistLabel`/`WriterLabel`/…/`SpecialThanksLabel`/`PressESCLabel`）全部中文。
5. 字体层：`asamu_credits` 影片 167 个 `DefineEditText`，**152 个用 `$NormalFontBold`**（→ Florencesans SC → id=3，已被中文补位字体替换），
   另 15 个写死 fontId（25928/28494，影片内无 `DefineFont`）⇒ 名单中文能显示（未通关实测，按字体链路推定）。

### 18.8 v1.3 已知限制

- 游戏标题 logo（"A STORY / ABOUT / MY UNCLE"）是美术图片，仍英文。
- 制作人员名单中的人名等专有名词保留原文；名单只在通关结局出现。
- `VersionLabel`/`VersionNumber` 等 13 条有意保留英文/数字。
"""


def main():
    raw = open(DOC, 'rb').read()
    txt = raw.decode('utf-8-sig')
    crlf = '\r\n' in txt
    txt = txt.replace('\r\n', '\n')
    assert OLD_STATUS in txt, 'status line not found'
    assert OLD_174 in txt, '17.4 heading not found'
    txt = txt.replace(OLD_STATUS, NEW_STATUS)
    txt = txt.replace(OLD_174, NEW_174)
    txt = txt.rstrip('\n') + '\n' + SEC18
    out = txt.replace('\n', '\r\n') if crlf else txt
    with io.open(DOC, 'wb') as f:
        f.write(b'\xef\xbb\xbf' + out.encode('utf-8'))
    print('doc updated: %d chars, crlf=%s' % (len(out), crlf))


if __name__ == '__main__':
    main()
