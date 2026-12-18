# -*- coding: utf-8 -*-
"""离线模拟 zz_fix.rpy 的逻辑（不依赖 Ren'Py）。"""
import sys, types, io

SRC = r"__RELEASE_DIR__\Scheherazade-修复整合包\patches\zz_fix.rpy"
raw = io.open(SRC, encoding="utf-8").read().splitlines()

# 取出 init 100 python: 下面缩进 4 格的块
out, inside = [], False
for line in raw:
    if line.strip() == "init 100 python:":
        inside = True
        continue
    if inside:
        if line.strip() == "":
            out.append("")
            continue
        if not line.startswith("    "):
            break
        out.append(line[4:])
code = "\n".join(out)

# ---- 假 store / config ----
store = types.ModuleType("store")
renpy = types.ModuleType("renpy")
renpy.store = store
sys.modules["renpy"] = renpy
sys.modules["renpy.store"] = store
config = types.SimpleNamespace(label_callback=None)

g = {"store": store, "config": config, "basestring": str, "sys": sys,
     "__builtins__": __builtins__}


class StatisticsContainer(object):
    def __init__(self, data):
        self.d = data

    def get_stat_value(self, name):
        return self.d.get(name)


store.StatisticsContainer = StatisticsContainer
actual = code.replace("import renpy.store as store", "store = sys.modules['renpy.store']")
exec(compile(actual, "zz_fix.rpy", "exec"), g)
print("compiled OK; keys installed:", [k for k in g if k.startswith("ZZ_")])

# ---------- 测试 1: 统计名别名 ----------
stats = StatisticsContainer({
    "Relationship with Aunt Evelyn": 100,
    "Relationship with Ahmose": 96,
    "Relationship with Anna": 100,
})
print("[1] Evelyn 别名:", stats.get_stat_value("Relationship with Evelyn"),
      "(应为 100)")
print("[1] Ahmose 非结算时:", stats.get_stat_value("Relationship with Ahmose"),
      "(应为 96)")

# ---------- 测试 2: Driven 回调 ----------
cb = config.label_callback
store.drivenMainOnly = True
seq = []


def go(name):
    cb(name, None)
    seq.append((name, store.drivenMainOnly))


# 正常主线：另一个主线场景碰巧也清标记 -> 应恢复 True
go("start")
store.drivenMainOnly = True
go("professorpremain1")      # 进场，callback 先于 label 内容
store.drivenMainOnly = False  # label 内容把它清了
go("professorpremain1forreal")
go("demomain")
print("[2] 主线场景后:", store.drivenMainOnly, "(应为 True)")

# 玩家真的走支线 -> 应保持 False
store.drivenMainOnly = True
go("start")
go("football1forreal")
store.drivenMainOnly = False
go("demomain")
print("[2] 真支线后:", store.drivenMainOnly, "(应为 False)")

# 先走支线，再被主线场景误清 -> 仍应为 False
store.drivenMainOnly = True
go("start")
go("football1forreal")
store.drivenMainOnly = False
go("demomain")
go("felixmain1")
store.drivenMainOnly = False
go("felixmain1forreal")
go("demomain")
print("[2] 支线+主线后:", store.drivenMainOnly, "(应为 False)")

# ---------- 测试 3: 结算放宽 ----------
store.drivenMainOnly = True
go("endinterview1")
print("[3] 结算时 Ahmose:", stats.get_stat_value("Relationship with Ahmose"),
      "(应为 100)")
print("[3] 结算时 Evelyn:", stats.get_stat_value("Relationship with Evelyn"),
      "(应为 100)")
go("demomain")
print("[3] 离开结算后 Ahmose:", stats.get_stat_value("Relationship with Ahmose"),
      "(应为 96)")
