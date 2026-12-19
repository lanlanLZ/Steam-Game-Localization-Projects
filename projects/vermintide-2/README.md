# Warhammer: Vermintide 2 官方中文文本修正（VCNFix）

Stingray 引擎《战锤：末世鼠疫 2》（Steam AppID 552500）官方简体中文的修正 mod，属于 sanctioned mod。它 hook 本地化的 `_base_lookup`，用返回的原文查询整串，再逐条 `gsub` 术语，只修改显示文字，不改动游戏文件和数据。整串替换一共 166 条（11 条参数错位、13 条手改错字病句、142 条官方漏译），术语统一 13 条。工坊 ID 3826156965；工坊版源工程在 `modsrc/VCNFix/`（7 个文件），自用版是单文件 `fixmod/VCNFix.mod`（24,190 字节，借用 Skip Intro 的槽位）。

| 项 | 内容 |
|---|---|
| 引擎 | Stingray |
| 修改方式 | Lua mod hook 本地化 `_base_lookup`：166 条整串替换 + 13 条术语统一 |
| 当前版本 | v1.0 |
| 可复现档位 | **B · 部分可复现**（[分级标准](../../docs/可复现分级标准.md)） |
| 成品包 | [GitHub Release · vermintide-2-v1.0](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/vermintide-2-v1.0) |

## 收录了什么

- `translations/modsrc/VCNFix/`：工坊版 mod 源工程 7 个文件：`VCNFix.mod`、`settings.ini`、`resource_packages/VCNFix/VCNFix.package`、`scripts/mods/VCNFix/VCNFix.lua`、`VCNFix_text.lua`（166 条整串加 13 条术语）、`VCNFix_data.lua`、`VCNFix_localization.lua`。
- `translations/review/`：15 份审校记录文件，包括 `placeholder_order_fixes.csv`、`untranslated_fixes.csv`、`number_mismatch_review.csv`、`term_all_groups.csv`、`term_unify_candidates.csv`、`num28.txt`、5 个 `blk_0x*.txt`、`untranslated_list.txt`、`hash_pair_sample.txt`、`fix_keys_probe.txt`、`term_contexts.txt`。
- `tools/`：原 `tools/` 的 84 个 Python 脚本，比如 `pair_en_zh.py`、`audit.py`、`export*`、`write_*_review`、`build_fixmod.py`、`build_modsrc.py`、`verify_fixmod.py`。
- `docs/原始工程说明.md`。

未收录：根目录的 `en_zh.csv`、`keys_zh.csv`、`glossary_candidates.csv`、`audit_report.csv`、`audit_summary.txt`（官方全量对照和体检数据）；成品 `fixmod/VCNFix.mod`、`VCNFix-自用版.zip`、`VCNFix-modsrc.zip`（工坊版源码已经在 `translations/modsrc` 里明文保留）；任何游戏二进制或原始本地化资源。所以是 B 档。

## 怎么用、怎么重建

- 工坊版直接查看 `translations/modsrc/VCNFix/` 里的 7 个文件。玩家订阅工坊项并安装 Vermintide Mod Framework（VMF）后，从 Modded Realm 启动。
- 自用版的入口 `tools/build_fixmod.py` 会读取 `review/` 里的 CSV 和旧路径常量（已脱敏）来生成单文件 `VCNFix.mod`；`build_modsrc.py` 还需要本地工坊模板工程目录（`core/physx_metadata` 等模板文件缺失时不会复制），这个模板不在仓库里。`verify_fixmod.py` 可以进行键、值、花括号和 BOM 的抽检。
- 原始全量语料 `en_zh.csv` 这些不在仓库，`pair_en_zh.py`、`audit.py` 无法直接从仓库重新运行。工坊源码是仓库里可以直接阅读和审阅的成品源。
- Release 说明：这次整理没有重新构建；Release 的 zip 只是把原来 `01_发布包/Vermintide2/` 的 6 个文件原样压缩（`VCNFix.mod` 24,190 字节，加安装/卸载脚本和说明），zip 是这次整理生成的，SHA-256 见 Release 页。包内 `install.ps1` 会自动找 Steam 库和 Skip Intro 目录，把原 `skip_intro.mod` 备份成 `skip_intro.mod.vcnorig` 再覆盖，`uninstall.ps1` 负责还原。原 `说明.txt` 里的版本、安装路径和第三方依赖说明保持原样。

## 验证与边界

- 已交付：创意工坊 v1.0（ID 3826156965）和自用版 v1.0（2026-10-24）。原工程记录 `modsrc` 是 7 个文件、166 条整串加 13 条术语；`fixmod` 是 14 条术语（其中和 `modsrc` 有重复项，属于历史遗留，不是统计错了）。
- 原 README 的结论：key 是哈希，只能按文本匹配；参数错位（比如 `%d` 和 `%.1f%%` 的顺序写反）才是真正的主要问题；28 条数字体检里，21 条是误报、5 条配对错误、确实有错 2 条；“报告条数”不等于“问题数”；166 和 142/13/11 的关系见开头。
- 边界：mod 只读 hook，不改动游戏数据；在 sanctioned 机制下只在模组界生效，官方界面（基地、HUD 里的烘焙文字）保持原样。不要与“天赋与属性文本修正”这类同型 mod 同时启用，两个 hook 会让部分文本恢复为英文。Skip Intro 更新后，自用版需要重新安装。

## 目录与许可

`project.json` 是元数据，`translations/` 是工坊源码和审校记录，`tools/` 是原工程脚本，`docs/` 是原始工程说明。脚本用 [MIT](../../LICENSE)，自有译文和修正文本用 [CC BY-NC-SA 4.0](../../LICENSE-Translations.md)；官方全量文本、游戏素材和第三方内容不包含在内，见 [NOTICE.md](NOTICE.md)。
