# NOTICE · Warhammer: End Times – Vermintide 1 简体中文汉化工程（VCNText）

## 本仓库内容

- `tools/` 下作者自写的脚本与源码：MIT 许可，见仓库根 [`LICENSE`](../../LICENSE)；嵌入在脚本中的自写译文片段按 CC BY-NC-SA 4.0（另有说明除外）。
- `translations/` 下作者自有的译文、译表、mod 源工程文本与审校记录：CC BY-NC-SA 4.0，见仓库根 [`LICENSE-Translations.md`](../../LICENSE-Translations.md)；原游戏文本、官方译文与第三方内容除外（见下）。
- `docs/` 中的原工程说明与报告：可引用、转载并注明来源，不得用于商业倒卖；其中引用的游戏原文/官方文本仍归原权利人。
- 路径占位符（如 `__PROJECT_ROOT__`）与脱敏后的配置仅为复现参考，不含真实本机路径、密钥或令牌。

## 游戏

《Warhammer: End Times – Vermintide》（Steam AppID 未随本地工程记录）的原始文本、名称、商标、美术、字体、代码与官方本地化译文归其开发者/发行商及各自权利人所有。本仓库不分发游戏本体、破解或盗版联机服务；请购买正版使用。

## 特别说明（Vermintide 1）

- 原工程的全量中文语料/成品 Lua（`_build/vt1full.lua`，15,277 条）主要来源于续作官方中文与 2015 年社区旧草案的整理，授权状态未能确认，**不收录**在本仓库；`_build/corpus/` 四张主表及其它参考/草稿 CSV 同样不收录。
- 本仓库 `translations/` 不包含译文文件；仅收录作者自写的 `payload/` C 源码与 `tools/` 脚本（按 MIT）。不包含成品 `VCNText.mod`、`d3d11_multifont_8192.dll`、`glyphs.bin`、生成的 Lua、字体或游戏 bundle；也**不提供 GitHub Release**。
- 原工程也没有进入 `01_发布包/`；此项目在本地已交付（用户实机验收），本库只作工程源码/踩坑记录存档。

## 许可边界与联系

- 第三方组件（如 BepInEx、XUnity.AutoTranslator、JSGME、Unity/Ren'Py/TextMeshPro、字体等）不适用本仓库的 MIT 或 CC BY-NC-SA 许可；如 Release 包或文档提及它们，其许可以各自发行包/官方文本为准。
- 本仓库对游戏文本的引用仅用于对准文本、说明修改与存档研究；如权利人认为某文件不适宜公开，请开 Issue 并说明具体文件与权利依据，我们会尽快处理。
- 纠错、术语讨论与报错请开 Issue；各项目安装、版本、已知限制见项目 `README.md` 与 `docs/原始工程说明.md`。
