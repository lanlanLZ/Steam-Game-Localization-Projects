# After Hours 简体中文汉化

> GameMaker 贴图重绘 + 中文字体注入的从零汉化。本项目由本地工程目录整理而来，属于 **B · 部分可复现** 档。

## 项目档案

| 项 | 内容 |
|---|---|
| 游戏原名 | After Hours |
| Steam AppID | 989040 |
| 引擎 / 运行时 | GameMaker（data.win） |
| 汉化 / 修改方式 | 贴图文字原地重绘 + Distance 文本/字体注入 |
| 工程版本 | v1.0 |
| 可复现档位 | **B · 部分可复现**（定义见 [可复现分级标准](../../docs/可复现分级标准.md)） |
| 状态 | 已发布 |
| 成品包 | [GitHub Release · after-hours-v1.0](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/after-hours-v1.0) |
| 最后更新 | 2026-12-19 |

## 内容与范围

原工程是 GameMaker 解谜游戏《After Hours》的从零汉化：游戏 3,037 条 STRG 中只有 1,271 条被代码引用且全是 `gml_*` 名，剧情正文不在字符串表，必须把 318 张贴图页上的文字重绘（共 755 MB 量级）；7 个仅 ASCII 的位图字体中给 6 个建了中文图集，汉字使用 U+0500 私有码位；Distance 文本另做字体注入。

本仓库收录：

- `tools/`：67 个 Python + 1 个 PowerShell（保留原 `tools/` 子目录，共 68 个文件）：构建 `zh_build.py`、贴图文字 `tools/l10n_build.py`、字库 `tools/build_fonts_final.py`、验证 `tools/verify_patch.py` 等。
- `translations/`：自有译文/术语 JSON：`l10n_chat.json`、`l10n_dialogs.json`、`l10n_distance_zh.json`、`l10n_email.json`、`l10n_icons.json`、`l10n_labels.json`、`l10n_misc.json`、`l10n_station.json`、`l10n_station_test.json`、`l10n_test_zh.json`、`l10n_ui2.json`、`a_zh_done.json`、`glossary.json`。
- `docs/原始工程说明.md`：原工程 README。

**不收录**：`01_原版备份/`（`data.win.orig` 约 767 MB）、`02_构建产物/`（3 个 `.win`，其中发布版约 768 MB）、`03_素材与数据/` 中的游戏原始文本索引与空 `pages/`、6 份启动日志、任何贴图/字体二进制、玩家补丁 `patch.bin`。

## 重建线索

- 构建链（详见原 README）：贴图文字 `python tools/tools/l10n_build.py [--win IN] [--out OUT] JOBJSON...`；字库 `build_fonts_final.py`；总装 `zh_build.py`；验证 `tools/verify_patch.py`。
- 完整重建需要正版 Steam 版（AppID 989040）的原始 `data.win`、原版/重绘贴图与字体素材等大体积输入，以及 `03_素材与数据/` 中未公开的分析/索引数据；仓库只保留脚本和译文，**不能**单独重建玩家包。
- 脚本内的 `__PROJECT_ROOT__`、`__WORKSPACE__` 等占位符需按本机路径替换。

## 验证与边界

- 已交付 v1.0；既有玩家包 `AfterHours_汉化补丁_v1.0.zip` 为 37,325,726 B，内含 `patch.bin`（40,993,093 B）与 `apply.ps1`；安装脚本校验原版 `data.win` 的 MD5 `f3b27347c08e8e365933bf548c1c74c8`，写入后复核成品 MD5 `0d02b477b91dd4024c315ea8fb639aed`（成品 767,633,436 B）。
- 汉化范围包括 12 封邮件、26 篇聊天、10 段死亡飞船台词、Distance 标题及 209 条文本；原 README 记录的未汉化项包括标题栏 8px、桌面 19 个图标名、邮箱列表两行 8px、Spreadsheet 小字与美术 logo。
- 只替换游戏根目录 `data.win`，不改 exe 与存档；Steam 更新后需要重新安装。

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
