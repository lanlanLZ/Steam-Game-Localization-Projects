# 译表说明（ShellShockLive 简中精修 v1.0.3）

本目录顶层 `.txt` 是 **5 张正式译表**，由 `tools/build_release.py` 原样打入发布包，放到游戏的 `BepInEx/Translation/zh-CN/Text/` 下，由 XUnity.AutoTranslator 读取。

## 格式

- UTF-8（无 BOM）、LF 换行；每行 `key=value`，按第一个 `=` 分割。
- 空行会被忽略；不支持行尾注释；key 不允许重复，value 不允许为空（`shared/check_repo.py` 会校验）。
- value 里的 `\n` 表示换行；含换行的原文在 `zh_fix.txt` 里以 `\n` 转义成单行存储。
- `zh_gap.txt` 含动态正则条目；源串为 XUnity 可识别的正则格式，改动时先在游戏内实测。

## 五张表的分工与优先级

| 文件 | 条数 | 作用 | 生成方式 |
|---|---:|---|---|
| `zh_ui.txt` | 566 | 界面框架补译（菜单/大厅/设置/商店等） | 人工/AI 审校后定稿（见 `review/ui-review` 分片） |
| `zh_names.txt` | 402 | 游戏自带名称覆盖（武器/地图/狗牌/主题/音乐） | `tools/merge_names.py` 从 `review/name-review/g1..g8` 合并 + `final-overrides.tsv` 定稿修订 |
| `zh_gap.txt` | 141 | 100% 空白条目的补译 + 动态串正则（如 `LEVEL N`） | 采集后审校定稿 |
| `zh_fix.txt` | 46 | 官中机翻纠正（中文→更好中文） | `tools/merge_fixes.py` 从 `review/official-fix` 合并 + `final-overrides.tsv` 定稿修订 |
| `zh_alias.txt` | 36 | 全大写别名（如 `TASER`→泰瑟枪） | 定稿 |

- 同一 key 不应跨表重复；修正时先判断它属于哪类：英文界面补译进 `zh_ui`，游戏自带名称进 `zh_names`，官中已有中文但质量差进 `zh_fix`，纯大写短别名进 `zh_alias`。
- XUnity 的实际替换优先级由插件决定；本项目约定的维护顺序是 `zh_ui → zh_names → zh_gap → zh_fix → zh_alias`，新增条目前先 grep 全目录确认没有同 key。

## review/ 目录

- `review/official-fix/`：6 组官中审校分片（`chunk_N.tsv` 原文/待审，`chunk_N_fixed.tsv` 返回结果）。`merge_fixes.py` 会校验每条 fixed 的原文与原始分片一致，只保留有改动的条目。
- `review/name-review/`：8 组名称翻译（`gN.txt` 原文列表，`gN_zh.tsv` 译文）；`merge_names.py` 校验行数、原文一一对应且译文非空。
- `review/ui-review/`：6 组界面补译分片（`ui_chunk_N.txt` / `_zh.tsv`）与汇总 `_all.txt`，供追溯；最终合稿即 `zh_ui.txt`。
- `review/official-fix/final-overrides.tsv` 与 `review/name-review/final-overrides.tsv`：**定稿修订表**（`key<TAB>value`，`#` 开头为注释）。原始分片保留审校当时的中间结果，后续在 v1.0.1–v1.0.3 做过的术语统一、对齐游戏内官中等改动记录在这里：`zh_fix` 有 3 条（2 条删除、1 条改写），`zh_names` 有 36 条改写。合并脚本先合并分片、再套用对应定稿修订表，因此与正式表逐字节一致；要改译文请在对应分片上改并同步定稿表，或直接更新定稿表里的最终值。

这些是公开的审校记录，方便复核译法，也方便贡献者只改动相关分片后重新合并。

## 一致性校验

```powershell
# 在项目根（Steam-Game-Localization-Projects）执行
python projects/shellshock-live/tools/merge_fixes.py --check
python projects/shellshock-live/tools/merge_names.py --check
python shared/check_repo.py
```

`--check` 不会改文件，只比较脚本重新生成的内容与当前 `zh_*.txt` 是否一致；要应用改动去掉 `--check`（或使用 `--help` 查看自定义路径参数）。

## 术语口径

item=物品、round=回合、clan=公会、Gears=齿轮、XP=经验、rarity=普通/优秀/稀有/史诗/传说；Mega→究极、Double/Dual→双连。

## 许可

译表与译文采用 CC BY-NC-SA 4.0（见仓库根 `LICENSE-Translations.md`）：可免费使用、分享与非商业修改，须署名、注明是否修改，衍生译文须同许可发布，禁止商用/倒卖/付费下载。原游戏文本权利归原权利人。
