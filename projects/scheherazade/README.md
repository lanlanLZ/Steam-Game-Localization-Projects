# 1931: Scheherazade 简体中文汉化

Black Chicken Studios 2015 年的剧情冒险《1931: Scheherazade at the Library of Pergamum》（Steam AppID 334850），Ren'Py 6.18.3.761 / Python 2.7。做了全量汉化：44,898 段剧情加 10,359 条界面字符串，约 119.8 万个汉字。官方脚本只给了 `.rpyc`，工程是在 `init python` 里把运行时的 translator 导出再回填成 `.rpy`，同时替换了 7 个字体名、包装了 `renpy.text.font.load_face`，并用正则处理运行时拼接的短句。

| 项 | 内容 |
|---|---|
| 引擎 / 运行时 | Ren'Py 6.18.3.761 / Python 2.7 |
| 修改方式 | Ren'Py 翻译块（`.rpy`）+ 字体替换 + 运行时拼接短句正则 + FixPack 补丁 |
| 当前版本 | v1.0 |
| 可复现档位 | **B · 部分可复现**（[分级标准](../../docs/可复现分级标准.md)） |
| 成品包 | [GitHub Release · scheherazade-v1.0](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/scheherazade-v1.0) |

## 收录了什么

- `translations/game/tl/chinese/`：150 个 `.rpy` 翻译块，约 12 MB，每个都小于 1 MB。
- `translations/game/zz_cn.rpy` 和 `zz_cn_patterns.rpy`：自制的运行时补丁脚本。
- `tools/`：原 `tools/` 顶层的 133 个 `.py` / `.ps1`（拼装、语料构建、覆盖统计、构建发布等；已排除 `pylib/` 第三方库和 `.pyc` / `.pyo`），再加上 `tools/fixpack/` 的 8 个反编译/诊断脚本、`README.md` 和 `notes/` 里 6 份笔记，合计 15 个文件。
- `docs/原始工程说明.md` 和 `docs/发布前自检.txt`（原 `data/logs/dist_check.txt`）。

未收录：`patch/game/fonts/` 里的两个字体（Noto Sans SC，各约 10.6 MB）、任何 `.rpyc`、`data/` 下 40 MB 的 `cn_all/` 中间语料和 780 个文件、`data/fonts`、`_archive/`、`shots/` 截图、`data/logs` 里其余的日志、发布脚本用到的大体积译文中间件，以及成品 zip。

## 怎么装、怎么卸

- 玩家包内双击 `安装.bat`，或者运行 `install_cn.ps1 "<游戏目录>"`（目录里要有 `Scheherazade.exe`）。安装后默认语言是 Chinese，可以在 Preferences → Language 切回 English；卸载时运行 `卸载.bat`。
- FixPack 要单独安装。原 README 说明安装前会先备份到 `game/_backup_fixpack_时间戳/`。

## 重建线索

- 发布入口是 `tools/build_dist.ps1`，它会把发布版 `zz_cn.rpy` 内嵌进去，重新生成 `dist/Scheherazade_CN_v1.0`，然后按 `data/logs/dist_check.txt` 里的 `language='chinese'`、`language_translates=44898`、`strings_count=10359` 三项验收。这个脚本和一部分拼装脚本绑定了旧本机路径和本地生成的语料，需要修改路径，再补上字体和基础语料才能运行。
- 仓库里没有 Noto 字体、原始 `.rpyc` 或 `data/` 中间语料，`tools/build_dist.ps1` 这些只能算原工程记录，无法直接在仓库里从零跑通，所以是 B 档。所有 `.py` / `.ps1` 的绝对路径都替换成了占位符。
- 原工程的 `tools/` 有 535 个文件，包含第三方 `pylib` 和大量中间脚本；这里只留了能公开的 `.py` / `.ps1` 和 `fixpack`。其中有 10 个仍是 Python 2 语法（比如 `assemble_all.py`、`assemble_strings.py`、`cn_tool.py`、`count_strings.py`、`fixpack/persist_dump.py`），在 Python 3 下不能直接运行，我没有改写它们。

## 验证与边界

- 已交付（2026-11-21）：`Scheherazade_CN_v1.0.zip` 为 17,495,029 字节（原 README 记约 16.7 MB，解压 33 MB，160 个文件：150 个 `tl/chinese/*.rpy`、`zz_cn.rpy`、`zz_cn_patterns.rpy`、两个字体、安装/卸载脚本）；`Scheherazade_FixPack_v1.0.zip` 为 337,966 字节（原 README 记 338 KB，解压 420 KB，21 个文件）。
- 原 README 的自检结果：`language='chinese'`、`language_translates=44898`、`strings_count=10359`；全量语料统计首行是 `blocks=44898 unique=41178 chars_unique=3367883 bad=0`；安装只新增 154 个文件，不修改 exe、rpa、存档和成就。
- 已知边界：绘制在美术资源里的文字无法修改，主菜单的 New Game / Save Game、报纸刊头、技能徽章、卡牌上的 GO!/Select/Keep/Discard 本来就是图片；少数运行时拼接短句仍是英文；字体是把 NotoSansSC-VF 按固定字重导出成 `cn.ttf` 和 `cn_bold.ttf` 两个静态字体（各约 10.6 MB，覆盖 3,672 个字形）。
- FixPack 和汉化包互相独立。按原工程记录，3 个社区 rpyc（成就、技能、灵感）经过了开发商邮件授权，另外 2 个自制 rpy（缩放、成就）加 5 份文档；成品只在 Release 附件和原说明里，未放入源码树。

## 目录与许可

`project.json` 是元数据，`translations/` 是翻译块和自制脚本，`tools/` 是原工程脚本和 FixPack 工具，`docs/` 是工程说明与自检记录。脚本用 [MIT](../../LICENSE)，自有译文用 [CC BY-NC-SA 4.0](../../LICENSE-Translations.md)；官方剧本原文、社区授权内容、字体和第三方库不包含在本仓库的译文许可内，详见 [NOTICE.md](NOTICE.md)。
