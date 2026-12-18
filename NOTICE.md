# NOTICE · 版权与许可范围

本仓库（Steam-Game-Localization-Projects）由 lanlanLZ 及贡献者维护。不同类别内容适用不同许可：

| 内容 | 位置示例 | 许可 |
|---|---|---|
| 脚本与工具源码 | `shared/`、`projects/*/tools/`、`templates/` | MIT（见 `LICENSE`） |
| 自有的译表、译文、校对文本 | `projects/*/lang/**`、`projects/*/translations/**` 中的自有部分、文档中的自有译文片段 | CC BY-NC-SA 4.0（见 `LICENSE-Translations.md`）；官方译文、第三方旧译、外部语料除外，范围见各项目 `NOTICE.md` |
| 项目文档、技术说明、配置模板 | `docs/`、`projects/*/README.md`、`projects/*/docs/`、`config/` | 作者保留署名权；可引用、转载并注明来源，不得用于商业倒卖 |
| 游戏原作文本、名称、商标、素材 | 本仓库不包含游戏本体与原始资源 | 归各游戏作者/发行商所有 |
| 第三方工具、字体与外部译文 | BepInEx、XUnity.AutoTranslator、JSGME、字体资产、官方中文、社区旧译等 | 不随源码树分发；官方/第三方译文不适用本仓库译文许可，第三方组件适用各自原许可 |

## 重要说明

1. 本仓库是**汉化工程存档**，不提供游戏本体，也不分发破解、游戏原始资源包、反编译产物或盗版联机服务。
2. 译表的“原文”一列只是为了对准游戏内文本而保留的键/短句，其著作权属于原游戏作者；如权利人要求调整，我们会配合处理。
3. 各项目 `NOTICE.md` 会写明本项目的具体范围（例如 35MM 的 NS 官方繁中、KOPP1 的 3DM 旧译、Vermintide 1 的旧草案语料、Vermintide 2 的官方完整对照都不随本仓库授权或分发）。发布包（GitHub Releases）中可能包含第三方组件（例如 JSGME、BepInEx、XUnity.AutoTranslator、TMP 字体资产）；本仓库源码树不含这些运行时二进制，各项目 `NOTICE.md` 未列出但包内实际携带的组件，以其原发行包许可为准。常见的几项：
   - **BepInEx**：LGPL-2.1；
   - **XUnity.AutoTranslator**：MIT；
   - **JSGME**（JoneSoft Generic Mod Enabler）：免费软件，Copyright JoneSoft；
   - **TMP 字体资产**（如 arialuni_sdf_u2019）：来自 Unity / TextMesh Pro 官方字体资产包，按其原条款使用。
   这些组件仅用于使补丁能够运行，本仓库的许可不覆盖、也不改变它们的许可。
4. 各项目 `README.md` 中的反作弊、联机风险提示仅为作者当时的测试记录，不构成任何保证。使用补丁造成的一切后果由使用者自行承担。

## 联系

- 报错、纠错、术语讨论：请开 Issue。
- 版权/下架请求：请开 Issue 并说明具体文件与权利依据，我们会尽快处理。
