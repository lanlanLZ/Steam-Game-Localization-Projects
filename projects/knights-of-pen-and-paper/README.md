# Knights of Pen and Paper +1 简体中文补丁工程（KOPP1）

> Steam 正版资源移植旧译 + DLC 补译（工具与自有部分存档）。本项目由本地工程目录整理而来，属于 **C · 仅存档** 档。

## 项目档案

| 项 | 内容 |
|---|---|
| 游戏原名 | Knights of Pen and Paper +1 |
| Steam AppID | 231740 |
| 引擎 / 运行时 | Unity 5.6.5p3 + NGUI 位图字体 |
| 汉化 / 修改方式 | 移植旧版中文文本与 NGUI 单图集字形；替换资源文件与日期 IL |
| 工程版本 | v2.0 |
| 可复现档位 | **C · 仅存档**（定义见 [可复现分级标准](../../docs/可复现分级标准.md)） |
| 状态 | 已发布 |
| 成品包 | 暂不提供（原因见下） |
| 最后更新 | 2026-12-19 |

## 内容与范围

《Knights of Pen and Paper +1》（Steam AppID 231740，Unity 5.6.5p3 + NGUI 位图字体）的简体中文补丁工程。核心问题是 2013 年旧版补丁为 Unity 4.1.2 整包替换、缺少 Steam 原生层导致战斗结算 NRE 卡死；本方案保留 Steam 5.6.5p3 正版本体，只移植文本与字形（2 个资源文件 + 1 个日期 DLL）。原工程记录规模：4,395 条译文（3DM 旧译 3,639 + 自译 DLC 756）、2,174 字形、单图集 2048×4096。

本仓库收录：

- `translations/dlc_zh.json`：作者自译的 DLC《闹鬼之秋》756 条补译（可公开的自有译文部分）。
- `tools/`：原 `02_构建脚本/` 的 152 个 `.py` + 9 个 `.ps1`（含 `build_newfont19.py`、`辅助/patch_day_all.ps1`、`历史版本/` 探索脚本），以及 `07_探针/` 的 6 个 `.cs` 探针与 `patch_probe.py`（合计 168 个文本文件；`.dll`、`.exe` 等二进制已排除）。
- `docs/原始工程说明.md` 与 `docs/诊断与修复报告.md`（原 `01_报告/`）。

**不收录**：`03_构建输入/zh_final/`（第三方旧译 XML）、`dlc_keys.json`（含原版键数据）、`04_构建产物/`、`06_备份/`、`05_反编译/`、`08_素材/`、`07_探针/` 的 DLL、成品 zip、任何游戏原版资源。因此本项目定为 **C 档（仅存档）**。

## 重建线索（为何仅为 C 档）

- 原 README 的最终构建入口 `build_newfont19.py` 读取 `backup_orig/resources.assets` + `.resS`、`zh_final/` 冻结 XML、`dlc_zh.json`、`SourceHanSansSC-Regular.ttf`、`coin_glyph.png`，依赖 UnityPy 1.25.2 + Pillow/numpy；日期 DLL 由 `patch_day_all.ps1` 处理。
- `zh_final/` 与正版游戏原资源、字体、图集二进制都没有随仓库提供，所以**不能**按仓库重建出原补丁；本库只把可公开的脚本、DLC 补译与报告存下来，供学习/审查。
- 原 README 给出的最终哈希（仅作历史验证口径，对应资产不在本库）：`resources.assets` `1c99955f…a342fb`、`resources.assets.resS` `fc2a64d7…502825`、`Assembly-CSharp.dll` `f8867879…3dfb98`。

## 验证与边界

- 已交付（2026-11-20）本地包 `KOPP1_CN_Patch_Steam_v2.zip`（4,198,419 B，不在 GitHub Release 重新分发）；原工程记录替换件为 `knightspp_Data/resources.assets`（3,758,696 B）、`resources.assets.resS`（88,227,840 B）与 `Managed/Assembly-CSharp.dll`（654,848 B）。
- 技术结论（详见原 README 与诊断报告）：旧包整包替换会造成成就接口空引用导致战斗卡死；新方案保留正版本体；位图字体必须并进原 `Interface` 图集/材质；`.resS` 流式资源按 16 B 对齐追加；3DM 旧译每汉字间空格需剥离；日期 4 处 `ldstr` 改为 `" 天"`；DLC 内容并入主线、旧存档需新开档才能看到 DLC。
- 授权范围：本库只能确认 `dlc_zh.json` 与自写代码为作者自有；旧译部分不属本库授权，禁止把本库内容误当作旧译的再许可依据。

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
