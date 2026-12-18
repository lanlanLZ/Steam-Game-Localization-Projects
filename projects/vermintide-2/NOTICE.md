# NOTICE · Warhammer: Vermintide 2 官方中文文本修正（VCNFix）

## 本仓库内容

- `tools/` 下作者自写的脚本与源码：MIT 许可，见仓库根 [`LICENSE`](../../LICENSE)；嵌入在脚本中的自写译文片段按 CC BY-NC-SA 4.0（另有说明除外）。
- `translations/` 下作者自有的译文、译表、mod 源工程文本与审校记录：CC BY-NC-SA 4.0，见仓库根 [`LICENSE-Translations.md`](../../LICENSE-Translations.md)；原游戏文本、官方译文与第三方内容除外（见下）。
- `docs/` 中的原工程说明与报告：可引用、转载并注明来源，不得用于商业倒卖；其中引用的游戏原文/官方文本仍归原权利人。
- 路径占位符（如 `__PROJECT_ROOT__`）与脱敏后的配置仅为复现参考，不含真实本机路径、密钥或令牌。

## 游戏

《Warhammer: Vermintide 2》（Steam AppID 552500）的原始文本、名称、商标、美术、字体、代码与官方本地化译文归其开发者/发行商及各自权利人所有。本仓库不分发游戏本体、破解或盗版联机服务；请购买正版使用。

## 特别说明（Vermintide 2）

- 仓库不包含官方完整中英对照语料（原 `en_zh.csv` 约 3 MB / 25,916 对）、`keys_zh.csv`、`glossary_candidates.csv`、`audit_report.csv` 以及从游戏提取的原始本地化文件；它们属于官方文本/批量导出，不随本源码树分发。
- 仓库收录的是作者自写 mod 源码（`translations/modsrc/VCNFix/`，7 个自有文本文件）、`translations/review/` 审校记录和 `tools/` 脚本（MIT）；审校记录中引用的原文/官方译文归原权利人，本库 CC BY-NC-SA 4.0 仅覆盖作者新增的修改与整理部分。
- Release 附件 `Vermintide2-VCNFix-v1.0.zip` 是把原工程 `01_发布包/Vermintide2/` 中已有的 6 个玩家成品/安装文件（`VCNFix.mod`、`install.ps1`、`uninstall.ps1`、`安装.bat`、`卸载.bat`、`说明.txt`）原样打包，**没有重新构建 mod**；未包含论坛发帖正文。

## 许可边界与联系

- 第三方组件（如 BepInEx、XUnity.AutoTranslator、JSGME、Unity/Ren'Py/TextMeshPro、字体等）不适用本仓库的 MIT 或 CC BY-NC-SA 许可；如 Release 包或文档提及它们，其许可以各自发行包/官方文本为准。
- 本仓库对游戏文本的引用仅用于对准文本、说明修改与存档研究；如权利人认为某文件不适宜公开，请开 Issue 并说明具体文件与权利依据，我们会尽快处理。
- 纠错、术语讨论与报错请开 Issue；各项目安装、版本、已知限制见项目 `README.md` 与 `docs/原始工程说明.md`。
