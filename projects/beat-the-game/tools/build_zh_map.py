# -*- coding: utf-8 -*-
"""合并 UI 翻译表：patch_v4 的 TEXT_MAP/DISPLAY_MAP + 运行时日志里实际出现的英文串。
输出 03_译表/正式/zh_ui_map.tsv（en<TAB>zh），供 make_zh_hook.ps1 生成 IL 查表。
"""
import io, os, sys
sys.path.insert(0, r"__PROJECT_ROOT__\02_工具")
import patch_v4 as P

rows = {}
for d in (P.TEXT_MAP, P.DISPLAY_MAP):
    for k, v in d.items():
        if k and "\n" not in k:
            rows[k] = v

EXTRA = {
    "English": "英语", "Turkish": "土耳其语",
    "or": "或",
    "Look around for more items,  All items will be automatically used when needed.":
        "继续寻找更多物品。需要时物品会自动使用。",
    "Any issues or crazy ideas? Support@WormAnimation.com":
        "有 bug 或疯狂的想法？联系 Support@WormAnimation.com",
    "Good day for writing negative review ? Please stop, we can fix it, let us know about the issue via support@WormAnimation.com":
        "今天想写差评？先等等，告诉我们问题，我们能修。",
    "Explore the environment, they are all around you.": "四处探索，它们就在你周围。",
    "Find useful items": "寻找有用的物品",
    "Pump up the volume!": "把音量开大！",
    "There is an interfere, find the sound source": "有干扰信号，找到声源",
    'Go to Sound Studio at "NIGHT" and start the Live show!': '夜里去录音棚，开始现场演出！',
    "There is no party here, turn back at night for Live Show": "这里没有派对，晚上再回来参加现场演出",
    "Collect all the sounds in mixer, go to Sound Studio and Play Live Show.":
        "在混音台收集所有声音，然后去录音棚开演。",
    "If you can pass the Live Show, your new fan will take you to the next stage.":
        "通过现场演出，你的新粉丝会带你进入下一关。",
    "15 minutes time limit is over.": "15 分钟时间到了。",
    "Search objects and click           or \"Space\" to laser mark them":
        "搜索物体并点击           或 \"Space\" 进行激光标记",
    "Follow blinking frames\nThey will help you create your perfect live set":
        "跟着闪烁的框走\n它们会帮你拼出完美的现场演出",
    "This Game is made by Cemre Ozkurt in 2016": "本游戏由 Cemre Ozkurt 于 2016 年制作",
    'Thank you for playing "Beat The Game"': '感谢游玩《Beat The Game》',
    "Free version will be available soon.": "免费版即将推出。",
    "You've got a casette tape in inventory.": "磁带已放进物品栏。",
    "MessageText": "MessageText",
}
for k, v in EXTRA.items():
    rows.setdefault(k, v)

# 丢掉空值/同值
rows = {k: v for k, v in rows.items() if k and v and k != v}
out = r"__PROJECT_ROOT__\03_译表\正式\zh_ui_map.tsv"
os.makedirs(os.path.dirname(out), exist_ok=True)
with io.open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write("en\tzh\n")
    for k in sorted(rows):
        f.write(k.replace("\t", " ") + "\t" + rows[k].replace("\t", " ") + "\n")
print("entries:", len(rows))
chars = {c for v in rows.values() for c in v if ord(c) > 0x2000}
print("cjk chars:", len(chars))
print("longest key:", max(len(k) for k in rows))
