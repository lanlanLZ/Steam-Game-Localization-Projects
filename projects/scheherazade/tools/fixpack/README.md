# 1931 Scheherazade —— 修复整合包用到的分析工具

2026-11-21 制作 `01_发布包/Scheherazade/Scheherazade_FixPack_v1.0` 时编写的离线脚本。全部只读、不联网、不修改游戏文件，
需要 Python 3（系统自带的 bundled python 即可）；`test_zz_fix.py` 用纯 CPython 运行，不依赖游戏。

| 脚本 | 作用 |
| --- | --- |
| `rpyc_dis.py` | 把单个 Ren'Py 6.x `.rpyc` 反编译成伪源码。`python rpyc_dis.py in.rpyc out.txt` |
| `dis_all.py` | 批量反编译 `game/*.rpyc` → `dis_all/*.rpy.txt`（全量语料，用于检索判定逻辑） |
| `diff_rpyc.py` | 原版 rpyc 与补丁版 rpyc 的字符串/常量 diff（验证社区补丁实际修改了什么） |
| `ach_map.py` | 汇总 `steam.rpyc` 注册的成就 vs 全库 `SetAchievement` 调用，列出未注册/未触发清单 |
| `rpa_probe.py` | 只读解析 `data.rpa`（RPA-3.0）索引，统计资源尺寸（确认素材上限 1920x1200） |
| `ctx.py` | 打印每个匹配行所属的 label，避免把支线中同名变量当作主线 |
| `persist_dump.py` | 解出 Ren'Py `persistent`（显示/语言偏好），排查"为什么还全屏/还是英文" |
| `test_zz_fix.py` | 离线模拟 `zz_fix.rpy` 的统计名别名、Driven 标记守卫、Ahmose 结算放宽 |

`notes/` 中是这些脚本运行产生的证据，撰写文档时曾引用：

- `ach_map.txt` —— 91 个成就全景（注册名 / 触发点 / 缺失）
- `diff_report.txt` —— 三个社区补丁逐项差异（技能初值 50、灵感 50、7 处 ACH_ 前缀）
- `falselabels.txt` —— 50 个会把 `drivenMainOnly` 清成 False 的 label
- `travel_targets.txt` —— 日历 118 个 Travel 目标（用于定位 6/24 主线场景）
- `ctx_drivenMainOnly_s_.txt` —— 每个 `drivenMainOnly = False` 所在 label 的上下文
- `bugs1.txt` —— Steam 社区 bug 清单原帖文本（Lilith 整理，2019-08-01）

反编译只依赖 `zlib` + 自定义 `Unpickler.find_class`（把 `renpy.*` 换成 Stub），
所以不需要 Ren'Py SDK；关键点写在 `rpyc_dis.py` 顶部注释里（`PyExpr` 必须当 str 处理、
`If` 节点只有 `entries` 没有 `condition`、`PyCode` 源码在 `_state[1]`）。
