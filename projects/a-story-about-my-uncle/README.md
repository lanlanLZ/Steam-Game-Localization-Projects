# A Story About My Uncle 简体中文汉化（ASAMU）

UE3/UDK 第一人称冒险游戏《A Story About My Uncle》的从零简体汉化（包版本 868）。覆盖了 480 句字幕和 335 条界面（其中 324 条中文），自带 GFx 字体。发布包一共 11 个文件：`ASAMU.int`、7 个 `AG-*` 剧情关卡包和 `TheCore`、`Startup.upk`、`Startup_LOC_INT.upk`。

| 项 | 内容 |
|---|---|
| 游戏 | A Story About My Uncle（Steam AppID 278360） |
| 引擎 | Unreal Engine 3 / UDK（包版本 868） |
| 修改方式 | UPK 关卡字幕就地替换 + GFx/Config 本地化文件 |
| 当前版本 | v1.3.1 |
| 可复现档位 | **B · 部分可复现**（[分级标准](../../docs/可复现分级标准.md)） |
| 成品包 | [GitHub Release · a-story-about-my-uncle-v1.3.1](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/a-story-about-my-uncle-v1.3.1) |

## 收录了什么

- `tools/`：原 `02_构建/` 下的 112 个脚本（106 个 `.py` 加 6 个 `.ps1`，含 `探针归档/`；已排除 `__pycache__` 和 `.pyc`），比如 `build_release_v131.py`、`make_release_zip.py`、`build_font.py`、`gfx_header.py`、`gfx_wrap.py`、`ttf_raster.py`、`audit_release_ptrs.py`。
- `translations/`：`subs_zh.json`（480 句字幕）和 `ui_zh_all.json`（335 条界面）。
- `docs/原始工程说明.md`。

未收录：`01_原版备份/_backup_INT/`、`work/` 里的 TTF/GFx 字体、8 个 `maps_v3/*.upk` 和构建产物、`work/strings_en.json` 等原文和中间件、第三方 uModel 参考源码、原始 `CookedPC` 资源以及任何成品二进制。

## 重建线索

- 入口是 `tools/build_release_v131.py`，它负责换入 8 个零位移关卡包，再配合 `work/` 里的字体和 GFx 资源生成发布目录；`tools/make_release_zip.py` 重新生成 `manifest.json` 并打 zip；字体由 `build_font.py` 等脚本生成。细节可以看原 README 和 `build_release_v131.py` 里的注释。
- 如需完整重建，需要正版 Steam 版（AppID 278360，构建 5188）的 `CookedPC` 原文件、`01_原版备份` 里的 `.int` 原件、字体 TTF/GFx，以及 `work/maps_v3/` 的 8 个 upk。这些都不在仓库里，所以无法只靠仓库生成发布包，只能算 B 档。脚本路径已经脱敏为占位符。

## 验证与边界

- 已交付 v1.3.1。玩家包 `ASAMU_简体中文完整汉化_v1.3.1.zip` 为 65,995,894 字节；`manifest.json` 列了 11 个文件、`total_size 71,571,674` 字节和逐文件 MD5。
- 原 README 记录了一个容易忽略的问题：字幕不在 `Localization/*.int`，而在关卡包的 `SoundNodeWave.Subtitles/LocalizedSubtitles` 里。v1.3 换关卡后加载出问题的根因是对象整体前移；v1.3.1 全部改成零位移，对象位置和大小与原版逐字节一致。
- 480 句字幕来自原来的 502 条去重；335 条界面里 324 条是中文。其余 13 条是有意保留英文，标题 logo 也还是英文。制作名单只在结局滚动时出现，主菜单没有入口。
- 安装和卸载：包里的 `INSTALL.bat` 会按 `manifest.json` 校验，旧文件备份到 `_ASAMU_CN_backup`；`UNINSTALL.bat` 负责还原。不改 exe 和存档。

## 目录与许可

`project.json` 是元数据，`translations/` 是自译 JSON，`tools/` 是自写脚本，`docs/` 里是工程说明。脚本用 [MIT](../../LICENSE)，自有译文用 [CC BY-NC-SA 4.0](../../LICENSE-Translations.md)；游戏原文、素材和第三方内容不包含在本仓库授权范围内，见 [NOTICE.md](NOTICE.md)。
