# Warhammer: End Times – Vermintide 1 简体中文汉化工程（VCNText）

> Stingray 文本 mod + D3D11 字体图集：仅代码/流程源码存档。本项目由本地工程目录整理而来，属于 **C · 仅存档** 档。

## 项目档案

| 项 | 内容 |
|---|---|
| 游戏原名 | Warhammer: End Times – Vermintide |
| Steam AppID | 原工程未记录 |
| 引擎 / 运行时 | Stingray |
| 汉化 / 修改方式 | Lua 文本 mod + D3D11 代理 DLL 位图字体图集扩容（源码存档） |
| 工程版本 | v1.1.0 |
| 可复现档位 | **C · 仅存档**（定义见 [可复现分级标准](../../docs/可复现分级标准.md)） |
| 状态 | 已发布 |
| 成品包 | 暂不提供（原因见下） |
| 最后更新 | 2026-12-19 |

## 内容与范围

Stingray 引擎动作游戏《Warhammer: End Times – Vermintide》（Steam 游戏）的从零简体汉化工程：原记录完成 15,277 条本地化文本全量替换，配 3,133 字形的位图字体图集纵向扩容（512×8192），通过 Lua 文本 mod 与 D3D11 代理 DLL 两条链路注入；状态为已交付（用户实机验收，2026-10-30）。原工程所在工作区的 `01_发布包/` 没有 VT1 的发布目录，成品仅曾存在于本地 `_build/`。

本仓库收录：

- `tools/`：249 个脚本（242 `.py` / 5 `.lua` / 2 `.ps1`）：语料构建、图集、字体探针、打包、安装（`build_vt1_zh.py`、`build_text_mod.py`、`package_text_mod.py`、`build_glyph_lib.py`、`build_payload.py`、`probe_tool.py`、`tcc_build.py` 等）。
- `tools/payload/`：原 `payload/` 的 16 个 C/头文件（主方案 `vcn_cnfont.c`、探针/垫片 `vcn_cn.c`、`vcn_font.c`、`vcn_proxy.c`、`vcn_iat.c`、`vcn_scan.c`、`win32_min.h` 等）以及 `_build/vcn_cnfont_exp2.c`（对应最终 DLL 的源码，`CN_ATLAS_H 8192`）。
- `docs/原始工程说明.md`。
- `translations/` 下只有 `README.md`，说明为何不收录译文与语料。

**不收录**：`_build/` 下成品（`VCNText.mod` 880,700 B、`vt1full.lua`、`glyphs.bin`、`d3d11_multifont_8192.dll`、`corpus/` 四张主表及各参考/草稿 CSV、lore/glossary）、任何字体/游戏 bundle/游戏资源、成品 zip 或发行包。因此为 **C 档（仅存档）**，且无 Release。

## 重建线索与边界

- 原 README 记录的构建入口：`python tools/build_vt1_zh.py`（语料骨架）→ `tools/build_text_mod.py` → `tools/package_text_mod.py` → `tools/build_glyph_lib.py` → `tools/build_payload.py`（DLL 由 Cheat Engine 7.5 自带 `tcc64-32.dll` 产出 PE32，`-nostdlib`，再用 `build_payload.py` 修正 stdcall 导出修饰）。
- 完整重建需要游戏 bundle/原始文本、语料 CSV（未随库）、Noto Sans SC 字体、TCC/CE 工具链与游戏正版文件；**不具备这些输入就无法从本仓库重做补丁**。脚本中 `__PROJECT_ROOT__` / `__STEAM_LIBRARY__` / `__WORKSPACE__` 等占位符需按环境替换；原始脚本路径常量迁移自旧版工作区目录（已脱敏），直接运行会找不到文件。
- 原 README 记录的安装方法（仅供理解成品结构）：字体 DLL 改名 `d3d11.dll` 与 `glyphs.bin` 放 `<游戏>\binaries\`；`.mod` 放 `<游戏>\Mod\mods`；`tools/probe_tool.py install|remove|status|report`、`tools/build_mod.py <name> <patch> --install` 会拷贝到本地游戏目录。

## 验证与边界（原工程记录）

- 原工程记录交付版本 VCNText `1.1.0`（`config.json` 声明），`_build/VCNText.mod` 880,700 B；`vt1full.lua` 2,034,757 B，头注释 15,277 条（13,870 来自语料 + 1,407 来自探针增量）；`glyphs.bin` 3,220,736 B = 12 + 3,133 × (4 + 32×32)，magic `VCNG`、cell 32；DLL 对应源码 `vcn_cnfont_exp2.c`，`CN_ATLAS_H 8192`。这些成品均不在仓库。
- 关键技术结论：图集只能向下长高（宽度保持 512，Font 对象宽高浮点同步），512×5760 装不下 3,113 字需扩到 8192 高；静态 UI 顶点缓冲会缓存字形记录，64 个暂存码位不能复用；文本侧 hook `lookup()` + 归一化索引（`KEY_FIX` 修难度名、`TEXT_NORM` 去尾空格/折叠空白），`draw_text`/`Gui.text` 中 arial/chat 的 CJK 改画 `materials/fonts/gw_body_32`。
- 原 README 记录成本：前五轮约 25 h，其中 ≥8 h 花在“改了没反应”（未先验证字段/偏移/缓存）；并说明该项目原目录本来没有文档、无截图，事实来自代码注释、CSV、`glyphs.bin` 头与大总结。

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
