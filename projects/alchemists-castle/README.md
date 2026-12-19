# Alchemist's Castle 简体中文汉化

《Alchemist's Castle》（Steam AppID 726340）的从零汉化。游戏是 Unity 2017.4.40f1（Mono x64）加 TextMeshPro 1.0.55，一共汉化 111 条、27,545 个英文字符：68 条界面与剧情，43 条日志。自行制作了 952 个字形、3 页 1024×1024 的 Alpha8 位图字体，最终只替换 `AC_Data/Managed/` 下两个 DLL，资产文件均未改动。

| 项 | 内容 |
|---|---|
| 引擎 / 运行时 | Unity 2017.4.40f1 Mono x64 + TextMeshPro 1.0.55（NGUI/UGUI） |
| 修改方式 | 运行时 DLL 注入（`ACChinese.dll` + `Assembly-CSharp.dll` 替换） |
| 当前版本 | v1.0 |
| 可复现档位 | **B · 部分可复现**（[分级标准](../../docs/可复现分级标准.md)） |
| 成品包 | [GitHub Release · alchemists-castle-v1.0](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/alchemists-castle-v1.0) |

## 收录了什么

- `translations/`：`cn_ui.json`（68 条界面和剧情），`cn_journal_a.json`、`cn_journal_b.json`、`cn_journal_c.json`（日志合计 43 条）。全部是自译。
- `tools/`：C# 源码 `src/ACChinese.cs`（运行时）、`src/AcTool.cs`（Cecil 注入）、`src/Deploy.cs`、`src/IlDump.cs`、`probe/ProbeACChinese.cs`，还有 Python 脚本 `gen_strings.py`、`build_atlas.py`。
- `docs/原始工程说明.md` 和 `docs/字体分析报告.txt`（原 `00_分析/font_report.txt`）。

未收录：`01_原版备份/`（原 DLL、`Localization.xml`、TMP DLL）、`00_分析/` 里的原文 `en_source.json` / `journal_en.txt`、`02_构建/work/` 里的编译产物和 `res/cjk.bin`、`04_探针包/` 与 `05_测试包v4/` 的二进制、成品 `ACChinese.dll`，以及任何游戏资源。

## 重建线索

原 README 记录的流程如下（脚本已脱敏，需自行还原路径）：

```text
python tools/gen_strings.py      # cn_*.json -> 02_构建/res/cn.txt（校验富文本和 printf 占位符）
python tools/build_atlas.py      # 按译文用字生成 02_构建/res/cjk.bin 和字体报告
AcTool.exe patch-start / patch-lang / patch-dialog / verify ...  # 三步注入，最后 problems=0
```

- `build_atlas.py` 用到跨项目的 TTF 光栅器（原 README 指的是 ASAMU 的 `ttf_raster.py`，本仓库的 `a-story-about-my-uncle/tools/ttf_raster.py` 有收录）和 Source Han Sans SC 字体，字体不在仓库里。
- 编译 `ACChinese.dll` 需要游戏自带的 .NET 2.0 profile `mscorlib.dll`、Cecil（或者能用的等价编译/注入环境）和嵌入资源；`AcTool.exe`、`Mono.Cecil.dll` 等二进制都没提供，所以只能算 B 档。
- 注入点是 `UIManager::Start`、`OptionsPanel::OnLanguageChanged` 和 `DialogPanel::SetMessage`。原 README 提醒过，`ACChinese.cs` 头注释里写的 “two places” 已经过时了。

## 验证与边界

- 已交付 v1.0。原玩家包 `AlchemistsCastle_CN_v1.0.zip` 为 1,628,317 字节；发布包只替换 `ACChinese.dll`（3,211,776 字节，SHA-256 `417bfb48…43e23b6`）和 `Assembly-CSharp.dll`（438,272 字节，SHA-256 `13878ace…21293d`），包内附了原版哈希清单、安装/卸载脚本和预览截图。
- 原 README 记录了不少实现细节和注意事项：位图字形的 `glyph.y` 是从图集顶端往下量的；TMP 里 `em == PointSize`；`Ascender` 要不小于 0.88 em，否则首行会被裁；相邻字形 `PAD=3`；没有空格的中文要按几何预算分页；日志前缀必须是半角 `[日志 #N]`。其它细节见原 README。
- 语言档位硬编码在 0/1/2，靠 IL 注入和运行时给 `Dropdown` 补选项。`PlayerPrefs "Language"` 是恢复语言的入口，卸载时会清掉相关的注册表值。

## 目录与许可

`project.json` 是元数据，`translations/` 是自译 JSON，`tools/` 是 C# 和 Python 源码，`docs/` 是说明和字体报告。脚本用 [MIT](../../LICENSE)，自有译文用 [CC BY-NC-SA 4.0](../../LICENSE-Translations.md)；游戏原文、素材和第三方内容不包含在本仓库授权范围内，见 [NOTICE.md](NOTICE.md)。
