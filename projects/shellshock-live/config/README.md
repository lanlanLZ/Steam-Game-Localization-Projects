# 配置说明

本目录只放脱敏后的样例。

- `AutoTranslatorConfig.example.ini`：XUnity.AutoTranslator 5.6.3.1 的配置样例，去除了注释（ExIni 不支持行内注释，注释会被当成值的一部分），清空了所有在线翻译端点、密钥与本地调试地址。关键项：
  - `[Service] Endpoint=` / `FallbackEndpoint=` 留空：**不做在线机翻**，只查本地译表。
  - `[General] Language=zh-CN` / `FromLanguage=en`：两者必须不同，否则插件会禁用翻译。
  - `[Files] Directory=Translation\{Lang}\Text`：相对游戏根目录的译表路径。
  - `[TextFrameworks] EnableTextMeshPro=True`：本作主渲染是 TMP。
  - `[Behaviour] MinDialogueChars=0`：默认值 20 会跳过短 UI 串；`FallbackFontTextMeshPro=arialuni_sdf_u2019` 解决缺字；`EnableSilentMode=True` 不显示加载提示。
  - `[Debug] EnableLog=True`：需要统计覆盖率时开启；平时可设为 False 减少日志。
  - `[Migrations] Enable=False`：禁止插件自动改写配置。

- `BepInEx.cfg` 使用 BepInEx 首次运行生成的默认配置即可；发布构建时只把 `LogLevels = All` 调整为 `Info`，避免写入大量日志（由 `tools/build_release.py` 自动处理）。

注意：不要把个人游戏中的 `BepInEx/config/` 原样复制进来，其中可能包含本机路径、调试端点、第三方 API Key；提交前务必运行 `shared/check_repo.py` 并人工复核。
