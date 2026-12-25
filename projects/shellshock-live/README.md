# ShellShockLive 简体中文修正 Mod

给《ShellShock Live》（Steam AppID 326460）做的简体中文补全与机翻纠正。形态是插件式（BepInEx 6 + XUnity.AutoTranslator），只往游戏目录新增文件，不覆盖原文件。

| 项 | 内容 |
|---|---|
| 当前版本 | **v1.0.3**，适配 build `20701992`（Unity 2021.3.45f2 / IL2CPP） |
| 可复现档位 | **B · 部分可复现**（[分级标准](../../docs/可复现分级标准.md)） |
| 成品包 | [GitHub Release · shellshock-live-v1.0.3](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/shellshock-live-v1.0.3) |

## 玩家安装

从上面的 Release 下载 `ShellShockLive-zhCN-Mod-v1.0.3-JSGME.zip`（约 62.6 MB，268 个条目）。包里的 `JSGME使用说明.txt` 有同样的步骤：

1. 请先退出游戏。将包里的 `JSGME.exe`、`MODS` 文件夹和 `卸载与清理.bat` 放入游戏根目录（在 Steam 库中右键游戏 → 管理 → 浏览本地文件，一般在 `...\steamapps\common\ShellShock Live\`）。如果根目录已有 `MODS`，将 `ShellShockLive 简中精修` 文件夹合并进去。
2. 双击 `JSGME.exe`（会弹出 UAC，点击“是”）。左边选择 `ShellShockLive 简中精修`，点击中间的 `>` 启用，右侧出现文件列表即说明复制完成。
3. 从 Steam 正常启动。第一次启动要花 10–60 秒生成 interop，这期间黑屏或未响应是正常的。
4. 需要卸载时，先在 JSGME 中选中这个模组并点击 `<` 停用，再双击 `卸载与清理.bat`，清除 BepInEx 运行时生成的 `BepInEx/`（interop、config、日志）、`dotnet/`、`winhttp.dll` 等残留。如需彻底清理，再删除 `JSGME.exe`、`MODS/`、`JSGME.ini`。

## 改了什么

官方简中只覆盖了一部分成就、武器和说明，还夹杂着机翻和缺字。这个工程不改游戏文件，而是在运行时替换文本：

| 遇到的问题 | 原来的样子 | 处理方式 |
|---|---|---|
| 界面大段英文 | 官中主要覆盖成就、武器和说明，菜单、大厅、设置等界面框架基本没有 | 采集屏幕上出现的英文并补译，最终收录到 566 条界面表、141 条漏译/动态正则和 36 条大写别名 |
| 武器、地图等名称仍是英文 | 武器、地图、狗牌、主题、音乐的名称大多是英文 | 覆盖 402 条名称 |
| 官中机翻、术语不一致 | 官中导出统计 890 条（审校实际核对 889 条），其中有生硬或前后不一致的译法 | 逐条审校，留下 46 条纠错（中文改为更通顺的中文），并把物品、回合、齿轮、公会等术语统一 |
| 缺字显示成方框 | 中文靠 TextMesh Pro 的静态思源黑体图集渲染，图集里没有的字就画不出来 | 配 `FallbackFontTextMeshPro=arialuni_sdf_u2019` 作兜底字体 |

### 译表构成（共 1,191 条）

| 文件 | 条数 | 内容 |
|---|---:|---|
| `lang/zh_ui.txt` | 566 | 界面框架（菜单、大厅、设置、商店等） |
| `lang/zh_names.txt` | 402 | 游戏自带名称（武器、地图、狗牌、主题、音乐） |
| `lang/zh_gap.txt` | 141 | 英文漏译和动态串正则，例如 `LEVEL N` → `N 级` |
| `lang/zh_fix.txt` | 46 | 官中机翻纠正（中文 → 更好的中文） |
| `lang/zh_alias.txt` | 36 | 全大写别名，例如 `TASER` → 泰瑟枪 |

术语口径：item=物品、round=回合、clan=公会、Gears=齿轮、XP=经验，rarity 用普通/优秀/稀有/史诗/传说。各表的格式、优先级和校验规则在 [`lang/README.md`](lang/README.md)。

译文方面，部分新增内容由 AI 辅助生成，再经过审校筛选，难免还有错漏和读起来不顺畅的地方，欢迎提交 Issue 指正。自有译文采用 [CC BY-NC-SA 4.0](../../LICENSE-Translations.md)，非商用、须署名、同许可共享。

## 已知问题与风险

- **字体观感不统一**：中文由思源黑体渲染，偏粗、带描边；英文由 Klavika 渲染，偏细。纯中文列表没有明显问题，中英混排时观感不太整齐。
- **少数动态长句还是英文**：由代码拼接、带变量插值的句子，XUnity 对 TMP 1.4.0 的个别 `SetCharArray` 钩子不生效时就会漏掉。
- **联机和反作弊**：游戏里有 Anti-Cheat Toolkit（CodeHash / HackDetector）和自研检测器。按原工程记录，作者在发布前进行过几局联机（大厅、房间、对局），没有遇到作弊提示或掉线，日志里只有平台级提示 `[ACTk] Injection Detector: is not supported on current platform!`。这只是使用体验记录，不是受控测试，也不代表服务端以后不会采取措施。使用注入式 Mod 仍然风险自负，请只在正版游戏上使用。
- **杀软可能误报**：`winhttp.dll` 是通用的加载器载体，来自 BepInEx 运行时，并非本仓库自行编译的二进制。
- **只对 build 20701992 做过验证**：游戏更新以后可能需要重新适配。

## 工程目录

```text
projects/shellshock-live/
├─ project.json        项目元数据
├─ README.md / NOTICE.md
├─ docs/
│  ├─ 技术方案.md       引擎、字体、路线诊断与架构
│  ├─ 验证记录.md       历史离线验证、发布验证与本次仓库自检
│  └─ 重建指南.md       自备正版游戏和第三方运行时后怎么重建
├─ config/
│  ├─ AutoTranslatorConfig.example.ini  脱敏后的 XUnity 配置样例
│  └─ README.md        关键配置项说明
├─ lang/
│  ├─ zh_*.txt         5 张正式译表（1,191 条）
│  ├─ review/          审校分片和结果（official-fix / ui-review / name-review）
│  └─ README.md        格式、优先级、来源与合并脚本
└─ tools/
   ├─ build_release.py / build_jsgme.py  打中间包、再打成 JSGME 发布包
   ├─ install_mod.py / uninstall_mod.py  安装、卸载（卸载默认只预览）
   ├─ merge_fixes.py / merge_names.py    从审校分片生成正式表，支持 --check
   ├─ coverage_report.py / meta_parse.py 日志覆盖统计、IL2CPP 元数据探针
   └─ README.md        每个脚本的用法和依赖
```

## 本地校验（不用开游戏）

在仓库根目录执行：

```powershell
python shared/build_index.py --check
python shared/check_repo.py
python projects/shellshock-live/tools/merge_fixes.py --check
python projects/shellshock-live/tools/merge_names.py --check
```

`merge_fixes.py` 会核对 889 条官中原稿并重建 46 条定稿纠错；`merge_names.py` 核对 8 组共 402 条名称。两者都从审校分片加 `final-overrides.tsv` 重建，结果与正式表逐字节一致，2026-12-19 运行过一遍，均已通过。如需查看实际游戏中的覆盖情况，可以针对 BepInEx 日志运行 `python projects/shellshock-live/tools/coverage_report.py --log <BepInEx/LogOutput.log>`。

## 版本记录

- **v1.0.3**（2026-11-26）：成就和挑战名对齐游戏内官中，33 处译名改回官中（比如“坚定的玩家 / 投入的玩家 / 忠实的玩家”“伟大胜利”“坚持不懈”“维度”“有弹性的”“正中靶心”“联赛冠军”“乱世之王”“得分模式老兵”），另外修掉 2 处自相矛盾（工作日战士→工作日勇士、真见鬼→见鬼）。译表还是 1,191 条，没有增删。
- **v1.0.2**（2026-11-21）：全表清理术语一致性（前缀家族 Mega→究极、Double/Dual→双连；货币统一为装饰点数、齿轮；硬编码计数改正则；补 36 条大写别名；补 `ADD AI` / `ADD HUMAN`）。
- **v1.0.1**：狗牌稀有度统一（普通/优秀/稀有/史诗/传说），并统一 10 组武器家族命名，共 31 条。
- **v1.0.0**：首个发布包，含界面 537 条、名称 402 条、官中纠正 46 条、正则和别名等，再加上 TMP 缺字兜底。

更早的完整更新日志在 `docs/验证记录.md`。成品 zip 不放入 git，发布产物都在 Releases。

## 为什么是 B 档

- **公开了什么**：5 张正式译表、审校分片、全部自写脚本、脱敏配置样例、技术方案和验证记录。
- **没有随仓库分发什么**：第三方运行时二进制（BepInEx 6 IL2CPP、XUnity.AutoTranslator、TMP 字体资产、.NET 运行时）和 JSGME，以及游戏本体。它们受各自的许可和版权约束，需要从官方渠道自行获取。
- **以前做过的验证**：原工程在隔离副本里验证过 BepInEx 加载、XUnity 文本替换、缺字兜底、离线运行，还有 JSGME 安装和卸载还原，见 [`docs/验证记录.md`](docs/验证记录.md)。
- **2026-12-19 公开整理时做的测试**：先将已发布 v1.0.3 包解压出的部署内容作为源目录，只用本仓库的脚本和译表，重新构建中间包和 JSGME 包。结果同样是 268 个条目，模组载荷 265/265 文件以及顶层 `JSGME.exe`、卸载 bat 逐字节一致；只有新模板生成的 `JSGME使用说明.txt` 由于 3 处措辞更新而不同，所以整个包的 SHA-256 与旧包不一致。安装和卸载脚本另外在仓库外的临时 mock 目录里测试了首次安装、幂等重装、冲突拒绝、预览卸载和确认卸载。
- **为什么还不能标 A**：第三方运行时、字体资产、JSGME 和游戏本体都不在仓库里；这次也没有从 Steam 重装游戏、从零下载依赖重新构建，或者重新开游戏实测。按 [`docs/重建指南.md`](docs/重建指南.md) 备齐所需内容后，可以在已有部署环境的基础上重建，但无法只靠仓库一键得到与官方发布完全相同的 zip。
