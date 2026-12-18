# Tales of Maana: Lucy 简体中文文本修复补丁

> Ren'Py 全量重译 2,105 条正文 + 410 条界面并替换缺字字体。本项目由本地工程目录整理而来，属于 **B · 部分可复现** 档。

## 项目档案

| 项 | 内容 |
|---|---|
| 游戏原名 | Tales of Maana: Lucy |
| Steam AppID | 2461990 |
| 引擎 / 运行时 | Ren'Py 8.3.7.25031702 |
| 汉化 / 修改方式 | 全量重译并生成 .rpy 译文 + Noto Sans SC 子集字体替换 |
| 工程版本 | v1.2 |
| 可复现档位 | **B · 部分可复现**（定义见 [可复现分级标准](../../docs/可复现分级标准.md)） |
| 状态 | 已发布 |
| 成品包 | [GitHub Release · tales-of-maana-v1.2](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/tales-of-maana-v1.2) |
| 最后更新 | 2026-12-19 |

## 内容与范围

Ren'Py 8.3.7 视觉小说《Tales of Maana: Lucy》（Steam AppID 2461990，Steam 0.7-beta 2025-06-21 构建）的简体中文文本修复补丁 v1.2：按法语原文全量重译 2,105 条正文 + 410 条界面（合计约 4.2 万汉字），并换掉缺 820 字的原版日文字体。原工程记录 canonic 模板 2,826 条、字号/标点/专名暖金标记等细节；详见原 README。

本仓库收录：

- `translations/`：`final_dialogue.json`（2,105 条正文）、`final_strings.json`（410 条界面）、`glossary.csv`、`noun_markup.json`——作者自译语料。
- `tools/`：20 个 Python 脚本（`extract_tl.py`、`make_batches.py`、`merge_translations.py`、`build_zh.py`、`verify_patch.py`、`make_font.py`、`package_dist.py` 等）。
- `docs/原始工程说明.md`。

**不收录**：`patch/game/tl/zh/` 57 个生成后的 `.rpy`、`patch/game/fonts/` Noto Sans SC 字体、`patch/` 安装/卸载脚本与说明、`data/` 中 `zz_template.json`、`zz_template`、`en_blocks.json`、`zh_blocks.json`、批处理/QA 中间件与全部 `.rpyc`、`qa_scratch/`、成品 zip。

## 重建线索

原 README 的四步（需按本机改路径；部分脚本仍保留旧路径常量，已脱敏为占位符）：

```
python tools/build_zh.py           # canonical 模板 + final_*.json -> patch/game/tl/zh/*.rpy
python tools/make_font.py          # 生成 NotoSansSC-Lucy-{Regular,Bold}.ttf 子集
python tools/verify_patch.py       # 条数/标签/插值/格式符/字体 cmap 静态验收
python tools/package_dist.py v1.2  # -> dist/…zip + SHA256SUMS.txt
```

- 但 `zz_template.json`（canonical 2,826 条）、Noto 字体、`make_font.py` 依赖的跨项目字体/`pylib`、原游戏脚本与补丁树都不在仓库；原 README 明确 `package_dist.py`、`apply_qa_fixes.py`、`punct_final.py` 的 `BASE` 仍写死旧本机路径（已脱敏）且已不存在。因此为 **B 档（部分可复现）**：译文完整、校验/生成脚本齐全，但重建需补齐模板、字体与路径。
- `make_font.py` 原依赖旧版工作区的 Scheherazade 字体与 `tools/pylib`（原 README 提到它们后来分别位于同级的 `03_项目/Scheherazade/data/fonts/`、`03_项目/Scheherazade/tools/pylib/`），这些在公开仓库中不提供。

## 验证与边界

- 已交付 v1.2（2026-11-10；v1.1 同日首发，修 67 处 + 40 条半角标点）；既有玩家包 `TalesOfMaana-Lucy_CN_TextFix_v1.2.zip` 为 1,869,167 B（原 README 记约 1.78 MB / 解压 3.02 MB / 68 文件，含 `README.md`、`SHA256SUMS.txt`（67 项）、`LICENSE-OFL.txt`、使用说明、安装/卸载脚本与 `game/`）。
- 原 README 记录：译文合计 42,020 个 CJK 字符；原版日文字体 8,201 字形，缺 820 个正文用非 ASCII 字符，2,516/2,844 条受影响；补字体后 2,036 个非 ASCII 字符 0 缺字；canonical 模板 2,826 条 = 2,105 正文 + 721（含 common.rpy 311 条未重译仅做标点规范化）；全量重译，术语表见 `translations/glossary.csv`。
- 原 README 记录“覆盖率 100% ≠ 合格”与打包口径差异（实际 57 个 `tl/zh` 文件，不是旧日志的 56 个）；`patch/` 内不含 README/SHA256SUMS，它们只在 Release 附件包内。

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
