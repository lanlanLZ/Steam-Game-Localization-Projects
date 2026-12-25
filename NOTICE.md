# 版权与许可范围

本仓库（Steam-Game-Localization-Projects）由 lanlanLZ 和贡献者维护。里面的内容不是同一种版权状态，按类别分开看：

| 内容 | 在哪里 | 适用许可 |
|---|---|---|
| 脚本与工具源码 | `shared/`、`projects/*/tools/`、`templates/` | MIT，见 `LICENSE` |
| 作者自有的译表、译文、校对文本 | `projects/*/lang/**`、`projects/*/translations/**` 中属于作者的部分，以及文档里引用的自有译文片段 | CC BY-NC-SA 4.0，见 `LICENSE-Translations.md`；官方译文、第三方旧译、外部语料不在其中，具体范围看各项目 `NOTICE.md` |
| 项目文档、技术说明、配置模板 | `docs/`、`projects/*/README.md`、`projects/*/docs/`、`config/` | 作者保留署名权。可以引用、转载，请注明来源，不要拿去做商业倒卖 |
| 游戏原文、名称、商标、素材 | 仓库不包含游戏本体和原始资源；只保留对码用的键名和短句 | 归各游戏作者、发行商所有 |
| 第三方工具、字体与外部译文 | BepInEx、XUnity.AutoTranslator、JSGME、字体资产、官方中文、社区旧译等 | 不随源码树分发；官方或第三方译文不适用本仓库的译文许可，第三方组件按各自原许可 |

## 几点说明

1. 这里是汉化**工程存档**，不提供游戏本体，也不分发破解、游戏原始资源包、反编译产物或盗版联机服务。
2. 译表里的原文列只是为了对准游戏内文本而留下的键名和短句，著作权仍属于原游戏作者。权利人如果认为某处公开不合适，联系我们，我们会配合调整。
3. 各项目自己的 `NOTICE.md` 会写清范围。比如 35MM 的 NS 官方繁中、KOPP1 的 3DM 旧译、Vermintide 1 的旧草案语料、Vermintide 2 的官方完整对照，都不随本仓库授权或分发。
4. GitHub Releases 里的成品包可能带有第三方运行时，如 JSGME、BepInEx、XUnity.AutoTranslator、TMP 字体资产。源码树里没有这些二进制；项目 `NOTICE.md` 没列到、但包里实际存在的组件，以它们原发行包的许可为准。常见的几项：
   - **BepInEx**：LGPL-2.1；
   - **XUnity.AutoTranslator**：MIT；
   - **JSGME**（JoneSoft Generic Mod Enabler）：免费软件，Copyright JoneSoft；
   - **TMP 字体资产**（如 `arialuni_sdf_u2019`）：通常随 XUnity.AutoTranslator 的 `TMP_Font_AssetBundles` 发行包获取；其来源与再分发条款以原发行包说明为准（是否源自 Arial Unicode MS 尚待独立核实）。

   这些组件只是让补丁能跑起来，本仓库的许可不覆盖它们，也不会改变它们自己的许可。
5. 项目 README 里写的反作弊、联机风险，只是当时测试过程的记录，不是保证。用补丁可能产生的后果由使用者自己承担。
6. 展示页图标与概览图（`docs/assets/logo.svg`、`docs/assets/overview.svg` 及 `logo-*.png`）里的汉字轮廓取自 **霞鹜文楷 LXGW WenKai**（SIL Open Font License 1.1），只为展示而转成静态路径，不随仓库分发完整字体。网页样式里的字体栈只调用访问者本机已有的字体，不加载网络字体。

## 联系

- 报错、纠错、术语讨论：请开 Issue。
- 版权或下架请求：也请开 Issue，说明具体文件和权利依据，我们会尽快处理。
