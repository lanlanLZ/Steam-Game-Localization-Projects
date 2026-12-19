# After Hours 简体中文汉化

GameMaker 解谜游戏《After Hours》（Steam AppID 989040）的从零汉化。这款游戏大部分文字不在字符串表里，只能把贴图上的文字重新绘制一遍，再为中文配置字体。

| 项 | 内容 |
|---|---|
| 游戏 | After Hours（Steam AppID 989040） |
| 引擎 | GameMaker（`data.win`） |
| 修改方式 | 贴图文字原地重绘 + Distance 文本/字体注入 |
| 当前版本 | v1.0 |
| 可复现档位 | **B · 部分可复现**（[分级标准](../../docs/可复现分级标准.md)） |
| 成品包 | [GitHub Release · after-hours-v1.0](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/after-hours-v1.0) |

## 做了什么

游戏里 3,037 条 STRG 只有 1,271 条真的被代码引用，名称还全是 `gml_*`，剧情正文根本不在字符串表里。所以汉化主要做了两件事：

- 重新绘制了 318 张贴图页上的文字（数据量约 755 MB 量级）；
- 在 7 个原本只有 ASCII 的位图字体中，为 6 个建立了中文图集，汉字借用 U+0500 段的私有码位。Distance 文本另外做了字体注入。

覆盖范围包括 12 封邮件、26 篇聊天、10 段死亡飞船台词、Distance 标题和 209 条其它文本。原 README 记录的未汉化项有：标题栏 8px 字、桌面 19 个图标名、邮箱列表两行 8px 字、Spreadsheet 里的小字，以及美术 logo。

## 收录了什么

- `tools/`：67 个 Python 加 1 个 PowerShell，共 68 个文件（保留了原来的 `tools/` 子目录）。总构建入口是 `zh_build.py`；贴图文字在 `tools/l10n_build.py`，字库在 `tools/build_fonts_final.py`，验收使用 `tools/verify_patch.py`。
- `translations/`：自有的译文和术语 JSON，包括 `l10n_chat.json`、`l10n_dialogs.json`、`l10n_distance_zh.json`、`l10n_email.json`、`l10n_icons.json`、`l10n_labels.json`、`l10n_misc.json`、`l10n_station.json`、`l10n_station_test.json`、`l10n_test_zh.json`、`l10n_ui2.json`、`a_zh_done.json`、`glossary.json`。
- `docs/原始工程说明.md`。

未收录：`01_原版备份/`（`data.win.orig` 约 767 MB）、`02_构建产物/`（3 个 `.win`，发布版约 768 MB）、`03_素材与数据/` 中的原始文本索引和空的 `pages/`、6 份启动日志、任何贴图/字体二进制，以及玩家补丁 `patch.bin`。

## 重建线索

- 构建顺序大致是：先把贴图文字转成数据（`python tools/tools/l10n_build.py [--win IN] [--out OUT] JOBJSON...`），再用 `build_fonts_final.py` 生成字库，然后用 `zh_build.py` 总装，最后用 `tools/verify_patch.py` 验证。详细说明见原 README。
- 如需完整重建，需要正版 Steam 版（AppID 989040）的原始 `data.win`、原版和重绘用的贴图、字体素材，还有 `03_素材与数据/` 里未公开的分析索引。仓库里只有脚本和译文，仅靠仓库无法生成玩家包。
- 脚本里的 `__PROJECT_ROOT__`、`__WORKSPACE__` 之类占位符，运行前需替换为自己的路径。

## 验证与边界

- 已交付 v1.0。玩家包 `AfterHours_汉化补丁_v1.0.zip` 为 37,325,726 字节，内含 `patch.bin`（40,993,093 字节）和 `apply.ps1`。安装脚本会校验原版 `data.win` 的 MD5 `f3b27347c08e8e365933bf548c1c74c8`，写入后再核对成品 MD5 `0d02b477b91dd4024c315ea8fb639aed`（成品大小 767,633,436 字节）。
- 只替换游戏根目录的 `data.win`，不修改 exe 和存档。Steam 更新后需要重新安装补丁。

## 目录与许可

`project.json` 是元数据，`translations/` 是自有译文 JSON，`tools/` 是脚本，`docs/` 是工程说明。脚本用 [MIT](../../LICENSE)，自有译文用 [CC BY-NC-SA 4.0](../../LICENSE-Translations.md)；游戏原文、素材和第三方内容不包含在本仓库授权范围内，见 [NOTICE.md](NOTICE.md)。
