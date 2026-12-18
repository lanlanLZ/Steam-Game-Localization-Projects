# Beat The Game 简体中文汉化

> UGUI 静态文本 + 运行时钩子；TMP 11 条保留英文。本项目由本地工程目录整理而来，属于 **B · 部分可复现** 档。

## 项目档案

| 项 | 内容 |
|---|---|
| 游戏原名 | Beat The Game |
| Steam AppID | 543100 |
| 引擎 / 运行时 | Unity 5.5.3f1 |
| 汉化 / 修改方式 | UGUI 静态文本替换 + 运行时 Text.set_text 钩子 + 字体子集合并 |
| 工程版本 | v1.0 |
| 可复现档位 | **B · 部分可复现**（定义见 [可复现分级标准](../../docs/可复现分级标准.md)） |
| 状态 | 已发布 |
| 成品包 | [GitHub Release · beat-the-game-v1.0](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/beat-the-game-v1.0) |
| 最后更新 | 2026-12-19 |

## 内容与范围

Unity 5.5.3f1 画面/音乐解谜游戏《Beat The Game》v1.4.7 的简体中文汉化（Steam AppID 543100，无官方中文）。玩家可见文本约 120 条 / 3,200 个英文词符，分布在 UGUI `Text` 88 条、PlayMaker FSM 运行时写入、TMP 11 条与代码字面量 1 条；最终版本对 UGUI 静态文本打补丁，并在 `UnityEngine.UI.dll` 的 `Text.set_text` 注入翻译钩子处理运行时菜单/物品名/提示，同时把 23 个动态 TTF 合并思源黑体子集（实际用字约 365 个汉字）。

本仓库收录：

- `translations/zh_ui_map.tsv`：121 行运行时查表源（正式译表）。
- `tools/`：52 个 `.py` + 13 个 `.ps1`（65 个；保留 `probe_*`、`patch_v*`、`make_zh_hook.ps1`、`check_display_diff.py`、`check_cover.py`、`verify_glyphs.py` 等）。
- `docs/原始工程说明.md`（原 README）以及 `docs/调研报告.md`、`docs/覆盖率报告_v7.md`、`docs/覆盖率报告_v8.md`、`docs/进展-2026-11-26.md`。

**不收录**：`00_勘察/_orig/`、`_probe/` 的编译 DLL、截图、Unity 原始数据文件、`04_发布/` 成品、`05_反编译/` 反编译源码、原版/合并后的字体二进制、任何游戏资源。

## 重建线索

- 原工程主线：`probe_*.py` 勘察 → `patch_v9` 系列脚本做 UGUI 静态文本替换 → `make_zh_hook.ps1`（dnlib）给 `UnityEngine.UI.dll` 注入翻译钩子 → `verify_glyphs.py` / `check_display_diff.py` 校验；字体由 fontTools 把思源黑体子集（OFL 1.1）合并进 23 个动态 TTF。
- 完整重建需要正版游戏 `Beat The Game_Data/` 原文件（特别是 `level2/3/4`、`resources.assets` 等 Unity 数据、`UnityEngine.UI.dll`、`Assembly-CSharp.dll`），以及 dnlib、fontTools、思源黑体字体；仓库不含这些原始/二进制依赖，属 **B 档（部分可复现）**。脚本路径已脱敏。
- 原 README 的踩坑与版本演进（v0→v9）完整保留在 `docs/原始工程说明.md`，包括为何最终撤销文件级 FSM 字串修改、回到原始 level 文件 + 运行时钩子。

## 验证与边界

- 已交付 v1.0；既有玩家包 `BeatTheGame_CN_v1.0.zip` 为 11,793,436 B。
- 原 README 记录：非 TMP 英文串 100% 中文（`check_display_diff.py`：英文候选 0）、`verify_glyphs.py` 缺字 0；用户已实机确认中文显示与物品名恢复。
- 已知限制（当时已确认接受）：TMP 1.0.x 静态 SDF 图集不含 CJK，TMP 11 条保留英文（片头、演出提示、混音面板部分标签），原因与完整列表见原 README；制作名单、转场等已补译。
- 原 README 的发布前待办（尚未勾选）：对外发布前跑一遍完整流程回归（新存档看片头/教程/结局）、补字体授权说明；本仓库 NOTICE 仅记录该提醒，不代表上述待办已完成。

## 目录约定

- `project.json`：机器可读的项目元数据（版本、档位、Release tag 等）。
- `translations/`：本项目可公开的译文、译表或游戏内脚本/资源文本；每份文件的具体来源与授权范围见 `NOTICE.md`。
- `tools/`：整理进仓库的构建、分析、安装或验证脚本。路径常量已脱敏，运行前请搜索 `__` 占位符并按本机环境替换。
- `docs/原始工程说明.md`：迁移前项目 README 的存档（含当时的交付记录、构建命令、坑与已知限制）；其他 `docs/` 为专题报告。

## 整理与复现说明

- 这只是**工程源整理**，不会随仓库分发游戏本体、原版备份、反编译产物（另有说明除外）、第三方运行时二进制或字体文件。
- 所有占位符与原始命令仅作参考；不同项目对正版游戏文件、原版素材、字体或第三方工具的依赖不同，是否能够完整重建请看上面的「可复现档位」「验证与边界」。
- 档位定义统一见 [可复现分级标准](../../docs/可复现分级标准.md)；谢绝把 B/C 档宣传为“一键从零构建”。
- 详细复现步骤以原工程 README（`docs/原始工程说明.md`）为准，本页的步骤只是索引。

## 许可与版权

- `tools/` 下的自写源代码：[MIT](../../LICENSE)。
- `translations/` 下的自有译文/译表与文档中的自有译文片段，除另有说明外：[CC BY-NC-SA 4.0](../../LICENSE-Translations.md)。
- 游戏原文、官方译文、角色/地名、商标、字体与素材归各自权利人；本仓库的许可**不覆盖**这些内容与第三方组件。详见 [NOTICE.md](NOTICE.md) 与根目录 [版权与许可范围](../../NOTICE.md)。
