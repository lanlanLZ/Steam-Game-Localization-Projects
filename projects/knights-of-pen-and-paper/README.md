# Knights of Pen and Paper +1 简体中文补丁工程（KOPP1）

《Knights of Pen and Paper +1》（Steam AppID 231740）的简体中文补丁工程，Unity 5.6.5p3 加 NGUI 位图字体。2013 年的旧补丁是按 Unity 4.1.2 整包替换的，没有 Steam 原生层，使用后会在战斗结算时出现 NRE 卡死。这个方案保留 Steam 5.6.5p3 的正版本体，只移植文本和字形：修改 2 个资源文件加 1 个日期 DLL。整个工程有 4,395 条译文（3DM 旧译 3,639 条，自译 DLC 756 条）、2,174 个字形，图集是单张 2048×4096。

| 项 | 内容 |
|---|---|
| 引擎 / 运行时 | Unity 5.6.5p3 + NGUI 位图字体 |
| 修改方式 | 移植旧版中文文本与 NGUI 单图集字形；替换资源文件与日期 IL |
| 当前版本 | v2.0 |
| 可复现档位 | **C · 仅存档**（[分级标准](../../docs/可复现分级标准.md)） |
| 成品包 | 暂不提供，原因见下 |

## 收录了什么

- `translations/dlc_zh.json`：自译的 DLC《闹鬼之秋》756 条补译，也是这个工程里我唯一能确认有权公开的译文。
- `tools/`：原 `02_构建脚本/` 的 152 个 `.py` 和 9 个 `.ps1`（含 `build_newfont19.py`、`辅助/patch_day_all.ps1`、`历史版本/` 里的探索脚本），加上 `07_探针/` 的 6 个 `.cs` 探针和 `patch_probe.py`，合计 168 个文本文件；`.dll`、`.exe` 这些二进制已经去掉。
- `docs/原始工程说明.md` 和 `docs/诊断与修复报告.md`（原 `01_报告/`）。

未收录：`03_构建输入/zh_final/`（第三方旧译 XML）、`dlc_keys.json`（含原版键数据）、`04_构建产物/`、`06_备份/`、`05_反编译/`、`08_素材/`、`07_探针/` 的 DLL、成品 zip，以及任何游戏原版资源。这也是它只能定为 C 档的原因。

## 为什么定为 C 档，能否重建

- 原 README 的最终构建入口是 `build_newfont19.py`，它读取 `backup_orig/resources.assets` 和 `.resS`、`zh_final/` 里冻结的 XML、`dlc_zh.json`、`SourceHanSansSC-Regular.ttf`、`coin_glyph.png`，依赖 UnityPy 1.25.2 和 Pillow/numpy；日期 DLL 交给 `patch_day_all.ps1` 处理。
- `zh_final/`、正版游戏的原资源、字体和图集二进制都不在仓库里，按目前公开的内容无法重建原补丁。这里留下的只是能公开的脚本、DLC 补译和报告，用于学习或审查。
- 原 README 记过最终哈希（只作历史口径，对应的文件不在仓库里）：`resources.assets` `1c99955f…a342fb`、`resources.assets.resS` `fc2a64d7…502825`、`Assembly-CSharp.dll` `f8867879…3dfb98`。

## 验证与边界

- 本地已交付（2026-11-20）`KOPP1_CN_Patch_Steam_v2.zip`（4,198,419 字节，不在 GitHub Release 重新分发）。原工程记录的替换件是 `knightspp_Data/resources.assets`（3,758,696 字节）、`resources.assets.resS`（88,227,840 字节）和 `Managed/Assembly-CSharp.dll`（654,848 字节）。
- 原工程得出的结论：旧包整包替换会让成就接口空引用，战斗随之卡死；新方案保留正版本体；位图字体必须并进原来的 `Interface` 图集和材质；`.resS` 这种流式资源要按 16 字节对齐追加；3DM 旧译每个汉字之间都夹着空格，需要剥离；日期处 4 个 `ldstr` 改成 `" 天"`；DLC 内容并进主线后，旧存档需要新开档才能看到。
- 授权边界：能确认属于我的是 `dlc_zh.json` 和自写代码。旧译部分不在本仓库的授权范围内，这里的许可不能当作 3DM 旧译的再许可依据。

## 目录与许可

`project.json` 是元数据，`translations/` 只有自译 DLC，`tools/` 是自写脚本和探针源码，`docs/` 是原工程说明与诊断报告。脚本用 [MIT](../../LICENSE)，自有译文用 [CC BY-NC-SA 4.0](../../LICENSE-Translations.md)；3DM 旧译、官方素材和第三方内容不包含在内，见 [NOTICE.md](NOTICE.md)。
