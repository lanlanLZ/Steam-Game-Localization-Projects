# NOTICE · Knights of Pen and Paper +1 简体中文补丁工程（KOPP1）

## 本仓库内容

- `tools/` 下作者自写的脚本与源码：MIT 许可，见仓库根 [`LICENSE`](../../LICENSE)；嵌入在脚本中的自写译文片段按 CC BY-NC-SA 4.0（另有说明除外）。
- `translations/` 下作者自有的译文、译表、mod 源工程文本与审校记录：CC BY-NC-SA 4.0，见仓库根 [`LICENSE-Translations.md`](../../LICENSE-Translations.md)；原游戏文本、官方译文与第三方内容除外（见下）。
- `docs/` 中的原工程说明与报告：可引用、转载并注明来源，不得用于商业倒卖；其中引用的游戏原文/官方文本仍归原权利人。
- 路径占位符（如 `__PROJECT_ROOT__`）与脱敏后的配置仅为复现参考，不含真实本机路径、密钥或令牌。

## 游戏

《Knights of Pen and Paper +1》（Steam AppID 231740）的原始文本、名称、商标、美术、字体、代码与官方本地化译文归其开发者/发行商及各自权利人所有。本仓库不分发游戏本体、破解或盗版联机服务；请购买正版使用。

## 特别说明（KOPP1）

- 原工程的中文主文本（`03_构建输入/zh_final/` 的 11 个 `EN_*.xml`，3,639 条）来自 **2013 年 3DM 社区旧补丁**；其授权状态未能确认，因此本仓库**不收录**这些 XML、由它们生成的任何游戏资源，也**不在 GitHub Release 重新上传**包含这些译文的成品包。本仓库的 CC BY-NC-SA 4.0 仅适用于作者原创的 DLC 补译 `translations/dlc_zh.json`、审校/说明文字与代码，不适用于 3DM 旧译。
- 仓库不包含 `04_构建产物/`（修改后的 `resources.assets`、`.resS`、`Assembly-CSharp.dll`）、`06_备份/`（正版游戏资源）、`05_反编译/`、`08_素材/` 的图集/字体二进制、`07_探针/` 的 DLL、`Game.locres` 或任何游戏本体资源。
- 原工程的发布包 `KOPP1_CN_Patch_Steam_v2.zip` 仍在作者本地 `01_发布包/` 存档，本库只保留工程中可公开的自有部分。

## 许可边界与联系

- 第三方组件（如 BepInEx、XUnity.AutoTranslator、JSGME、Unity/Ren'Py/TextMeshPro、字体等）不适用本仓库的 MIT 或 CC BY-NC-SA 许可；如 Release 包或文档提及它们，其许可以各自发行包/官方文本为准。
- 本仓库对游戏文本的引用仅用于对准文本、说明修改与存档研究；如权利人认为某文件不适宜公开，请开 Issue 并说明具体文件与权利依据，我们会尽快处理。
- 纠错、术语讨论与报错请开 Issue；各项目安装、版本、已知限制见项目 `README.md` 与 `docs/原始工程说明.md`。
