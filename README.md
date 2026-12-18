# Steam 游戏汉化工程库

这里公开我（[lanlanLZ](https://github.com/lanlanLZ)）做 Steam 游戏简体中文汉化时留下的**工程源**：译表、脚本、技术文档和校验记录。

- 面向玩家：到 [Releases](https://github.com/lanlanLZ/Steam-Game-Localization-Projects/releases) 下载打包好的补丁。
- 面向同行：看 [仓库规范](docs/仓库规范.md) 和 [贡献指南](docs/贡献指南.md)，欢迎 Issue / PR 指错、补译。
- 本仓库**不包含**游戏本体、游戏原始资源、第三方运行时二进制或字体文件，请支持正版。

## 项目一览

<!-- BEGIN:PROJECTS -->
| 项目 | 简介 | 可复现档位 | 版本 | 状态 |
|---|---|---|---|---|
| [ShellShockLive 简体中文修正 Mod](projects/shellshock-live/README.md) | 官方中文补全 + 机翻纠正：1,191 条译表，运行时替换并带字体兜底 | B · 部分可复现 | v1.0.3 | 已发布 |

> 每个项目的安装方法、更新日志与已知问题见其 README；成品补丁请到 Releases 下载。
<!-- END:PROJECTS -->

档位说明：

| 档位 | 含义 |
|---|---|
| **A · 完整可复现** | 结合正版游戏与公开工具，可按仓库文档从工程源重建发布包 |
| **B · 部分可复现** | 译表、核心脚本与文档齐全；个别中间件、二进制或配置未随仓库分发，重建需补依赖 |
| **C · 仅存档** | 保留译文或说明，不保证可重建 |

## 目录结构

```text
Steam-Game-Localization-Projects/
├─ README.md                 本文件（“项目一览”由脚本自动生成）
├─ index.json                机器可读的项目索引（自动生成）
├─ LICENSE                   代码许可：MIT
├─ LICENSE-Translations.md   译表/译文许可：CC BY-NC-SA 4.0（署名-非商业-相同方式共享）
├─ NOTICE.md                 版权范围与第三方组件说明
├─ docs/                     仓库规范、贡献指南
├─ templates/project/        新项目模板
├─ shared/                   跨项目通用脚本（Python 标准库）
│  ├─ new_project.py         从模板新建一个项目
│  ├─ build_index.py         重新生成 index.json 与下方项目一览
│  └─ check_repo.py          提交前体检（大文件、二进制、敏感路径、译表格式）
└─ projects/
   └─ shellshock-live/       首批样板项目
      ├─ project.json        项目元数据
      ├─ README.md           项目说明（玩法、结构、版本、已知问题）
      ├─ NOTICE.md           本项目第三方组件与许可说明
      ├─ docs/               技术方案、验证记录、重建指南
      ├─ lang/               正式译表 + 校对分片（review/）
      ├─ tools/              该项目的 Python 工具
      └─ config/             脱敏后的参考配置
```

## 常用命令

需要 Python 3.10+（只用标准库，无需 `pip install`）。

```powershell
# 提交前体检
python shared/check_repo.py

# 改了 project.json 或新增项目后，刷新 README 项目一览与 index.json
python shared/build_index.py

# 新建一个待填写的项目骨架
python shared/new_project.py my-game --name "某游戏 简中汉化"
```

## 许可

- **代码 / 脚本**（`shared/`、`projects/*/tools/` 等）：[MIT](LICENSE)。
- **译表与译文**（`projects/*/lang/` 及文档中的译文；另有标注的除外）：[CC BY-NC-SA 4.0](LICENSE-Translations.md)——可免费使用、分享、非商业修改，须署名并注明修改，衍生译文须同许可发布；**禁止商用、倒卖、付费下载/付费墙**。
- 游戏原作文本、名称、商标、素材归各自权利人，本仓库不授予这些权利；详见 [NOTICE.md](NOTICE.md)。

> 补丁是对游戏客户端的本地修改，可能有被反作弊/联网条款限制的风险。每个项目的 README 会写明自己的风险提示，请自行判断后使用。
