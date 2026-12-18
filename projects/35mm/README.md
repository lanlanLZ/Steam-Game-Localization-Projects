# 35MM 简体中文移植（NS 官中 → Steam PC）

> NS 官方繁中移植到 Steam PC 1.6：工具与流程存档。本项目由本地工程目录整理而来，属于 **B · 部分可复现** 档。

## 项目档案

| 项 | 内容 |
|---|---|
| 游戏原名 | 35MM |
| Steam AppID | 466500 |
| 引擎 / 运行时 | Unity 4.6.5f1 |
| 汉化 / 修改方式 | TextAsset / DLL 就地替换 + 贴图文字重绘（NS 官方繁中移植） |
| 工程版本 | v1.2 |
| 可复现档位 | **B · 部分可复现**（定义见 [可复现分级标准](../../docs/可复现分级标准.md)） |
| 状态 | 已发布 |
| 成品包 | [GitHub Release · 35mm-v1.2](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/35mm-v1.2) |
| 最后更新 | 2026-12-19 |

## 内容与范围

原工程是把 Nintendo Switch 版《35MM》的官方繁体中文文本、UI 和报纸页移植进 Steam PC 1.6 的补丁工程：正文以 `TextAsset` 就地替换，整体不重打包（`sharedassets1` 无法重建），`Assembly-UnityScript.dll` 一并修改以修正门禁信字号/行距；UI 41 个标签、报纸/文章页整页重绘。

本仓库收录：

- `tools/`：81 个自写 Python 脚本（分析、解包、文本对齐、贴图重绘、字体子集、patch、验证、发布入口 `build_release.py` 等）。
- `translations/README.md`：说明译文在各脚本内的位置，以及为什么官方繁中文本不单独分发。
- `docs/原始工程说明.md`：原工程 README（含五条结论与 v1.1/v1.2 记录）。

**不收录**：`01_原版备份/`（678 MB）、`02_构建产物/`（汉化后的 10 个游戏文件）、`03_素材与数据/`（NS 文本/字体/贴图素材）、原版字体与任何游戏二进制、成品 zip。

## 重建线索

- 脚本原有路径已脱敏；入口 `tools/build_release.py`（发布打包）以及 `patch_assets.py`、`patch_dll.py`、`menu_atlas_cn2.py`、`patch_sa1_font.py`、`patch_sa1_news.py`、`verify_patch.py` 等。
- 完整重建需要正版 Steam 版 `35MM_Data/` 原文件（尤其是 `sharedassets1.assets`、`sharedassets1.assets.resS`、`resources.assets`、`Assembly-UnityScript.dll` 等）、NS 版提取的素材/字体与本地 `03_素材与数据/` 数据；这些都没有随仓库提供，因此只能作为 **B 档（部分可复现）** 参考，不能仅凭本仓库重新生成补丁。

## 验证与边界

- 已交付版本 v1.2（2026-11-13），对应 Release 附件 `35MM_NS_CN_Patch_v1.2.zip`（2,532,040 B）；逐文件 `orig_md5` / `patched_md5` / `patched_size` 见原发布包内 `manifest.json`。
- 正文官方繁中覆盖率 94.5%，其余补译；文档记录仍为英文的部分：部分关卡「指示页副本」、`level16` 制作名单。
- v1.1 修复了 Dima 门禁信页被放大压住运行时代码的问题；v1.2 固定随机种子，使重建的贴图/文件校验稳定（内容与 v1.1 相同）。
- 游戏内语言保持「英文」槽位；Steam 更新或验证完整性会还原文件，需要重跑安装。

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
