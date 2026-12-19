# 35MM 简体中文移植（NS 官中 → Steam PC）

把 Nintendo Switch 版《35MM》的官方繁体中文文本、UI 和报纸页搬到 Steam PC 1.6 上的补丁工程。正文是 `TextAsset` 就地替换，不重新打包（`sharedassets1` 没法重建）；`Assembly-UnityScript.dll` 也改了，用来修正门禁信的字号和行距；菜单 41 个标签以及报纸、文章页是整页重绘的。

| 项 | 内容 |
|---|---|
| 游戏 | 35MM（Steam AppID 466500） |
| 引擎 | Unity 4.6.5f1 |
| 修改方式 | TextAsset / DLL 就地替换 + 贴图文字重绘 |
| 当前版本 | v1.2 |
| 可复现档位 | **B · 部分可复现**（[分级标准](../../docs/可复现分级标准.md)） |
| 成品包 | [GitHub Release · 35mm-v1.2](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases/tag/35mm-v1.2) |

## 收录了什么

- `tools/`：81 个自写 Python 脚本，覆盖分析、解包、文本对齐、贴图重绘、字体子集、打补丁、验证和发布，入口是 `build_release.py`。
- `translations/README.md`：说明译文散落在哪些脚本里，以及官方繁中文本为什么不单独分发。
- `docs/原始工程说明.md`：原工程的 README，里面有五条结论和 v1.1 / v1.2 的修改记录。

未收录：`01_原版备份/`（678 MB）、`02_构建产物/`（汉化后的 10 个游戏文件）、`03_素材与数据/`（NS 文本、字体、贴图素材）、原版字体和任何游戏二进制、成品 zip。

## 重建线索

- 脚本里原有的本机路径已经脱敏成占位符。发布打包看 `tools/build_release.py`，中间步骤可以按 `patch_assets.py`、`patch_dll.py`、`menu_atlas_cn2.py`、`patch_sa1_font.py`、`patch_sa1_news.py`、`verify_patch.py` 的顺序找。
- 如需完整重建，需要自行准备正版 Steam 版的 `35MM_Data/` 原文件（尤其是 `sharedassets1.assets`、`sharedassets1.assets.resS`、`resources.assets`、`Assembly-UnityScript.dll` 等），还有从 NS 版提取的素材、字体和本地 `03_素材与数据/`。这些均未随仓库提供，所以这里只适合参考流程，无法只靠仓库生成补丁。

## 验证与边界

- 交付的是 v1.2（2026-11-13），Release 附件 `35MM_NS_CN_Patch_v1.2.zip`（2,532,040 字节）；逐文件的 `orig_md5`、`patched_md5`、`patched_size` 在原发布包的 `manifest.json` 里。
- 正文的官方繁中覆盖率是 94.5%，其余补译。原记录里仍是英文的部分：部分关卡的「指示页副本」和 `level16` 制作名单。
- v1.1 修了 Dima 门禁信页被放大、压住运行时代码的问题；v1.2 固定了随机种子，让重建的贴图和文件校验保持稳定，内容与 v1.1 相同。
- 游戏内语言要保持在「英文」槽位。Steam 更新或验证文件完整性会把文件还原，需要重新安装一遍。

## 目录与许可

`project.json` 是元数据，`translations/` 里是可公开的译文说明，`tools/` 是自写脚本，`docs/` 是工程说明。脚本用 [MIT](../../LICENSE)，自有译文用 [CC BY-NC-SA 4.0](../../LICENSE-Translations.md)。NS 官方繁中、游戏素材和第三方内容不包含在本仓库的授权范围内，具体见 [NOTICE.md](NOTICE.md)。
