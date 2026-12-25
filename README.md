<p align="center">
  <img src="docs/assets/logo-256.png" width="104" height="104" alt="Steam 游戏汉化工程库图标">
</p>

<h1 align="center">Steam 游戏汉化工程库</h1>

<p align="center">
  能公开的译表、脚本、问题记录和验证过程，都收在这里。
</p>

<!-- BEGIN:BADGES -->
<p align="center">
  <a href="https://lanlanlz.github.io/Steam-Game-Localization-Projects/"><img alt="在线展示页" src="https://img.shields.io/badge/展示页-在线浏览-2E7FB0?style=for-the-badge&labelColor=26221C"></a>
  <img alt="12 个工程" src="https://img.shields.io/badge/工程-12_个-6B6457?style=for-the-badge&labelColor=26221C">
  <img alt="A 档 0 个" src="https://img.shields.io/badge/A_档-0_个-3F8F5E?style=for-the-badge&labelColor=26221C">
  <img alt="B 档 9 个" src="https://img.shields.io/badge/B_档-9_个-2E7FB0?style=for-the-badge&labelColor=26221C">
  <img alt="C 档 3 个" src="https://img.shields.io/badge/C_档-3_个-A9761C?style=for-the-badge&labelColor=26221C">
  <img alt="10 个成品包" src="https://img.shields.io/badge/成品包-10_个-3F8F5E?style=for-the-badge&labelColor=26221C">
</p>
<!-- END:BADGES -->

<p align="center">
  <a href="https://lanlanlz.github.io/Steam-Game-Localization-Projects/"><img src="docs/assets/overview.svg" alt="工程库数据概览：12 个工程、9 个 B 档、3 个 C 档、10 个 Release 成品包" width="100%"></a>
</p>

> [!TIP]
> **只想玩游戏？** 前往 [Releases](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases) 下载对应的包即可，无需关心源码。安装前请查看项目 README 中的适用版本和卸载方法。
>
> **想阅读工程、修改译文或继续开发？** 请从下面的[项目一览](#项目一览)中选择一个，或先阅读 [ShellShockLive 样板](projects/shellshock-live/README.md)。

> [!IMPORTANT]
> 仓库只放工程源，不放游戏本体、游戏原始资源、字体、第三方运行时和成品压缩包。已经删除或找不到授权依据的文件，这里没有补造。因此目前没有 A 档项目：9 个 B 档可以看清做法，但重建仍需自备一部分内容；3 个 C 档只能作为存档。

## 项目一览

<!-- BEGIN:PROJECTS -->
| 项目 | 简介 | 可复现档位 | 版本 | 状态 |
|---|---|---|---|---|
| [35MM 简体中文移植（NS 官中 → Steam PC）](projects/35mm/README.md) | NS 官方繁中移植到 Steam PC 1.6：工具与流程存档 | B · 部分可复现 | v1.2 | 已发布 |
| [A Story About My Uncle 简体中文汉化（ASAMU）](projects/a-story-about-my-uncle/README.md) | UE3 字幕 480 句 + 界面 335 条 + GFx 字体的完整汉化 | B · 部分可复现 | v1.3.1 | 已发布 |
| [After Hours 简体中文汉化](projects/after-hours/README.md) | GameMaker 贴图重绘 + 中文字体注入的从零汉化 | B · 部分可复现 | v1.0 | 已发布 |
| [Alchemist's Castle 简体中文汉化](projects/alchemists-castle/README.md) | Unity TMP/UGUI 运行时注入：111 条界面与日志汉化 | B · 部分可复现 | v1.0 | 已发布 |
| [Beat The Game 简体中文汉化](projects/beat-the-game/README.md) | UGUI 静态文本 + 运行时钩子；TMP 11 条保留英文 | B · 部分可复现 | v1.0 | 已发布 |
| [Knights of Pen and Paper +1 简体中文补丁工程（KOPP1）](projects/knights-of-pen-and-paper/README.md) | Steam 正版资源移植旧译 + DLC 补译（工具与自有部分存档） | C · 仅存档 | v2.0 | 无成品包 |
| [1931: Scheherazade 简体中文汉化](projects/scheherazade/README.md) | Ren'Py 全量汉化 44,898 段剧情 + 10,359 条界面字符串 | B · 部分可复现 | v1.0 | 已发布 |
| [ShellShockLive 简体中文修正 Mod](projects/shellshock-live/README.md) | 官方中文补全 + 机翻纠正：1,191 条译表，运行时替换并带字体兜底 | B · 部分可复现 | v1.0.3 | 已发布 |
| [SnowBot 简体中文汉化](projects/snowbot/README.md) | UE5 界面 117 条唯一文本 + 字体，单 pak 补丁（构建链部分缺失） | C · 仅存档 | v1.0 | 已发布 |
| [Tales of Maana: Lucy 简体中文文本修复补丁](projects/tales-of-maana/README.md) | Ren'Py 全量重译 2,105 条正文 + 410 条界面并替换缺字字体 | B · 部分可复现 | v1.2 | 已发布 |
| [Warhammer: End Times – Vermintide 1 简体中文汉化工程（VCNText）](projects/vermintide-1/README.md) | Stingray 文本 mod + D3D11 字体图集：仅代码/流程源码存档 | C · 仅存档 | v1.1.0 | 无成品包 |
| [Warhammer: Vermintide 2 官方中文文本修正（VCNFix）](projects/vermintide-2/README.md) | 官方简中修正 mod：166 条整串替换 + 13 条术语统一 | B · 部分可复现 | v1.0 | 已发布 |

> 每个项目的安装方法、更新日志与已知问题见其 README；成品补丁请到 Releases 下载。
<!-- END:PROJECTS -->

## 档位说明

| 档位 | 含义 |
|---|---|
| **A · 完整可复现** | 拥有正版游戏并按文档备齐公开依赖后，能从工程源重建发布包，而且实际完整执行过至少一次对照验证。 |
| **B · 部分可复现** | 译表、核心脚本和文档都在，缺少的是部分中间件、二进制、配置或原版素材。照着做能走通大半，但需要自行补齐，不能保证结果与发布包完全一致。 |
| **C · 仅存档** | 只保留部分译文、代码或说明，可供查阅和学习，不保证能够重建。 |

档位描述的是“别人拿到仓库后能重建到哪一步”，与汉化质量、文本数量无关。每个项目为什么定在这个档位、还缺什么、满足什么条件可以升级，都写在 [可复现分级标准](docs/可复现分级标准.md) 中。

目前有 10 个项目在 Releases 提供成品包。KOPP1 的旧译授权尚未确认，Vermintide 1 的语料来源尚未确认，所以这两个项目只公开自有部分，不重新分发成品。ShellShockLive 做过一次从已部署内容出发的重建测试：模组文件 265/265 逐字节一致，但因为模板说明有三处改动，整个压缩包的哈希与旧包不同；它仍然只算 B 档，细节见[验证记录](projects/shellshock-live/docs/验证记录.md)。

## 仓库结构

```text
Steam-Game-Localization-Projects/
├─ README.md                 本文件（“项目一览”由脚本生成）
├─ index.html                在线展示页（GitHub Pages 入口）
├─ index.json                机器可读的项目索引
├─ LICENSE                   脚本许可：MIT
├─ LICENSE-Translations.md   译文许可：CC BY-NC-SA 4.0
├─ NOTICE.md                 版权范围与第三方组件说明
├─ templates/site/           纸墨风展示页模板
├─ docs/                     仓库规范、贡献指南、分级标准；assets/ 放图标、站点样式和概览图
├─ templates/project/        新项目模板
├─ shared/                   通用脚本（只用 Python 标准库）
│  ├─ new_project.py         从模板新建项目
│  ├─ build_index.py         刷新索引、README 项目表与展示页
│  ├─ build_site.py          根据 index.json 生成 index.html 和概览图
│  ├─ wenkai_glyphs.py       概览图与图标用的霞鹜文楷字形轮廓
│  └─ check_repo.py          提交前体检
└─ projects/                 12 个汉化工程，一个项目一个目录
   ├─ shellshock-live/       样板：译表、脱敏配置、打包/安装/校验工具齐全
   ├─ 35mm/                  NS 官方繁中移植的工具与流程
   ├─ a-story-about-my-uncle/  UE3 字幕与界面
   ├─ after-hours/           GameMaker 贴图重绘与字体注入
   ├─ alchemists-castle/     Unity TMP/UGUI 运行时注入
   ├─ beat-the-game/         UGUI 静态补丁与运行时钩子
   ├─ knights-of-pen-and-paper/  Steam 正版移植旧译 + 自译 DLC
   ├─ scheherazade/          Ren'Py 6 全量翻译与 FixPack 工具
   ├─ snowbot/               UE5 界面与 pak 工程
   ├─ tales-of-maana/        Ren'Py 8 全量重译
   ├─ vermintide-1/          C 语言字体/文本注入源码
   └─ vermintide-2/          官方中文修正 mod 工坊源工程
```

每个项目目录通常包含以下内容：

- `project.json`：版本、档位、Release 标签等元数据；根目录的表格和展示页都从它生成。
- `README.md` / `NOTICE.md`：项目说明、复现边界、版权与第三方组件。
- `docs/`：原来的工程说明、技术报告和验证记录。
- `translations/`（或 ShellShockLive 的 `lang/`）：能公开的译文和译表。
- `tools/`：项目脚本，路径常量大多换成了占位符，运行前需根据自己的环境修改。

## 本地使用

需要 Python 3.10 或更高版本，不依赖第三方库：

```powershell
# 提交前检查：大文件、二进制、敏感路径、索引是否最新
python shared/check_repo.py

# 改了 project.json 或新增项目后，刷新 index.json、README 项目表和展示页
python shared/build_index.py

# 新建一个待填写的项目骨架
python shared/new_project.py my-game --name "某游戏 简中汉化"
```

展示页在本地可以直接用浏览器打开 `index.html`。修改文案或项目数据后，请记得再次运行 `build_index.py`，否则页面、概览图和 README 表格会不一致。

## 许可与转载

- 脚本和工具源码用 [MIT](LICENSE)。可以拿来使用、修改、再发布，保留版权声明即可。
- 作者自己的译表、译文和校对文本用 [CC BY-NC-SA 4.0](LICENSE-Translations.md)。可以免费使用、分享和非商业修改；转载或二次发布时请署名、附上仓库链接、写明修改内容，衍生译文也按同一许可发布。不得用于销售、设置付费墙或获取广告分成。
- 官方中文、第三方旧译、游戏原文、名称、商标和素材不在这两个许可里。每个项目实际包含什么、排除了什么，见它的 `NOTICE.md`；总说明在 [NOTICE.md](NOTICE.md)。

为游戏客户端打本地补丁存在风险，可能涉及反作弊或联网条款。每个项目的 README 都写明了当时的测试情况和已知问题，是否安装以及如何安装，请自行判断。

[![](https://img.shields.io/badge/powered_by-dsh-4D6BFE?style=flat-square&logo=deepseek&logoColor=white)](https://github.com/deepseek-ai/deepseek-harness)
