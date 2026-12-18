# -*- coding: utf-8 -*-
"""对 zh_distance_data.py 做定点润色，逐条断言命中一次。"""
import io, re

P = 'zh_distance_data.py'
src = io.open(P, encoding='utf-8').read()

PAIRS = [
 ('119: "你又在躺地板上睡着了。', '119: "你又躺在地板上睡着了。'),
 ('126: "问船员有没有人打你"', '126: "问船员谁打了你"'),
 ('143: "孩子先等等。你要找出凶手！', '143: "孩子先等等。你要找出打你的人！'),
 ('144: "卧舱又空又乱。椅背上挂着浴袍和毛巾。"', '144: "卧舱又空又乱。椅子上挂着浴袍和毛巾。"'),
 ('146: "穿上浴袍，搭上毛巾。"', '146: "穿上浴袍，围上毛巾。"'),
 ('165: "你打开冰箱。里面只有发光牛油果。"', '165: "你打开冰箱。里面只有个发光牛油果。"'),
 ('177: "你才不管那小鬼。找孩子帮不了你抓凶手。"', '177: "你才不管那小鬼。找孩子帮不了你抓打你的人。"'),
 ('198: "你掀开马桶盖。马桶里有条小金鱼！太棒了！\\r\\n你把它放进口袋。\\r\\n你开心极了，跑回公共舱给大家看。\\r\\n你看到了 Mos。这臭小鬼就这样不见。',
  '198: "你掀开马桶盖。马桶里有条小金鱼！太棒了！\\r\\n你把它放进口袋。\\r\\n你开心极了，跑回公共舱给大家看。\\r\\n你看到了 Mos。这臭小鬼，就这么不见了。'),
 ('229: "不！还是恨 Mos"', '229: "不！我还是恨 Mos"'),
 ('239: "吃牛油果",', '239: "吃牛油果。",'),
 ('play games please。', 'play games please.'),
 ('267: "你问 Yan Nard 电脑。她一无所知。"', '267: "你问 Yan Nard 关于电脑的事。她一无所知。"'),
 ('270: "你问 Yan Nard 吉他。她一无所知。"', '270: "你问 Yan Nard 关于吉他的事。她一无所知。"'),
 ('271: "你问 Ragnar Dustshield 电脑。', '271: "你问 Ragnar Dustshield 关于电脑的事。'),
 ('273: "你问 Ragnar Dustshield 吉他。', '273: "你问 Ragnar Dustshield 关于吉他的事。'),
 ('276: "你问 Henry Rearden 鱼。', '276: "你问 Henry Rearden 关于鱼的事。'),
 ('279: "你问 Henry Rearden 吉他。', '279: "你问 Henry Rearden 关于吉他的事。'),
 ('280: "你问 Yan Nard 鱼。', '280: "你问 Yan Nard 关于鱼的事。'),
 ('282: "你问 Yan Nard 吉他。', '282: "你问 Yan Nard 关于吉他的事。'),
 ('283: "你问 Ragnar Dustshield 鱼。', '283: "你问 Ragnar Dustshield 关于鱼的事。'),
 ('285: "你问 Henry Rearden 牛油果。', '285: "你问 Henry Rearden 关于牛油果的事。'),
 ('286: "你问 Yan Nard 牛油果。', '286: "你问 Yan Nard 关于牛油果的事。'),
 ('287: "你问 Yan Nard 吉他。', '287: "你问 Yan Nard 关于吉他的事。'),
 ('288: "你问 Ragnar Dustshield 牛油果。', '288: "你问 Ragnar Dustshield 关于牛油果的事。'),
 ('298: "你问 Yan Nard 吉他。', '298: "你问 Yan Nard 关于吉他的事。'),
 ('299: "你问 Ragnar Dustshield 电脑。', '299: "你问 Ragnar Dustshield 关于电脑的事。'),
 ('304: "你问 Yan Nard 电脑。', '304: "你问 Yan Nard 关于电脑的事。'),
 ('305: "你问 Yan Nard 吉他。', '305: "你问 Yan Nard 关于吉他的事。'),
 ('306: "你问 Yan Nard 电脑。', '306: "你问 Yan Nard 关于电脑的事。'),
 ('307: "你问 Yan Nard 吉他。', '307: "你问 Yan Nard 关于吉他的事。'),
 ('311: "抱着吉他赶回 Mos。"', '311: "抱着吉他赶回 Mos 那儿。"'),
 ('313: "你问 Ragnar Dustshield 电脑。', '313: "你问 Ragnar Dustshield 关于电脑的事。'),
 ('314: "你问 Yan Nard 吉他。', '314: "你问 Yan Nard 关于吉他的事。'),
 ('315: "你问 Yan Nard 鱼。', '315: "你问 Yan Nard 关于鱼的事。'),
 ('316: "你问 Yan Nard 牛油果。', '316: "你问 Yan Nard 关于牛油果的事。'),
]

for old, new in PAIRS:
    n = src.count(old)
    assert n == 1, f'命中 {n} 次: {old[:50]!r}'
    src = src.replace(old, new)

io.open(P, 'w', encoding='utf-8').write(src)
print(f'已应用 {len(PAIRS)} 处修改')
