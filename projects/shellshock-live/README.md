# ShellShock Live 简体中文修正 Mod

> 给《ShellShock Live》（Steam AppID **326460**）做的简体中文补全与机翻纠正。
> 形态：**插件式**（BepInEx 6 + XUnity.AutoTranslator），只往游戏目录**新增**文件，不覆盖游戏原文件。
> 当前版本：**v1.0.3**（适配游戏 build `20701992`，Unity 2021.3.45f2 + IL2CPP）
> 可复现档位：**B · 部分可复现**（原因见文末）

## 玩家怎么装

成品补丁在本仓库的 Releases 下载：找到标签 `shellshock-live-v1.0.3`，下载 `ShellShockLive-zhCN-Mod-v1.0.3-JSGME.zip`（约 62.6 MB，268 条目）。

包内使用步骤（也写在包内 `JSGME使用说明.txt`）：

1. 退游戏。把包里的 `JSGME.exe`、`MODS` 文件夹、`卸载与清理.bat` 放到游戏根目录（Steam 库 → 右键游戏 → 管理 → 浏览本地文件；`...\steamapps\common\ShellShock Live\`）。如果根目录已有 `MODS`，把 `ShellShockLive 简中精修` 文件夹合并进去即可。
2. 双击 `JSGME.exe`（会弹 UAC，点“是”）。左边选中 `ShellShockLive 简中精修`，点中间的 `>` 启用，右边出现文件列表即复制完成。
3. 从 Steam 正常启动游戏。**第一次启动要 10–60 秒生成 interop，期间黑屏/未响应是正常的。**
4. 卸载：先在 JSGME 里选中该模组点 `<` 停用，再双击 `卸载与清理.bat` 清掉 BepInEx 运行时生成的 `BepInEx/`（interop、config、日志）、`dotnet/`、`winhttp.dll` 等残留；想彻底干净再删 `JSGME.exe`、`MODS/`、`JSGME.ini`。

## 这个项目做了什么

官方简中只覆盖了部分成就、武器和说明，且存在机翻和缺字。本工程在**不改动游戏文件**的前提下，用运行期文本替换补齐：

| 问题 | 现象 | 做法 |
|---|---|---|
| 界面大量英文 | 官中只覆盖成就/武器/说明；菜单、大厅、设置等界面框架几乎为零 | 采集在屏英文并补译界面框架，最终 566 条界面表 + 141 条漏译/动态正则 + 36 条大写别名 |
| 游戏自带名称仍英文 | 武器、地图、狗牌、主题、音乐等名称多为英文 | 覆盖 402 条名称 |
| 官中机翻、术语不统一 | 890 条官中里部分译文生硬或自相矛盾 | 审校后保留 46 条纠错（中文→更好的中文）；统一物品/回合/齿轮/公会等术语 |
| 缺字显示为 `□` | 中文由 TextMesh Pro 静态思源黑体图集渲染，图集外字符无字可显 | 配 `FallbackFontTextMeshPro=arialuni_sdf_u2019` 兜底字体 |

### 译表构成（共 1,191 条）

| 文件 | 条数 | 内容 |
|---|---:|---|
| `lang/zh_ui.txt` | 566 | 界面框架（菜单/大厅/设置/商店等） |
| `lang/zh_names.txt` | 402 | 游戏自带名称（武器/地图/狗牌/主题/音乐） |
| `lang/zh_gap.txt` | 141 | 英文漏译 + 动态串正则（如 `LEVEL N` → `N 级`） |
| `lang/zh_fix.txt` | 46 | 官中机翻纠正（中文→更好的中文） |
| `lang/zh_alias.txt` | 36 | 全大写别名（如 `TASER` → 泰瑟枪） |

术语口径：item=物品、round=回合、clan=公会、Gears=齿轮、XP=经验、rarity=普通/优秀/稀有/史诗/传说。各表格式、优先级与校验规则见 [`lang/README.md`](lang/README.md)。

> 译文说明：部分新增译文由 AI 辅助生成并经审校流程筛选，仍有错漏与生硬之处；欢迎 Issue 指正。译文许可见仓库根 [LICENSE-Translations.md](../../LICENSE-Translations.md)（CC BY-NC-SA 4.0，非商用、须署名、同许可共享）。

## 已知问题

- **字号混排**：中文由思源黑体渲染（偏粗、带描边），英文由 Klavika 渲染（偏细），全中文列表正常，中英混排时视觉不齐。
- **动态长串**：极少数由代码拼接的句子（含变量插值等）可能仍显示英文；XUnity 对 TMP 1.4.0 的个别 `SetCharArray` 钩子不生效。
- **联机风险**：游戏内含 Anti-Cheat Toolkit（CodeHash / HackDetector）与自研检测器。据原工程记录，作者曾在发布前进行多局联机（大厅/房间/对局），未出现作弊提示或掉线，日志仅出现平台级提示 `[ACTk] Injection Detector: is not supported on current platform!`；这是使用体验记录而非受控测试，也不代表服务端以后不会采取措施。接入注入式 Mod 仍属**风险自负**，介意勿用。请只在正版游戏上使用。
- **杀软误报**：`winhttp.dll` 是通用加载器载体，部分杀软可能误报；它来自 BepInEx 运行时，不是本仓库自编的二进制。
- **版本适配**：仅针对 build `20701992` 验证；游戏更新后可能需要调整。

## 工程目录

```text
projects/shellshock-live/
├─ project.json        项目元数据（版本 / 档位 / 标签）
├─ README.md           本说明
├─ NOTICE.md           本项目第三方组件与版权说明
├─ docs/
│  ├─ 技术方案.md       引擎/字体/路线诊断与架构
│  ├─ 验证记录.md       历史离线验证、发布验证与本次仓库自检
│  └─ 重建指南.md       拿到正版游戏与第三方运行时后如何重建发布包
├─ config/
│  ├─ AutoTranslatorConfig.example.ini  脱敏后的 XUnity 配置样例
│  └─ README.md        配置关键项说明
├─ lang/
│  ├─ zh_*.txt         5 张正式译表（1,191 条）
│  ├─ review/          审校分片与结果（official-fix / ui-review / name-review，含 final-overrides.tsv 定稿修订）
│  └─ README.md        译表格式、优先级、来源与合并脚本
└─ tools/
   ├─ build_release.py 由已部署环境/叠加层 + repo 译表打中间 zip
   ├─ build_jsgme.py   中间 zip → JSGME 发布包（含说明与卸载清理 bat）
   ├─ install_mod.py   将中间 zip 安装进游戏目录（只新增、不覆盖）
   ├─ uninstall_mod.py 卸载并列出将删除项（默认预览）
   ├─ merge_fixes.py   review/official-fix → zh_fix.txt（支持 --check）
   ├─ merge_names.py   review/name-review → zh_names.txt（支持 --check）
   ├─ coverage_report.py 读 BepInEx 日志统计译表覆盖
   ├─ meta_parse.py    IL2CPP global-metadata.dat v31 解析探针
   └─ README.md        各脚本用法与依赖
```

## 本地校验（不需要游戏）

在仓库根 `Steam-Game-Localization-Projects/` 执行：

```powershell
python shared/build_index.py --check
python shared/check_repo.py
python projects/shellshock-live/tools/merge_fixes.py --check
python projects/shellshock-live/tools/merge_names.py --check
```

`merge_fixes.py` 会核对 889 条官中原稿并重建 46 条定稿纠错；`merge_names.py` 会核对 8 组 402 条名称。两者都从原始审校分片 + `final-overrides.tsv` 重建，与正式表逐字节一致；本次 2026-12-19 实测均通过。运行覆盖统计需要游戏日志：`python projects/shellshock-live/tools/coverage_report.py --log <BepInEx/LogOutput.log>`。

## 版本记录

- **v1.0.3**（2026-11-26）：成就/挑战名对齐游戏内官中，33 处译名改回官中（如“坚定的玩家 / 投入的玩家 / 忠实的玩家”“伟大胜利”“坚持不懈”“维度”“有弹性的”“正中靶心”“联赛冠军”“乱世之王”“得分模式老兵”等），并修掉 2 处自相矛盾（工作日战士→工作日勇士、真见鬼→见鬼）。译表仍 1,191 条，无增删条目。
- **v1.0.2**（2026-11-21）：全表术语一致性清理（前缀家族 Mega→究极、Double/Dual→双连；货币统一为装饰点数/齿轮；硬编码计数改正则；36 条大写别名；补 `ADD AI` / `ADD HUMAN`）。
- **v1.0.1**：狗牌稀有度统一（普通/优秀/稀有/史诗/传说）+ 10 组武器家族命名统一（共 31 条）。
- **v1.0.0**：首个可发布包：界面 537 条 + 名称 402 条 + 官中纠正 46 条 + 正则/别名等，加 TMP 缺字兜底。

> 原工程完整更新日志详见 `docs/验证记录.md`；仓库内不放成品 zip，发布产物见 Releases。

## 为什么是 B 档（部分可复现）

- **已公开**：5 张正式译表、审校分片、全部自写脚本、脱敏配置样例、技术方案与验证记录。
- **未随仓库分发**：第三方运行时二进制（BepInEx 6 IL2CPP、XUnity.AutoTranslator、TMP 字体资产、.NET 运行时）与 JSGME，以及游戏本体；它们各自受原许可/版权约束，需从官方渠道自行获取。
- **历史已做过的验证**：原工程在隔离副本上验证过 BepInEx 加载、XUnity 文本替换、缺字兜底、离线运行与 JSGME 安装/卸载还原（见 [`docs/验证记录.md`](docs/验证记录.md)）。
- **本次公开整理实测（2026-12-19）**：先把已发布 v1.0.3 包解出的部署内容当作源目录，只用本仓库脚本和译表重打中间包与 JSGME 包；结果与原发布包同为 268 条目，模组载荷 265/265 文件及顶层 `JSGME.exe`、卸载 bat **逐字节一致**，仅新模板生成的 `JSGME使用说明.txt` 有 3 处措辞更新，整包 SHA-256 因此不同（详情见验证记录）。另外对安装/卸载脚本做了仓库外临时 mock 目录测试（首次安装、幂等重装、冲突拒绝、预览卸载、确认卸载）。
- **为什么仍是 B 档而不是 A**：第三方运行时二进制、字体资产、JSGME 与游戏本体未随仓库提供；本次也没有从零下载依赖重装游戏再构建或重新启动游戏实测。按 [`docs/重建指南.md`](docs/重建指南.md) 备齐依赖后可在已有部署环境基础上重建，但不承诺从仓库一键得到官方发布的同一个 zip。
