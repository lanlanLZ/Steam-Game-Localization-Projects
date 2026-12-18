# 只做 FSM 替换（不含 24608 原始 hack、不含静态 Text），用于定位崩溃来源
import importlib.util, sys, os, struct
spec = importlib.util.spec_from_file_location("p1", r"__PROJECT_ROOT__\02_工具\patch_v1.py")
p1 = importlib.util.module_from_spec(spec)
sys.argv = ["x"]
spec.loader.exec_module(p1) if False else None
