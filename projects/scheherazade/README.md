# 1931: Scheherazade 简体中文汉化

> Ren'Py 全量汉化 44,898 段剧情 + 10,359 条界面字符串。本项目由本地工程目录整理而来，属于 **B · 部分可复现** 档。

## 项目档案

| 项 | 内容 |
|---|---|
| 游戏原名 | 1931: Scheherazade at the Library of Pergamum |
| Steam AppID | 334850 |
| 引擎 / 运行时 | Ren'Py 6.18.3.761 / Python 2.7 |
| 汉化 / 修改方式 | Ren'Py 翻译块（.rpy）+ 字体替换/运行时拼接短句正则 + FixPack 补丁 |
| 工程版本 | v1.0 |
| 可复现档位 | **B · 部分可复现**（定义见 [可复现分级标准](../../docs/可复现分级标准.md)） |
| 状态 | 已发布 |
| 成品包 | [GitHub Release · scheherazade-v1.0](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/scheherazade-v1.0) |
| 最后更新 | 2026-12-19 |

## 内容与范围

2015 年 Black Chicken Studios 的剧情冒险《1931: Scheherazade at the Library of Pergamum》（Ren'Py 6.18.3.761 / Python 2.7）从零汉化：44,898 段剧情 + 10,359 条界面字符串，约 119.8 万汉字。原官方脚本只有 `.rpyc`，工程通过在 `init python` 中读取运行时 translator 导出后回填 `.rpy`，并替换 7 个字体名、包装 `renpy.text.font.load_face`、用正则处理运行时拼接短句。

本仓库收录：

- `translations/game/tl/chinese/`：150 个 `.rpy` 翻译块（约 12 MB，单个均小于 1 MB）。
- `translations/game/zz_cn.rpy`、`translations/game/zz_cn_patterns.rpy`：自制运行时补丁脚本。
- `tools/`：原 `tools/` 顶层的 133 个 `.py`/`.ps1`（拼装、语料构建、覆盖统计、构建发布等；已排除 `pylib/` 第三方库与 `.pyc/.pyo`），以及 `tools/fixpack/` 的 8 个反编译/诊断脚本 + `README.md` + `notes/` 6 份笔记（合计 15 个文件）。
- `docs/原始工程说明.md` 与 `docs/发布前自检.txt`（原 `data/logs/dist_check.txt`）。

**不收录**：`patch/game/fonts/` 两个字体（Noto Sans SC，各约 10.6 MB）、任何 `.rpyc`、`data/` 下 40 MB 的 `cn_all/` 中间语料与 780 文件、`data/fonts`、`_archive/`、`shots/` 截图、`data/logs` 其余日志、原版发布脚本引用的大体积译文中间件、成品 zip（在 Releases）。

## 重建线索

- 安装：玩家包内双击 `安装.bat`（或 `install_cn.ps1 "<游戏目录>"`，目录需含 `Scheherazade.exe`）；默认语言设为 Chinese，可在 Preferences → Language 切回 English；卸载运行 `卸载.bat`。FixPack 独立安装，原 README 说明安装前备份到 `game/_backup_fixpack_时间戳/`。
- 构建入口（原 README）：`tools/build_dist.ps1` 会把发布版 `zz_cn.rpy` 内嵌并重新生成 `dist/Scheherazade_CN_v1.0`，以 `data/logs/dist_check.txt` 的 `language='chinese'`、`language_translates=44898`、`strings_count=10359` 三项验收。该脚本及部分拼装脚本绑定旧本机路径和本地生成语料，需改路径并补齐字体与基础语料。
- 本仓库不含 Noto 字体、游戏原始 `.rpyc` 或 `data/` 中间语料；`tools/build_dist.ps1` 等属于原工程记录，不能直接在本仓库从零跑通，因此为 **B 档（部分可复现）**。所有 `.py/.ps1` 的绝对路径已脱敏为占位符。
- 原 README 提到的 `tools/` 535 文件包含第三方 `pylib` 与大量中间脚本；本库只保留可公开的 `.py/.ps1` 与 `fixpack`，未保留 `pylib/`。
- `tools/` 中保留了 10 个原 Python 2（Ren'Py 6 / Python 2.7 时代）语法的脚本（如 `assemble_all.py`、`assemble_strings.py`、`cn_tool.py`、`count_strings.py`、`fixpack/persist_dump.py` 等），在 Python 3 下不能直接运行；它们是原工程在旧运行时下的记录，本库未改写成 Python 3。

## 验证与边界

- 已交付（2026-11-21）：`Scheherazade_CN_v1.0.zip` 为 17,495,029 B（原 README 记约 16.7 MB / 解压 33 MB / 160 文件：150 个 `tl/chinese/*.rpy` + `zz_cn.rpy` + `zz_cn_patterns.rpy` + 两个字体 + 安装/卸载脚本）；`Scheherazade_FixPack_v1.0.zip` 为 337,966 B（原 README 记 338 KB / 解压 420 KB / 21 文件）。
- 原 README 记录自检：`language='chinese'`、`language_translates=44898`、`strings_count=10359`；全量语料统计首行 `blocks=44898 unique=41178 chars_unique=3367883 bad=0`；只新增 154 个文件，不碰 exe/rpa/存档/成就。
- 已知边界：画在美术里的字改不掉（主菜单 New Game/Save Game、报纸刊头、技能徽章、卡牌 GO!/Select/Keep/Discard 等为图）；少数运行时拼接短句仍为英文；字体由 NotoSansSC-VF 固定字重导出为 `cn.ttf`/`cn_bold.ttf` 两个静态字重（各约 10.6 MB，覆盖 3,672 个字形）。
- FixPack 与汉化包互相独立：3 个社区 rpyc（成就、技能、灵感）经开发商邮件授权 + 2 个自制 rpy（缩放、成就）+ 5 份文档；其成品只在 Release 附件与原说明中，不在源码树。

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
