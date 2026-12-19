# SnowBot 简体中文汉化

InOutOfIT 的 UE5.3 免费短篇《SnowBot》（Steam AppID 4243940）的从零汉化。把 231 个条目归并成 117 条唯一文本翻译，再补上中文字体，最终只新增一个 `_P.pak`（35,562,703 字节）。仓库里保留了译表和大部分脚本，但最后更换字体、封装成 3 条目 pak 的步骤没有保存下来，所以只能定为 C 档。

| 项 | 内容 |
|---|---|
| 引擎 | Unreal Engine 5.3 |
| 修改方式 | 替换 locres 文本并封装 `_P.pak` + 同路径字体资源（Noto Sans SC） |
| 当前版本 | v1.0 |
| 可复现档位 | **C · 仅存档**（[分级标准](../../docs/可复现分级标准.md)） |
| 成品包 | [GitHub Release · snowbot-v1.0](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/snowbot-v1.0) |

## 收录了什么

- `translations/翻译对照表.csv`：117 条成品译文。原文件是带 BOM 的 UTF-8，这里规范成了无 BOM。
- `tools/`：原来的 74 个 `.py` 和 9 个 `.ps1`，共 83 个（文本生成、pak 构建/探测、字体试验、OCR/内存对照等；里面也有已经放弃的 `oodle9_*.py` 探索脚本）。
- `docs/原始工程说明.md`。

未收录：成品 `SnowBot_zh_P.pak`、字体资源、安装 bat、原始 `Game.locres` 和原版游戏文件、任何二进制或玩家包产物。成品只在 Release 附件里。

## 怎么装、怎么卸

- 包内提供两种安装方式：双击包里的 `安装汉化.bat`，或者把 `SnowBot_zh_P.pak` 复制到 `...\SnowBot\Content\Paks\`。卸载只需删除这个 pak，因为只新增了这一个文件。
- 游戏语言页保持默认的 English 即会显示中文；切换到俄语会恢复原文。

## 重建线索：为什么是 C 档

- 原 README 的路线：手上有原版 `Game.locres` 时，用 `tools/build_zh.py` 生成中文 locres，再用 `build_pak_v8.py` 封装、`make_zip.py` 打包。脚本里的源路径和输出路径已经脱敏为占位符。
- 关键缺口在最后一步：最终发布的 pak 里有 3 个条目（英文 locres、`Inter-Regular.ufont`、`Inter-Light.ufont`），两个 ufont 被换成了 Noto Sans SC（OFL 1.1）。但仓库里留下的 `build_pak_v8.py` 只处理英文、俄文两个 locres 条目，最后更换字体、封装 3 个条目的完整步骤没有保存在现存脚本里。再加上原版 `Game.locres`、Noto 字体和原版游戏资源均未提供，这里只能保留译表、脚本和问题记录，不保证只靠仓库就能重建 pak。

## 验证与边界

- 已交付（2026-10-22）。既有玩家包 `SnowBot汉化补丁_v1.0.zip` 为 22,568,216 字节，里面有 pak、安装/卸载 bat 和使用说明。原 README 记录 pak 只有 3 个条目，路径前缀是 `../../../`。
- 原 README 记录的已知残留：制作名单的中文偏宽会错位，极少数文本不在这 117 条里，游戏更新后 pak 可能失效；`_P` 结尾的文件名和 pak 内部路径规则见原 README。更换字体前必须先确认 UFont 自身带 CJK 字形，直接把 ufont 索引指向别的字体会出现 `Corrupt pak index`。

## 目录与许可

`project.json` 是元数据，`translations/` 是成品译表，`tools/` 是原工程脚本，`docs/` 是原始工程说明。脚本用 [MIT](../../LICENSE)，自有译文用 [CC BY-NC-SA 4.0](../../LICENSE-Translations.md)；游戏原文、Noto 字体和第三方内容不包含在本仓库授权范围内，见 [NOTICE.md](NOTICE.md)。
