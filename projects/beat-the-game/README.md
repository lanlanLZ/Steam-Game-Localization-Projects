# Beat The Game 简体中文汉化

Unity 5.5.3f1 的画面/音乐解谜游戏《Beat The Game》v1.4.7 简体中文汉化（Steam AppID 543100，没有官方中文）。玩家能看到的文本大约 120 条、3,200 个英文词，分布在 UGUI `Text` 88 条、PlayMaker FSM 运行时写入、TMP 11 条和代码字面量 1 条里。最后选了给 UGUI 静态文本打补丁，同时在 `UnityEngine.UI.dll` 的 `Text.set_text` 里注入翻译钩子，接住运行时才出现的菜单、物品名和提示；另外把思源黑体子集合并进了 23 个动态 TTF，实际用到约 365 个汉字。

| 项 | 内容 |
|---|---|
| 引擎 | Unity 5.5.3f1 |
| 修改方式 | UGUI 静态文本替换 + 运行时 Text.set_text 钩子 + 字体子集合并 |
| 当前版本 | v1.0 |
| 可复现档位 | **B · 部分可复现**（[分级标准](../../docs/可复现分级标准.md)） |
| 成品包 | [GitHub Release · beat-the-game-v1.0](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/beat-the-game-v1.0) |

## 收录了什么

- `translations/zh_ui_map.tsv`：121 行运行时查表源，即正式译表。
- `tools/`：52 个 `.py` 加 13 个 `.ps1`，共 65 个；保留了 `probe_*`、`patch_v*`、`make_zh_hook.ps1`、`check_display_diff.py`、`check_cover.py`、`verify_glyphs.py` 等。
- `docs/原始工程说明.md`，以及 `docs/调研报告.md`、`docs/覆盖率报告_v7.md`、`docs/覆盖率报告_v8.md`、`docs/进展-2026-11-26.md`。

未收录：`00_勘察/_orig/`、`_probe/` 里的编译 DLL 和截图、Unity 原始数据文件、`04_发布/` 成品、`05_反编译/` 反编译源码、原版或合并后的字体二进制、任何游戏资源。

## 重建线索

- 原工程的主线是：先用 `probe_*.py` 勘察，再用 `patch_v9` 系列脚本替换 UGUI 静态文本，接着用 `make_zh_hook.ps1`（dnlib）给 `UnityEngine.UI.dll` 注入翻译钩子，最后用 `verify_glyphs.py` 和 `check_display_diff.py` 校验。字体是用 fontTools 把思源黑体子集（OFL 1.1）合并进 23 个动态 TTF 的。
- 如需完整重建，需要正版游戏的 `Beat The Game_Data/` 原文件（特别是 `level2/3/4`、`resources.assets` 这些 Unity 数据，以及 `UnityEngine.UI.dll`、`Assembly-CSharp.dll`），还要有 dnlib、fontTools 和思源黑体字体。仓库里没有这些原始文件和二进制依赖，因此定为 B 档。脚本路径已经脱敏。
- 从 v0 到 v9 的排查过程都记录在 `docs/原始工程说明.md` 里，包括为什么最后放弃了文件级 FSM 字符串修改，回到原始 level 文件加运行时钩子。

## 验证与边界

- 已交付 v1.0。原玩家包 `BeatTheGame_CN_v1.0.zip` 为 11,793,436 字节。
- 原 README 记录的结果：非 TMP 英文串做到 100% 中文（`check_display_diff.py` 查到的英文候选为 0），`verify_glyphs.py` 查出的缺字为 0；也经过实机确认中文能正常显示、物品名恢复了。
- TMP 1.0.x 的静态 SDF 图集里没有 CJK 字形，所以 TMP 的 11 条保留英文（片头、演出提示、混音面板的部分标签）。原因和完整清单在原 README 里；制作名单、转场这些是补译了的。
- 原 README 的发布前待办还有两项未完成：对外发布前在新存档里完整回归一遍片头、教程和结局，以及把字体授权说明补全。这里只是照实记录，不代表已经完成。

## 目录与许可

`project.json` 是元数据，`translations/` 是正式译表，`tools/` 是脚本，`docs/` 是说明和报告。脚本用 [MIT](../../LICENSE)，自有译文用 [CC BY-NC-SA 4.0](../../LICENSE-Translations.md)；游戏原文、素材和第三方内容不包含在本仓库授权范围内，见 [NOTICE.md](NOTICE.md)。
