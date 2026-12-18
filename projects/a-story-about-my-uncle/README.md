# A Story About My Uncle 简体中文汉化（ASAMU）

> UE3 字幕 480 句 + 界面 335 条 + GFx 字体的完整汉化。本项目由本地工程目录整理而来，属于 **B · 部分可复现** 档。

## 项目档案

| 项 | 内容 |
|---|---|
| 游戏原名 | A Story About My Uncle |
| Steam AppID | 278360 |
| 引擎 / 运行时 | Unreal Engine 3 / UDK（包版本 868） |
| 汉化 / 修改方式 | UPK 关卡字幕就地替换 + GFx/Config 本地化文件 |
| 工程版本 | v1.3.1 |
| 可复现档位 | **B · 部分可复现**（定义见 [可复现分级标准](../../docs/可复现分级标准.md)） |
| 状态 | 已发布 |
| 成品包 | [GitHub Release · a-story-about-my-uncle-v1.3.1](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/a-story-about-my-uncle-v1.3.1) |
| 最后更新 | 2026-12-19 |

## 内容与范围

UE3/UDK 包版本 868 的第一人称冒险《A Story About My Uncle》从零简体汉化：覆盖 480 句字幕、335 条界面（324 条中文）、GFx 字体，发布包共 11 个文件（`ASAMU.int`、7 个 `AG-*` 剧情关卡包 + `TheCore`、`Startup.upk`、`Startup_LOC_INT.upk`）。

本仓库收录：

- `tools/`：`02_构建/` 下 112 个 Python/PowerShell 脚本（106 `.py` + 6 `.ps1`，含 `探针归档/`；已排除 `__pycache__` 与 `.pyc`）：`build_release_v131.py`、`make_release_zip.py`、`build_font.py`、`gfx_header.py`、`gfx_wrap.py`、`ttf_raster.py`、`audit_release_ptrs.py` 等。
- `translations/`：`subs_zh.json`（480 句字幕）、`ui_zh_all.json`（335 条界面）。
- `docs/原始工程说明.md`。

**不收录**：`01_原版备份/_backup_INT/`、`work/` 下的 TTF/GFx 字体、8 个 `maps_v3/*.upk` 及构建产物、`work/strings_en.json` 等原文/中间件、第三方 uModel 参考源码、原始 `CookedPC` 资源或任何成品二进制。

## 重建线索

- 入口：`tools/build_release_v131.py` 换入 8 个零位移关卡包并与 `work/` 字体/GFx 资源生成发布目录；`tools/make_release_zip.py` 重打 `manifest.json` 与 zip；`build_font.py` 等构建字体。详见原 README 与 `build_release_v131.py` 内注释。
- 完整重建依赖正版 Steam 版（AppID 278360，构建 5188）的 `CookedPC` 原文件、`01_原版备份` 中的 .int 原件、字体 TTF/GFx 与 `work/maps_v3/` 的 8 个 upk；这些都不在仓库，因此只能作为 **B 档**，无法单独从仓库生成发布包。脚本路径已脱敏为占位符。

## 验证与边界

- 已交付 v1.3.1；既有玩家包 `ASAMU_简体中文完整汉化_v1.3.1.zip` 为 65,995,894 B；`manifest.json` 列出 11 个文件、`total_size 71,571,674 B` 与逐文件 MD5。
- 原 README 记录：字幕不在 `Localization/*.int`，而在关卡包 `SoundNodeWave.Subtitles/LocalizedSubtitles`；v1.3 换关卡加载的根因是对象整体前移，v1.3.1 全部改为零位移、对象位置和大小与原版逐字节一致。
- 480 句字幕（原 502 条去重）；335 条界面中 324 条中文；13 条有意保留英文，标题 logo 仍为英文，制作名单只在结局滚动、主菜单无入口。
- 安装/卸载：玩家包内 `INSTALL.bat` 按 `manifest.json` 校验，旧文件备份到 `_ASAMU_CN_backup`；`UNINSTALL.bat` 还原。不改 exe 与存档。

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
