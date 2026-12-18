# Alchemist's Castle 简体中文汉化

> Unity TMP/UGUI 运行时注入：111 条界面与日志汉化。本项目由本地工程目录整理而来，属于 **B · 部分可复现** 档。

## 项目档案

| 项 | 内容 |
|---|---|
| 游戏原名 | Alchemist's Castle |
| Steam AppID | 726340 |
| 引擎 / 运行时 | Unity 2017.4.40f1 Mono x64 + TextMeshPro 1.0.55（NGUI/UGUI） |
| 汉化 / 修改方式 | 运行时 DLL 注入（ACChinese.dll + Assembly-CSharp.dll 替换） |
| 工程版本 | v1.0 |
| 可复现档位 | **B · 部分可复现**（定义见 [可复现分级标准](../../docs/可复现分级标准.md)） |
| 状态 | 已发布 |
| 成品包 | [GitHub Release · alchemists-castle-v1.0](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/alchemists-castle-v1.0) |
| 最后更新 | 2026-12-19 |

## 内容与范围

《Alchemist's Castle》（Steam 726340，Unity 2017.4.40f1 / Mono x64 + TMP 1.0.55）的从零汉化，共 111 条 / 27,545 个英文字符（68 条界面与剧情 + 43 条日志），自制 952 字形、3 页 1024×1024 Alpha8 的位图字体，仅替换 `AC_Data/Managed/` 下两个 DLL，零资产改动。

本仓库收录：

- `translations/`：`cn_ui.json`（68 条界面/剧情）、`cn_journal_a.json`、`cn_journal_b.json`、`cn_journal_c.json`（日志合计 43 条）——全部为自译。
- `tools/`：C# 源码 `src/ACChinese.cs`（运行时）、`src/AcTool.cs`（Cecil 注入）、`src/Deploy.cs`、`src/IlDump.cs`、`probe/ProbeACChinese.cs`，以及 Python `gen_strings.py`、`build_atlas.py`。
- `docs/原始工程说明.md`（原 README）与 `docs/字体分析报告.txt`（原 `00_分析/font_report.txt`）。

**不收录**：`01_原版备份/`（原 DLL/Localization.xml/TMP DLL）、`00_分析/` 的原文 `en_source.json`/`journal_en.txt`、`02_构建/work/` 的编译产物与 `res/cjk.bin`、`04_探针包/` 与 `05_测试包v4/` 的二进制、成品 `ACChinese.dll`、任何游戏资源。

## 重建线索

原 README 的流程（脚本已脱敏，需还原路径）：

```
python tools/gen_strings.py      # cn_*.json -> 02_构建/res/cn.txt（校验富文本/printf 占位符）
python tools/build_atlas.py      # 译文用字 -> 02_构建/res/cjk.bin + 字体报告
AcTool.exe patch-start / patch-lang / patch-dialog / verify ...  # 三步注入，最后 problems=0
```

- `build_atlas.py` 依赖跨项目的 TTF 光栅器（见原 README 提到的 ASAMU `ttf_raster.py`，本库 `a-story-about-my-uncle/tools/ttf_raster.py` 有收录）与 Source Han Sans SC 字体；字体不在仓库。
- 编译 `ACChinese.dll` 需要游戏自带的 .NET 2.0 profile `mscorlib.dll`、Cecil（或可用的等价编译/注入环境）与嵌入资源；`AcTool.exe`、`Mono.Cecil.dll` 等二进制未随仓库提供。因此属 **B 档（部分可复现）**。
- 注入点为 `UIManager::Start`、`OptionsPanel::OnLanguageChanged`、`DialogPanel::SetMessage`（原 README 提醒 `ACChinese.cs` 头注释的 “two places” 已过时）。

## 验证与边界

- 已交付 v1.0；既有玩家包 `AlchemistsCastle_CN_v1.0.zip` 为 1,628,317 B；发布包只替换 `ACChinese.dll`（3,211,776 B，SHA-256 `417bfb48…43e23b6`）与 `Assembly-CSharp.dll`（438,272 B，SHA-256 `13878ace…21293d`），包内附原版哈希清单、安装/卸载脚本与预览截图。
- 原 README 记录的限制/坑：位图字形 `glyph.y` 自图集顶端向下量、TMP `em == PointSize`、`Ascender` 需 ≥ 0.88 em 以免首行被裁、相邻字形 `PAD=3`、无空格中文按几何预算分页、日志前缀必须半角 `[日志 #N]` 等；详见原 README。
- 语言档位硬编码在 0/1/2，靠 IL 注入与运行时给 `Dropdown` 补项；`PlayerPrefs "Language"` 是恢复入口，卸载会清理相关注册表值。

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
