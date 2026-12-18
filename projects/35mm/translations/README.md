# translations 说明

> 本项目**不单独提供**官方繁体中文文本转储。

- 正文中文主要来自 Nintendo Switch 版《35MM》的官方繁体中文（原工程记录覆盖率 94.5%，其余由作者补译），权利归原作者/发行方，不能由本仓库再许可。
- 自写的 UI 标签、报纸/文章页排版与补译逻辑位于 `../tools/`（如 `build_release.py`、`build_bilingual*.py`、`menu_atlas_cn*.py`、`patch_sa1_news.py` 等）；这些脚本中的自写中文按根目录 [LICENSE-Translations.md](../../../LICENSE-Translations.md) 授权，但官方繁中、游戏原文与 NS 字体不在授权范围。
- 因此本项目不设 `lang/*.txt` 或独立译文 JSON；项目定为 B 档（部分可复现），重建需原版游戏文件与本地素材。
