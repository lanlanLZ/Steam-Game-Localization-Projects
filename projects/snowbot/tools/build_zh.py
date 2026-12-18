# -*- coding: utf-8 -*-
import struct, os, shutil

SRC = r"__LOCAL_PATH__"
OUT = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\out\zh-Hans\Game.locres"

ZH = {
0: "瞄准灵敏度",
1: "行动",
2: "按住“右键”瞄准，可以更清楚地观察并击中远处的物体。",
3: "Alexander Lubenets —— 开发\r\n\r\nIvan Chernov —— 开发、技术美术、团队负责人",
4: "全部音量",
5: "天线",
6: "确定要开始新游戏吗？",
7: "确定要购买这个升级吗？",
8: "确定要删除旧存档吗？",
9: "确定要返回主菜单吗？",
10: "确定要退出游戏吗？",
11: "确定要从最近的检查点载入吗？",
12: "返回主菜单",
13: "加速",
14: "亮度",
15: "购买",
16: "选择",
17: "继续",
18: "控制",
19: "使用“WASD”操控机器人",
20: "控制方式",
21: "数据传输成功\r\n\r\n\r\n\r\n指令已被覆写\r\n\r\n正在按更新后的指令继续行动 目标：物体级机械\r\n\r\n检测到防御边界 - 错误\r\n\r\n模块更新不可用 - 错误\r\n\r\n\r\n\r\n传输模块不可用\r\n\r\n开始归档已收集的数据",
22: "数据传输天线，状态——正常",
23: "删除旧存档",
24: "Denis Polyansky —— 游戏设计、关卡设计\r\n\r\nIvan Ponomarev —— 环境设计、过场动画",
25: "开发人员",
26: "显示模式",
27: "检测到能量源 分类：“无法归类”\r\n\r\n正在前往来源\r\n\r\n成功突破防御边界\r\n\r\n检测到系统损伤：(?s)^*$\r\n\r\n\r\n\r\n传输模块不可用\r\n\r\n开始归档已收集的数据",
28: "英语",
29: "Esc",
30: "Evgeniy Sidorov —— 本作 UI\r\n\r\nAlexander Petkovich —— 音乐创作\r\n\r\nVyacheslav Verneev —— 每个版本的试玩与反馈",
31: "手电筒",
32: "为了获得更舒适的游戏体验，\r\n\r\n建议使用耳机。",
33: "每秒帧数",
34: "游戏性",
35: "画面",
36: "画质",
37: "高",
38: "按住“空格”上升",
39: "钩索",
40: "如果需要攀附物体，或把东西拖在身后，缆绳是极好的选择。瞄准并射向",
41: "互动",
42: "激光",
43: "限制帧率",
44: "语言",
45: "循环",
46: "低",
47: "检测到机械：齿轮级\r\n\r\n机械来源：无法识别\r\n\r\n正在评估设计优势\r\n\r\n\r\n\r\n数据卸载成功\r\n\r\n继续调查\r\n\r\n动力电池不稳定\r\n\r\n\r\n\r\n传输模块不可用\r\n\r\n开始归档已收集的数据",
48: "中",
49: "无法识别移动机械\r\n\r\n已分配分类器：“涡轮”\r\n\r\n\r\n\r\n已与机械建立链接：水平升降机\r\n\r\n未检测到能量源\r\n\r\n继续涡轮分析\r\n\r\n检测到悬挂损伤\r\n\r\n运动模块无响应\r\n\r\n\r\n\r\n传输模块不可用\r\n\r\n开始归档已收集的数据",
50: "鼠标灵敏度",
51: "后退",
52: "前进",
53: "向左移动",
54: "向右移动",
55: "音乐音量",
56: "否",
57: "接近",
58: "新游戏",
59: "Nikita Yurkovich —— 3D 模型\r\n\r\nStepan Gontar —— 3D 模型\r\n\r\nBogdan Zudilin —— 机器人模型",
60: "目标已确认\r\n\r\n数据卸载成功\r\n\r\n\r\n\r\n改装成功\r\n\r\n正在向目标移动\r\n\r\n\r\n\r\n传输模块不可用\r\n\r\n开始归档已收集的数据",
61: "其他",
62: "暂停",
63: "Pavel Panfilov —— 团队指导\r\n\r\n以及无尽的耐心",
64: "按“E”进入强化终端",
65: "按<回车>跳过",
66: "按下要设置的按键（Esc 取消）",
67: "退出",
68: "退出游戏",
69: "从检查点重新开始",
70: "复活",
71: "符文",
72: "俄语",
73: "保存中",
74: "扫描",
75: "按“Q”扫描地形和物体",
76: "扫描仪",
77: "屏幕分辨率",
78: "设置",
79: "正在准备着色器……",
80: "音效音量",
81: "声音",
82: "特别鸣谢",
83: "速度",
84: "Tebe Suda",
85: "感谢游玩！",
86: "鸣谢",
87: "感谢游玩我们的游戏！<3",
88: "InOutOfIT 团队呈现\r\n\r\n祝你玩得开心",
89: "《世界大战：西伯利亚》团队\r\n\r\nDmitry Telalyan\r\n\r\nUshakov Danila\r\n\r\nSayukina Natalia\r\n\r\nAlexander Ragulin\r\n\r\n以及所有参与试玩的朋友",
90: "这是一个检查点，会自动激活，之后可以从这里继续游戏。",
91: "该按键不可用",
92: "完成石头谜题即可获得用于升级的特殊符文",
93: "未探索",
94: "向上",
95: "用扫描仪找到重力方块，把它们吸引过来即可获得奖励",
96: "用扫描仪高亮显示特殊物体。",
97: "垂直同步",
98: "唤醒",
99: "X",
100: "是",
101: "升级购买成功",
102: "按键修改成功",
103: "你需要更多金钱或符文",
104: "缩放",
105: "让你能在陡坡上行驶，并更快地在地图中移动。",
106: "让物体显形、变得可以触碰，并发现资源与隐藏信息。",
107: "史诗",
108: "全屏",
109: "可以照亮黑暗区域，并激活石碑融化附近的冰层。",
110: "高",
111: "低",
112: "中",
113: "窗口化",
114: "无边框窗口",
115: "你会遇到重力物体，按住“左键”吸引它们来开辟道路。",
116: "感谢参与测试！后面是尚未完成的关卡，继续游玩请自行承担风险！",
}

d = open(SRC, 'rb').read()
ST = 0x2C65

def rd_str(p):
    n = struct.unpack_from('<i', d, p)[0]; p += 4
    if n > 0:
        s = d[p:p+n].decode('utf-8', 'replace').rstrip('\x00'); p += n
    elif n < 0:
        s = d[p:p+(-n)*2].decode('utf-16-le', 'replace').rstrip('\x00'); p += (-n)*2
    else:
        s = ''
    return s, p

p = ST
count = struct.unpack_from('<i', d, p)[0]; p += 4
table = []
for _ in range(count):
    s, p = rd_str(p)
    x = struct.unpack_from('<i', d, p)[0]; p += 4
    table.append([s, x])

def wstr(s):
    if all(ord(c) < 0x80 for c in s):
        b = s.encode('ascii') + b'\x00'
        return struct.pack('<i', len(b)) + b
    b = (s + '\x00').encode('utf-16-le')
    return struct.pack('<i', -(len(s) + 1)) + b

out = bytearray(d[:ST])
out += struct.pack('<i', count)
for i, (s, x) in enumerate(table):
    text = ZH.get(i, s)
    out += wstr(text)
    out += struct.pack('<i', x)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'wb').write(bytes(out))
print('written', OUT, len(out), 'orig', len(d))
