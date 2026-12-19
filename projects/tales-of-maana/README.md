# Tales of Maana: Lucy 简体中文文本修复补丁

Ren'Py 8.3.7 视觉小说《Tales of Maana: Lucy》（Steam AppID 2461990，Steam 0.7-beta 2025-06-21 构建）的简体中文文本修复补丁 v1.2。按法语原文全量重译了 2,105 条正文和 410 条界面，合计约 4.2 万个汉字，同时更换了缺少 820 个字的原版日文字体。原工程里还记录了 canonical 模板 2,826 条、字号、标点和专名暖金标记等细节，见原 README。

| 项 | 内容 |
|---|---|
| 引擎 / 运行时 | Ren'Py 8.3.7.25031702 |
| 修改方式 | 全量重译并生成 `.rpy` 译文 + Noto Sans SC 子集字体替换 |
| 当前版本 | v1.2 |
| 可复现档位 | **B · 部分可复现**（[分级标准](../../docs/可复现分级标准.md)） |
| 成品包 | [GitHub Release · tales-of-maana-v1.2](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/tales-of-maana-v1.2) |

## 收录了什么

- `translations/`：`final_dialogue.json`（2,105 条正文）、`final_strings.json`（410 条界面）、`glossary.csv`、`noun_markup.json`。都是作者自译的语料。
- `tools/`：20 个 Python 脚本，包括 `extract_tl.py`、`make_batches.py`、`merge_translations.py`、`build_zh.py`、`verify_patch.py`、`make_font.py`、`package_dist.py` 等。
- `docs/原始工程说明.md`。

未收录：`patch/game/tl/zh/` 下 57 个生成后的 `.rpy`、`patch/game/fonts/` 的 Noto Sans SC 字体、`patch/` 里的安装/卸载脚本和说明、`data/` 里的 `zz_template.json`、`zz_template`、`en_blocks.json`、`zh_blocks.json`、批处理/QA 中间件和所有 `.rpyc`、`qa_scratch/`、成品 zip。

## 重建线索

原 README 记录的是四步，路径需按自己的环境修改。有些脚本仍保留旧路径常量，已经脱敏为占位符：

```text
python tools/build_zh.py           # canonical 模板 + final_*.json -> patch/game/tl/zh/*.rpy
python tools/make_font.py          # 生成 NotoSansSC-Lucy-{Regular,Bold}.ttf 子集
python tools/verify_patch.py       # 条数/标签/插值/格式符/字体 cmap 静态验收
python tools/package_dist.py v1.2  # -> dist/…zip + SHA256SUMS.txt
```

- 仓库里没有 `zz_template.json`（canonical 2,826 条）、Noto 字体、`make_font.py` 用到的跨项目字体和 `pylib`，也没有原游戏脚本和补丁树。原 README 写明 `package_dist.py`、`apply_qa_fixes.py`、`punct_final.py` 的 `BASE` 还写死着旧本机路径（已脱敏），那个目录早已不存在。所以只能算 B 档：译文完整，校验和生成脚本也完整，但重建需要补充模板、字体和路径。
- `make_font.py` 原来依赖旧版工作区里 Scheherazade 的字体和 `tools/pylib`（原 README 提到它们后来分别在 `03_项目/Scheherazade/data/fonts/` 和 `03_项目/Scheherazade/tools/pylib/`），这些在公开仓库里没有提供。

## 验证与边界

- 已交付 v1.2（2026-11-10；v1.1 是同一天首发，修了 67 处加 40 条半角标点）。玩家包 `TalesOfMaana-Lucy_CN_TextFix_v1.2.zip` 为 1,869,167 字节（原 README 记约 1.78 MB，解压 3.02 MB，68 个文件，含 `README.md`、`SHA256SUMS.txt`（67 项）、`LICENSE-OFL.txt`、使用说明、安装/卸载脚本和 `game/`）。
- 原 README 的数据：译文一共 42,020 个 CJK 字符；原版日文字体有 8,201 个字形，缺 820 个正文用到的非 ASCII 字符，2,516/2,844 条受影响；补完字体后，2,036 个非 ASCII 字符没有缺字；canonical 模板 2,826 条 = 2,105 条正文 + 721 条（其中 `common.rpy` 的 311 条没有重译，只做了标点规范化）。正文是全量重译，术语表见 `translations/glossary.csv`。
- 原 README 提醒过两件事：“覆盖率 100% 不等于合格”；打包口径也有出入，实际是 57 个 `tl/zh` 文件，不是旧日志里的 56 个。`patch/` 里不含 README 和 `SHA256SUMS`，它们只在 Release 附件包里。

## 目录与许可

`project.json` 是元数据，`translations/` 是自译 JSON 和术语表，`tools/` 是脚本，`docs/` 是原始工程说明。脚本用 [MIT](../../LICENSE)，自有译文用 [CC BY-NC-SA 4.0](../../LICENSE-Translations.md)；原游戏脚本、Noto 字体和第三方内容不包含在本仓库授权范围内，见 [NOTICE.md](NOTICE.md)。
