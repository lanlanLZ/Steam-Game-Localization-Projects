# Steam 游戏汉化工程库

这里公开我（[lanlanLZ](https://github.com/lanlanLZ)）做 Steam 游戏简体中文汉化时留下的**工程源**：译表、脚本、技术文档和校验记录。

- 面向玩家：到 [Releases](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases) 下载打包好的补丁。
- 面向同行：看 [仓库规范](docs/仓库规范.md) 和 [贡献指南](docs/贡献指南.md)，欢迎 Issue / PR 指错、补译。
- 本仓库**不包含**游戏本体、游戏原始资源、第三方运行时二进制或字体文件，请支持正版。
- 整理原则：**只上传工程中可公开、来源清楚的部分**；已删除或原本缺失的中间件不重建、不编造；拿不准授权的内容先不公开。可复现程度按 [可复现分级标准](docs/可复现分级标准.md) 分为 A / B / C，目前 12 个项目为 **B 档 9 个、C 档 3 个、A 档 0 个**。

## 项目一览

<!-- BEGIN:PROJECTS -->
| 项目 | 简介 | 可复现档位 | 版本 | 状态 |
|---|---|---|---|---|
| [35MM 简体中文移植（NS 官中 → Steam PC）](projects/35mm/README.md) | NS 官方繁中移植到 Steam PC 1.6：工具与流程存档 | B · 部分可复现 | v1.2 | 已发布 |
| [A Story About My Uncle 简体中文汉化（ASAMU）](projects/a-story-about-my-uncle/README.md) | UE3 字幕 480 句 + 界面 335 条 + GFx 字体的完整汉化 | B · 部分可复现 | v1.3.1 | 已发布 |
| [After Hours 简体中文汉化](projects/after-hours/README.md) | GameMaker 贴图重绘 + 中文字体注入的从零汉化 | B · 部分可复现 | v1.0 | 已发布 |
| [Alchemist's Castle 简体中文汉化](projects/alchemists-castle/README.md) | Unity TMP/UGUI 运行时注入：111 条界面与日志汉化 | B · 部分可复现 | v1.0 | 已发布 |
| [Beat The Game 简体中文汉化](projects/beat-the-game/README.md) | UGUI 静态文本 + 运行时钩子；TMP 11 条保留英文 | B · 部分可复现 | v1.0 | 已发布 |
| [Knights of Pen and Paper +1 简体中文补丁工程（KOPP1）](projects/knights-of-pen-and-paper/README.md) | Steam 正版资源移植旧译 + DLC 补译（工具与自有部分存档） | C · 仅存档 | v2.0 | 已发布 |
| [1931: Scheherazade 简体中文汉化](projects/scheherazade/README.md) | Ren'Py 全量汉化 44,898 段剧情 + 10,359 条界面字符串 | B · 部分可复现 | v1.0 | 已发布 |
| [ShellShockLive 简体中文修正 Mod](projects/shellshock-live/README.md) | 官方中文补全 + 机翻纠正：1,191 条译表，运行时替换并带字体兜底 | B · 部分可复现 | v1.0.3 | 已发布 |
| [SnowBot 简体中文汉化](projects/snowbot/README.md) | UE5 界面 117 条唯一文本 + 字体，单 pak 补丁（构建链部分缺失） | C · 仅存档 | v1.0 | 已发布 |
| [Tales of Maana: Lucy 简体中文文本修复补丁](projects/tales-of-maana/README.md) | Ren'Py 全量重译 2,105 条正文 + 410 条界面并替换缺字字体 | B · 部分可复现 | v1.2 | 已发布 |
| [Warhammer: End Times – Vermintide 1 简体中文汉化工程（VCNText）](projects/vermintide-1/README.md) | Stingray 文本 mod + D3D11 字体图集：仅代码/流程源码存档 | C · 仅存档 | v1.1.0 | 已发布 |
| [Warhammer: Vermintide 2 官方中文文本修正（VCNFix）](projects/vermintide-2/README.md) | 官方简中修正 mod：166 条整串替换 + 13 条术语统一 | B · 部分可复现 | v1.0 | 已发布 |

> 每个项目的安装方法、更新日志与已知问题见其 README；成品补丁请到 Releases 下载。
<!-- END:PROJECTS -->

档位说明：

| 档位 | 含义 |
|---|---|
| **A · 完整可复现** | 结合正版游戏与公开工具，可按仓库文档从工程源重建发布包 |
| **B · 部分可复现** | 译表、核心脚本与文档齐全；个别中间件、二进制或配置未随仓库分发，重建需补依赖 |
| **C · 仅存档** | 保留译文或说明，不保证可重建 |

> 档位只表示「别人下载后能重建到什么程度」，不代表汉化质量；各项目为什么是这个档位、缺了什么，见 [可复现分级标准](docs/可复现分级标准.md)。已有本地成品包且可公开的项目放在 GitHub Releases；KOPP1（旧译授权待确认）与 Vermintide 1（语料来源待确认）暂不提供 Release。

## 目录结构

```text
Steam-Game-Localization-Projects/
├─ README.md                 本文件（“项目一览”由脚本自动生成）
├─ index.json                机器可读的项目索引（自动生成）
├─ LICENSE                   代码许可：MIT
├─ LICENSE-Translations.md   译表/译文许可：CC BY-NC-SA 4.0（署名-非商业-相同方式共享）
├─ NOTICE.md                 版权范围与第三方组件说明
├─ docs/                     仓库规范、贡献指南
│  └─ 可复现分级标准.md       A/B/C 判定、各项目定档依据与升级条件
├─ templates/project/        新项目模板
├─ shared/                   跨项目通用脚本（Python 标准库）
│  ├─ new_project.py         从模板新建一个项目
│  ├─ build_index.py         重新生成 index.json 与下方项目一览
│  └─ check_repo.py          提交前体检（大文件、二进制、敏感路径、译表格式）
└─ projects/                 12 个汉化工程（每个项目一个 slug 目录）
   ├─ shellshock-live/       样板项目：lang/ + 脱敏 config/ + 打包/安装/校验工具
   ├─ 35mm/                  NS 官方繁中移植的工具与流程存档
   ├─ after-hours/           GameMaker 贴图重绘 + 字体注入
   ├─ alchemists-castle/     Unity TMP/UGUI 运行时注入
   ├─ a-story-about-my-uncle/ UE3 字幕与界面
   ├─ beat-the-game/         UGUI 静态补丁 + 运行时钩子
   ├─ knights-of-pen-and-paper/ Steam 正版移植旧译 + 自译 DLC（旧译不公开）
   ├─ scheherazade/          Ren'Py 6 全量翻译与 FixPack 工具
   ├─ snowbot/               UE5 界面与 pak 工程
   ├─ tales-of-maana/        Ren'Py 8 全量重译
   ├─ vermintide-1/          C 语言字体/文本注入源码（语料不公开）
   └─ vermintide-2/          官方中文修正 mod 工坊源工程
      通用结构：project.json / README.md / NOTICE.md / docs/（原工程说明与报告）
      译文目录：lang/（ShellShockLive 的 key=value 表）或 translations/（其它项目的原生格式：
                JSON、CSV、TSV、.rpy、Lua mod 源码、C# 源码等）
      工具目录：tools/（各项目的自写构建、分析与验证脚本，路径已脱敏）
```

## 常用命令

需要 Python 3.10+（只用标准库，无需 `pip install`）。

```powershell
# 提交前体检
python shared/check_repo.py

# 改了 project.json 或新增项目后，刷新 README 项目一览与 index.json
python shared/build_index.py

# 新建一个待填写的项目骨架
python shared/new_project.py my-game --name "某游戏 简中汉化"
```

## 许可

- **代码 / 脚本**（`shared/`、`projects/*/tools/` 及 `tools/` 下的源码）：[MIT](LICENSE)。
- **译表与自有译文**（`projects/*/lang/`、`projects/*/translations/` 中作者自有部分及文档中的译文；另有标注的第三方/官方译文除外）：[CC BY-NC-SA 4.0](LICENSE-Translations.md)——可免费使用、分享、非商业修改，须署名并注明修改，衍生译文须同许可发布；**禁止商用、倒卖、付费下载/付费墙**。
- 各项目的官方中文、第三方旧译、官方素材与字体不适用上述译文许可，范围见项目 `NOTICE.md`。
- 游戏原作文本、名称、商标、素材归各自权利人，本仓库不授予这些权利；详见 [NOTICE.md](NOTICE.md)。

> 补丁是对游戏客户端的本地修改，可能有被反作弊/联网条款限制的风险。每个项目的 README 会写明自己的风险提示，请自行判断后使用。
