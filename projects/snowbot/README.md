# SnowBot 简体中文汉化

> UE5 界面 117 条唯一文本 + 字体，单 pak 补丁（构建链部分缺失）。本项目由本地工程目录整理而来，属于 **C · 仅存档** 档。

## 项目档案

| 项 | 内容 |
|---|---|
| 游戏原名 | SnowBot |
| Steam AppID | 4243940 |
| 引擎 / 运行时 | Unreal Engine 5.3 |
| 汉化 / 修改方式 | 替换 localres 文本并封装 _P.pak + 同路径字体资源（Noto Sans SC） |
| 工程版本 | v1.0 |
| 可复现档位 | **C · 仅存档**（定义见 [可复现分级标准](../../docs/可复现分级标准.md)） |
| 状态 | 已发布 |
| 成品包 | [GitHub Release · snowbot-v1.0](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/snowbot-v1.0) |
| 最后更新 | 2026-12-19 |

## 内容与范围

InOutOfIT 的 UE5.3 免费短篇《SnowBot》（Steam AppID 4243940）的从零汉化：把 231 个条目归并为 117 条唯一文本进行翻译，并补中文字体，最终只新增一个 `_P.pak`（35,562,703 B）。

本仓库收录：

- `translations/翻译对照表.csv`：117 条成品译文（原文件为带 BOM 的 UTF-8，已规范为无 BOM UTF-8）。
- `tools/`：原 `tools/` 的 74 个 `.py` 与 9 个 `.ps1`（共 83 个；文本生成、pak 构建/探测、字体试验、OCR/内存对照等；含已放弃的 `oodle9_*.py` 探索脚本）。
- `docs/原始工程说明.md`。

**不收录**：成品 `SnowBot_zh_P.pak`、字体资源、安装 bat、原始 `Game.locres`/原版游戏文件、任何二进制或玩家包产物（成品仅在 Release 附件）。

## 重建线索与为何为 C 档

- 原 README 记录的路线：有原版 `Game.locres` 时，用 `tools/build_zh.py` 产出中文 locres，再用 `build_pak_v8.py` 封包、`make_zip.py` 打包；脚本中的源/输出路径已脱敏为占位符。
- **关键缺口**：最终发布 pak 内含 3 个条目（英文 locres + `Inter-Regular.ufont` + `Inter-Light.ufont`），其中两个 ufont 被换成 Noto Sans SC（OFL 1.1）；而仓库保留的 `build_pak_v8.py` 只处理英文/俄文两个 locres 条目，最终字体替换与 3 条目封包的完整构建步骤未保存在现存脚本里；同时原版 `Game.locres`、Noto 字体与原版游戏资源也未随库提供。
- 因此本项目定为 **C 档（仅存档）**：保留译表、脚本与踩坑记录，不保证仅靠本仓库重建发布 pak。

## 验证与边界

- 已交付（2026-10-22）；既有玩家包 `SnowBot汉化补丁_v1.0.zip` 为 22,568,216 B，含 pak + 安装/卸载 bat + 使用说明；原 README 记录 pak 仅 3 个条目、路径前缀 `../../../`。
- 原 README 记录的已知残留：制作名单中文偏宽会错位、极少数文本不在这 117 条内、游戏更新后 pak 可能失效；`_P` 结尾文件名与 pak 内部路径规则见原 README；字体替换必须先证明 UFont 有 CJK 字形，改 ufont 索引指向其他字体会导致 `Corrupt pak index`。
- 安装 A 双击包内 `安装汉化.bat`；安装 B 把 `SnowBot_zh_P.pak` 复制到 `...\SnowBot\Content\Paks\`；卸载删除该 pak 即可（只新增文件）。游戏语言页保持默认 English 显示中文，切俄语回到原文。

## 目录约定

- `project.json`：机器可读的项目元数据（版本、档位、Release tag 等）。
- `translations/`：本项目可公开的译文、译表或游戏内脚本/资源文本；每份文件的具体来源与授权范围见 `NOTICE.md`。
- `tools/`：整理进仓库的构建、分析、安装或验证脚本。路径常量已脱敏，运行前请搜索 `__` 占位符并按本机环境替换。
- `docs/原始工程说明.md`：迁移前项目 README 的存档（含当时的交付记录、构建命令、坑与已知限制）；其他 `docs/` 为专题报告。

## 整理与复现说明

- 这只是**工程源整理**，不会随仓库分发游戏本体、原版备份、反编译产物（另有说明除外）、第三方运行时二进制或字体文件。
- 所有占位符与原始命令仅作参考；不同项目对正版游戏文件、原版素材、字体或第三方工具的依赖不同，是否能够完整重建请看上面的「可复现档位」「验证与边界」。
- 档位定义统一见 [可复现分级标准](../../docs/可复现分级标准.md)；谢绝把 B/C 档宣传为“一键从零构建”。
- 详细复现步骤以原工程 README（`docs/原始工程说明.md`）为准，本页的步骤只是索引。

## 许可与版权

- `tools/` 下的自写源代码：[MIT](../../LICENSE)。
- `translations/` 下的自有译文/译表与文档中的自有译文片段，除另有说明外：[CC BY-NC-SA 4.0](../../LICENSE-Translations.md)。
- 游戏原文、官方译文、角色/地名、商标、字体与素材归各自权利人；本仓库的许可**不覆盖**这些内容与第三方组件。详见 [NOTICE.md](NOTICE.md) 与根目录 [版权与许可范围](../../NOTICE.md)。
