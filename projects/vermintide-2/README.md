# Warhammer: Vermintide 2 官方中文文本修正（VCNFix）

> 官方简中修正 mod：166 条整串替换 + 13 条术语统一。本项目由本地工程目录整理而来，属于 **B · 部分可复现** 档。

## 项目档案

| 项 | 内容 |
|---|---|
| 游戏原名 | Warhammer: Vermintide 2 |
| Steam AppID | 552500 |
| 引擎 / 运行时 | Stingray |
| 汉化 / 修改方式 | Lua mod hook 本地化 `_base_lookup`：166 条整串替换 + 13 条术语统一 |
| 工程版本 | v1.0 |
| 可复现档位 | **B · 部分可复现**（定义见 [可复现分级标准](../../docs/可复现分级标准.md)） |
| 状态 | 已发布 |
| 成品包 | [GitHub Release · vermintide-2-v1.0](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/vermintide-2-v1.0) |
| 最后更新 | 2026-12-19 |

## 内容与范围

Stingray 引擎《战锤：末世鼠疫 2》（Steam AppID 552500）官方简体中文的修正 mod（sanctioned）：hook 本地化 `_base_lookup`，用返回的原文查整串并逐条 `gsub` 术语，只改显示、不改游戏文件、不改游戏数据。原工程记录 166 条整串替换（11 条参数错位 + 13 条手改错字病句 + 142 条官方漏译）+ 13 条术语统一；工坊 ID 3826156965；工坊版源工程为 `modsrc/VCNFix/`（7 文件），自用版单文件为 `fixmod/VCNFix.mod`（24,190 B，借 Skip Intro 槽位）。

本仓库收录：

- `translations/modsrc/VCNFix/`：工坊版 mod 源工程 7 个文件：`VCNFix.mod`、`settings.ini`、`resource_packages/VCNFix/VCNFix.package`、`scripts/mods/VCNFix/VCNFix.lua`、`VCNFix_text.lua`（166 整串 + 13 术语）、`VCNFix_data.lua`、`VCNFix_localization.lua`。
- `translations/review/`：15 个审校记录文件（`placeholder_order_fixes.csv`、`untranslated_fixes.csv`、`number_mismatch_review.csv`、`term_all_groups.csv`、`term_unify_candidates.csv`、`num28.txt`、5 个 `blk_0x*.txt`、`untranslated_list.txt`、`hash_pair_sample.txt`、`fix_keys_probe.txt`、`term_contexts.txt`）。
- `tools/`：原 `tools/` 的 84 个 Python 脚本（`pair_en_zh.py`、`audit.py`、`export*`、`write_*_review`、`build_fixmod.py`、`build_modsrc.py`、`verify_fixmod.py` 等）。
- `docs/原始工程说明.md`。

**不收录**：根目录 `en_zh.csv`、`keys_zh.csv`、`glossary_candidates.csv`、`audit_report.csv`、`audit_summary.txt`（官方全量对照/体检数据）；成品 `fixmod/VCNFix.mod`、`VCNFix-自用版.zip`、`VCNFix-modsrc.zip`（工坊版源码已在 `translations/modsrc` 中以明文保留）；任何游戏二进制/原始本地化资源。因此为 **B 档（部分可复现）**。

## 重建线索

- 工坊版：直接使用 `translations/modsrc/VCNFix/` 的 7 个文件。玩家订阅工坊项 + 安装 Vermintide Mod Framework（VMF），从 Modded Realm 启动。
- 自用版：原入口 `tools/build_fixmod.py` 读取 `review/` CSV 与旧路径常量（已脱敏为占位符）生成单文件 `VCNFix.mod`；`build_modsrc.py` 还需要本地工坊模板工程目录（其中 `core/physx_metadata` 等模板文件缺失时不会复制），该模板不在仓库。`verify_fixmod.py` 可做键/值/花括号/BOM 抽检。
- 原始全量语料（`en_zh.csv` 等）不在仓库，`pair_en_zh.py`/`audit.py` 无法直接从仓库重跑；工坊源码是仓库可直接读取/审阅的成品源。
- Release 打包说明：本次整理未重新执行构建；Release zip 仅将原 `01_发布包/Vermintide2/` 的 6 个文件原样压缩（`VCNFix.mod` 24,190 B + 安装/卸载脚本 + 说明），zip 为本次整理生成，SHA-256 见 Release 页。原 `说明.txt` 中的版本、安装路径与第三方依赖说明保持原样。

## 验证与边界

- 已交付：创意工坊 v1.0（ID 3826156965）与自用版 v1.0（2026-10-24）；原工程记录 modsrc 为 7 文件、166 整串 + 13 术语，`fixmod` 为 14 条术语（含与 `modsrc` 相同的重复项，属历史遗留，不是统计错误）。
- 原 README 记录的结论：key 是哈希只能按文本匹配；参数错位（如 `%d`/`%.1f%%` 顺序写反）是真正痛点；数字体检 28 条中 21 条误报、5 条配对错误、真错 2 条；“报告条数”不等于“问题数”；166 与 142/13/11 的关系见上。
- 边界：mod 只读 hook、不改游戏数据；sanctioned 机制下只在模组界生效，官方界面（基地/HUD 烘焙文字）保持原样；不要与“天赋与属性文本修正”等同型 mod 同开（双 hook 会让部分文本回英文）；Skip Intro 更新后自用版需重装。
- 原始打包说明：`install.ps1` 自动找 Steam 库与 Skip Intro 目录，把原 `skip_intro.mod` 备份为 `skip_intro.mod.vcnorig` 后覆盖；`uninstall.ps1` 还原。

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
