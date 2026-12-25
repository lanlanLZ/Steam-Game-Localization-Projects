# NOTICE · ShellShockLive 简体中文修正 Mod

## 本仓库内容

- `tools/` 下的脚本：MIT 许可，见仓库根 [`LICENSE`](../../LICENSE)。
- `lang/` 下的译表、校对文本、审校记录与文档中的译文：CC BY-NC-SA 4.0，见仓库根 [`LICENSE-Translations.md`](../../LICENSE-Translations.md)。
  - 其中 `zh_fix.txt` 与 `zh_ui.txt` 的一部分是对游戏官方简体中文的纠错/统一，`zh_names.txt`、`zh_gap.txt`、`zh_alias.txt` 等为新增补译；原游戏文本权利仍归原权利人。
- `config/*.example.ini` 为脱敏后的配置样例，不含任何密钥、本机路径或自定义翻译端点。

## 游戏

《ShellShock Live》（Steam AppID 326460）的原始文本、名称、商标、美术、字体与代码版权归 KChamp Games 及各自权利人所有。本仓库不包含游戏本体、`global-metadata.dat`、原始字体/图集、原始文本导出或任何游戏资源；请购买正版使用。

## Releases 成品包中会包含、但本仓库源码树不包含的第三方组件

| 组件 | 版本 | 用途 | 许可 / 说明 |
|---|---|---|---|
| BepInEx（IL2CPP 构建） | 6.0.0-be.793 | 运行时插件加载器 | LGPL-2.1（含第三方依赖，见其发行包内声明） |
| XUnity.AutoTranslator（BepInEx-IL2CPP 包） | 5.6.3.1 | 运行时文本替换 | MIT（见其发行包内 LICENSE） |
| .NET Runtime（随 BepInEx IL2CPP 发行包携带的自包含 CoreCLR） | 随 BepInEx 包 | 运行插件 | MIT（Microsoft / .NET Foundation） |
| TMP Font Asset `arialuni_sdf_u2019` | 来自 XUnity.AutoTranslator 的 `TMP_Font_AssetBundles` 发行包 | 缺字兜底字体 | 归原权利人所有；底稿来源与再分发条款以原发行包为准（是否源自 Arial Unicode MS 尚待独立核实）；字体资产本体不放入本仓库 |
| JSGME（Jonesoft Generic Mod Enabler） | 2.6.0.157 | 玩家侧可选安装器 | 免费软件，Copyright 2003–2010 JoneSoft；仅成品包内置，不放入本仓库 |

> 成品包只做本地显示文本的运行时替换，不修改游戏 exe、原始资源或存档；是否使用请自行评估联机合规与账号风险。上述第三方组件的许可以其各自发行包内原文为准。
