# 工具说明（ShellShockLive 简中精修）

全部为 Python 3.10+ 单文件脚本，**只用标准库**，无需 `pip install`。所有路径均通过参数传入（或在脚本所在项目内解析），不含本机绝对路径。以下命令均假设当前目录是仓库根 `Steam-Game-Localization-Projects/`。

## 1. 发布与安装

| 脚本 | 用途 | 依赖 / 输入 | 输出 |
|---|---|---|---|
| `tools/build_release.py` | 从**已部署好第三方运行时**的游戏目录（或同结构叠加层）抽取 Mod 文件、清洗配置、写入仓库 `lang/` 的 5 张正式表，构建中间 zip | 正版游戏副本 + BepInEx 6 IL2CPP be.793 + XUnity 5.6.3.1 + `arialuni_sdf_u2019` + 已生成的配置（见 [`docs/重建指南.md`](../docs/重建指南.md)） | `build/ShellShockLive-zhCN-Mod-v<版本>.zip`（不出现在仓库） |
| `tools/build_jsgme.py` | 将中间 zip 重组为玩家使用的 JSGME 包（`MODS/ShellShockLive 简中精修/` + 包内说明 + 卸载清理 bat；可选内置 JSGME.exe） | 中间 zip；`--jsgme-exe` 指向自行取得的 JSGME.exe | `dist/ShellShockLive-zhCN-Mod-v<版本>-JSGME.zip`（已 gitignore） |
| `tools/install_mod.py` | 把**中间 zip** 安装到游戏目录；只新增，写入前做冲突检查，已有且不同的文件拒绝覆盖 | 中间 zip；目标目录须有 `ShellShockLive.exe` | 运行后按提示启动游戏；`--appid` 仅供非 Steam 副本 |
| `tools/uninstall_mod.py` | 清理 Mod 新增的文件/目录；默认只预览，`--yes` 才删除 | 目标游戏目录 | 打印将删项；若目录中有其他 BepInEx Mod，请勿使用 |

### 常用命令

```powershell
# 第一步：准备已部署运行时的游戏目录（见 docs/重建指南.md），然后打中间包
python projects/shellshock-live/tools/build_release.py --source "X:/Steam/steamapps/common/ShellShock Live" --version 1.0.3

# 第二步：重组 JSGME 发布包（JSGME.exe 需自行从其官方渠道取得）
python projects/shellshock-live/tools/build_jsgme.py --input projects/shellshock-live/build/ShellShockLive-zhCN-Mod-v1.0.3.zip --version 1.0.3 --jsgme-exe "X:/path/to/JSGME.exe"

# 可选：装进测试副本并预览卸载
python projects/shellshock-live/tools/install_mod.py projects/shellshock-live/build/ShellShockLive-zhCN-Mod-v1.0.3.zip --target "X:/path/to/ShellShockLive-test-copy"
python projects/shellshock-live/tools/uninstall_mod.py "X:/path/to/ShellShockLive-test-copy"
```

> 默认输出目录：`build_release.py` 用项目下 `build/`（可 `--out-dir` 改）；`build_jsgme.py` 默认写项目下 `dist/`（可 `--output` 改）。两者都被 `.gitignore` 忽略，**不要提交 zip**，成品请作为 Release 附件发布。

### build_release.py 的主要操作

1. 从 `--source` 复制根目录文件：`winhttp.dll`、`doorstop_config.ini`、`.doorstop_version`、`changelog.txt`、`arialuni_sdf_u2019`（存在时才复制；`steam_appid.txt` 不复制）。
2. 复制 `dotnet/`（自包含 CoreCLR，必需）与 `BepInEx/` 下的 `core/`、`plugins/`；跳过 `patchers/`、`interop/`、`cache/`、`LogOutput.log` 等不需要或运行期现场生成物。
3. 复制 `BepInEx/config/BepInEx.cfg` 与 `AutoTranslatorConfig.ini` 并**清洗**：`LogLevels` 改为 `Info`；清空所有翻译端点、本地 URL 与 API 凭据；关闭在线机翻（`Endpoint=` 留空）；固定 `EnableSilentMode=True`、`ReloadTranslationsOnFileChange=True`、`MaxCharactersPerTranslation=2000` 等发布设置。
4. 译表**只从仓库 `lang/`** 复制 5 张正式表（`zh_ui.txt`、`zh_gap.txt`、`zh_fix.txt`、`zh_names.txt`、`zh_alias.txt`），保证发布包与 git 版本一致。
5. 删除非必需件（ResourceRedirector 目录、XUnity 的 README）；生成 GBK + CRLF 的 `卸载.bat`（不自动删除 `steam_appid.txt`，多 Mod 共存时请先备份 `BepInEx/` 和 `dotnet/`）；`--readme` 指定文件不存在会直接报错，存在时复制为 `使用说明.txt`。
6. 压缩为 zip（顶层目录 `ShellShockLive_zhCN_Mod_v<版本>/`），打印大小与 SHA-256，默认清理 staging。

### build_jsgme.py 的主要操作

- 输入必须是 `build_release.py` 生成的中间 zip（顶层唯一目录且含 `winhttp.dll`）。
- 把顶层下除 `使用说明.txt`、`卸载.bat` 外的全部文件放入 `MODS/ShellShockLive 简中精修/`（保持游戏根目录相对结构）。
- 在 zip 根写 `JSGME使用说明.txt` 与 `卸载与清理.bat`（GBK、CRLF；cmd 对 LF 的 `if`/`for` 块解析会出错，必须 CRLF）。
- 传入 `--jsgme-exe` 时才放入 `JSGME.exe`；否则包内说明会提示玩家自行获取，并打印警告。JSGME.exe 属第三方免费软件，不纳入 git 仓库。

## 2. 译表重建与校验

| 脚本 | 用途 | 用法 |
|---|---|---|
| `tools/merge_fixes.py` | 从 `lang/review/official-fix/chunk_*.tsv`（原始分片）+ `chunk_*_fixed.tsv` + `final-overrides.tsv` 重建 `lang/zh_fix.txt`；校验原文一致，只收有改动的条目，`\n` 转义成单行，再应用定稿表（空值表示删除） | `python projects/shellshock-live/tools/merge_fixes.py --check`（只校验）；去掉 `--check` 覆盖写入 |
| `tools/merge_names.py` | 从 `lang/review/name-review/g1..g8.txt` + `gN_zh.tsv` + `final-overrides.tsv` 重建 `lang/zh_names.txt`；校验 8 组行数、原文逐行、译文非空，再应用定稿表覆盖最终译文 | `python projects/shellshock-live/tools/merge_names.py --check`；去掉 `--check` 覆盖写入 |
| `tools/coverage_report.py` | 读一次游戏会话的 `BepInEx/LogOutput.log`（需日志里含 XUnity `Completed: '...' => '...'` / `Regex lookup:` 行）统计已翻译/未翻译、疑似未译 UI、各正式译表命中数 | `python projects/shellshock-live/tools/coverage_report.py --log "X:/.../BepInEx/LogOutput.log" [--lang-dir lang] [--out report.txt]` |

两个 `merge_*.py` 的默认输入/输出都在项目目录内；加 `--review-dir` / `--out` 可指向别处（改动分片后先 `--check` 看差异，再写入）。原始分片保留的是审校阶段中间结果，v1.0.1–v1.0.3 的定稿修订放在各自目录的 `final-overrides.tsv`（`key<TAB>最终译文`，空译文表示删除该条），这样不需要篡改原始审校记录也能让重建结果与正式表完全一致。`zh_ui.txt`、`zh_gap.txt`、`zh_alias.txt` 目前为审校定稿表，没有自动合并脚本。

## 3. 勘察探针

| 脚本 | 用途 | 用法 |
|---|---|---|
| `tools/meta_parse.py` | 只读解析 Unity IL2CPP `global-metadata.dat` v31：打印类型/方法/字段数、字符串字面量总数与含 CJK 条数，按正则搜索类型并列出字段/方法名 | `python projects/shellshock-live/tools/meta_parse.py "X:/.../ShellShockLive_Data/il2cpp_data/Metadata/global-metadata.dat" "^Localiz"` |

- 读的是你本机正版游戏里的 metadata 文件，**不要**把该文件或提取出的文本放进仓库。
- 仅适用于 v31；游戏更新后 magic/布局可能不同。`meta_parse.py` 不修改任何文件。

## 4. 未包含的调试脚本

早期采集阶段使用过本地假翻译端点（`Endpoint=CustomTranslate` 指向 localhost）与看门狗脚本，只用于临时采集屏幕上出现的英文，不属于发布/复现链路；为缩小公开攻击面并避免误导，不随本仓库提供。需要复现译文时直接使用 `lang/` 中的定稿表。

## 5. 自检建议

修改脚本或译表后，在仓库根目录执行：

```powershell
python shared/build_index.py --check
python shared/check_repo.py
python projects/shellshock-live/tools/merge_fixes.py --check
python projects/shellshock-live/tools/merge_names.py --check
```
