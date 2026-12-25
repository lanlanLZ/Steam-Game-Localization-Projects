# Warhammer: End Times – Vermintide 1 简体中文汉化工程（VCNText）

Stingray 引擎动作游戏《Warhammer: End Times – Vermintide》（Steam AppID 235540；原工程没有记录，2026-12-25 按 Steam 商店页面补录）的从零简体汉化。按原记录，做了 15,277 条本地化文本的全量替换，并把位图字体图集从 512×5760 纵向扩到 512×8192，容纳 3,133 个字形。注入走两条路：Lua 文本 mod 和 D3D11 代理 DLL。当时已经交付，也已经过实机验收（2026-10-30）；但原工作区的 `01_发布包/` 里没有 VT1 的发布目录，成品只曾存在于本地 `_build/`，所以这里不提供 Release。

| 项 | 内容 |
|---|---|
| 引擎 / 运行时 | Stingray |
| 修改方式 | Lua 文本 mod + D3D11 代理 DLL 位图字体图集扩容（源码存档） |
| 当前版本 | v1.1.0 |
| 可复现档位 | **C · 仅存档**（[分级标准](../../docs/可复现分级标准.md)） |
| 成品包 | 暂不提供 |

## 收录了什么

- `tools/`：249 个脚本（242 个 `.py`、5 个 `.lua`、2 个 `.ps1`），覆盖语料构建、图集、字体探针、打包和安装，比如 `build_vt1_zh.py`、`build_text_mod.py`、`package_text_mod.py`、`build_glyph_lib.py`、`build_payload.py`、`probe_tool.py`、`tcc_build.py`。
- `tools/payload/`：原 `payload/` 里的 16 个 C/头文件（主方案 `vcn_cnfont.c`，探针和垫片 `vcn_cn.c`、`vcn_font.c`、`vcn_proxy.c`、`vcn_iat.c`、`vcn_scan.c`、`win32_min.h` 等），以及 `_build/vcn_cnfont_exp2.c`（对应最终 DLL 的源码，`CN_ATLAS_H 8192`）。
- `docs/原始工程说明.md`。
- `translations/` 下只有 `README.md`，说明为什么不收录译文和语料。

未收录：`_build/` 下的 `VCNText.mod`（880,700 字节）、`vt1full.lua`、`glyphs.bin`、`d3d11_multifont_8192.dll`、`corpus/` 里的四张主表和各参考/草稿 CSV、lore/glossary，以及任何字体、游戏 bundle、游戏资源和成品 zip。所以定为 C 档，也没有 Release。

## 重建线索和边界

- 原 README 记下的构建顺序是：`python tools/build_vt1_zh.py`（语料骨架）→ `tools/build_text_mod.py` → `tools/package_text_mod.py` → `tools/build_glyph_lib.py` → `tools/build_payload.py`。DLL 是用 Cheat Engine 7.5 自带的 `tcc64-32.dll` 编出 PE32 的（`-nostdlib`），再用 `build_payload.py` 修正 stdcall 导出修饰。
- 如需完整重建，需要游戏的 bundle 和原始文本、语料 CSV（均未随仓库提供）、Noto Sans SC 字体、TCC/CE 工具链和正版游戏文件。没有这些输入，就无法从仓库重做补丁。脚本里的 `__PROJECT_ROOT__`、`__STEAM_LIBRARY__`、`__WORKSPACE__` 等占位符需按自己的环境替换；原来的路径常量来自旧版工作区目录，已经脱敏，直接运行会找不到文件。
- 原 README 还保留了当时的安装方法（只用于理解成品结构）：字体 DLL 改名 `d3d11.dll`，和 `glyphs.bin` 一起放进 `<游戏>\binaries\`；`.mod` 放进 `<游戏>\Mod\mods`。`tools/probe_tool.py install|remove|status|report` 和 `tools/build_mod.py <name> <patch> --install` 会向本地游戏目录写入文件。

## 验证与边界（原工程记录）

- 原工程交付版本 VCNText `1.1.0`（`config.json` 声明），`_build/VCNText.mod` 为 880,700 字节；`vt1full.lua` 为 2,034,757 字节，头注释 15,277 条（13,870 来自语料，1,407 来自探针增量）；`glyphs.bin` 为 3,220,736 字节 = 12 + 3,133 × (4 + 32×32)，magic 是 `VCNG`，cell 32；最终 DLL 对应 `vcn_cnfont_exp2.c`，`CN_ATLAS_H 8192`。这些成品都不在仓库里。
- 关键技术结论：图集只能向下长高（宽度保持 512，Font 对象的宽高浮点值要同步）；512×5760 装不下 3,113 个字，需要扩展到 8192 高；静态 UI 顶点缓冲会缓存字形记录，64 个暂存码位不能复用；文本侧的 `lookup()` 配归一化索引（`KEY_FIX` 修难度名，`TEXT_NORM` 去尾空格、折叠空白），`draw_text` / `Gui.text` 里 arial、chat 的 CJK 改画 `materials/fonts/gw_body_32`。
- 原 README 还记录了成本：前五轮花了约 25 小时，其中至少 8 小时耗在“改了没反应”上，原因是没有先验证字段、偏移和缓存。原目录本来没有文档和截图，这些事实是从代码注释、CSV、`glyphs.bin` 头和大总结里整理出来的。

## 目录与许可

`project.json` 是元数据，`translations/` 只有一份不公开语料的说明，`tools/` 是脚本和 C 源码，`docs/` 是原始工程说明。脚本和自写 C 源码用 [MIT](../../LICENSE)；游戏原文、旧草案语料、字体和成品不在仓库里，也不包含在本仓库授权范围内，见 [NOTICE.md](NOTICE.md)。
