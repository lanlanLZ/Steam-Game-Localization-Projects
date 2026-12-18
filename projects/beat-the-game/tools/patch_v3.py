# -*- coding: utf-8 -*-
"""v3 实验：只改「显示文本」的字符串，不动状态名/变量名。
输出 04_发布/v3/beat_Data/level4
"""
import os, sys, struct
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy
ROOT=r"__PROJECT_ROOT__"
ORIG=ROOT+r"\00_勘察\_orig"
OUT=ROOT+r"\04_发布\v3\beat_Data"
# 只改这些位置的字符串（经确认是 uGuiTextSetText 的 text 字段）
OFFSET_MAP={25147:[37036,37572],25148:[35760],25149:[37000]}
TEXT_MAP={"Resume game":"继续游戏","Load game":"读取存档","Settings":"设置","Help":"帮助","Credits":"制作名单","Exit game":"退出游戏","EXIT":"退出","Language":"语言","Back":"返回","Inventory":"物品栏","Yes":"是","No":"否","OKAY":"确定","Controls":"操作","Sound Scanner":"声音扫描","Restart game":"重新开始","Save game":"保存游戏","Contact us":"联系我们"}
FSM_MAP={"Hover Bike is not working":"悬浮摩托坏了，得另想办法","Resume game":"继续游戏","Settings":"设置","Help":"帮助","Credits":"制作名单","Exit Game?":"退出游戏？","Exit Game":"退出游戏","Exit game":"退出游戏","Language":"语言","Back":"返回","Yes":"是","No":"否","OKAY":"确定","Save Game?":"保存游戏？","Save game":"保存游戏","Load Game?":"读取存档？","Load game":"读取存档","Restart game":"重新开始","Restart Game from the beginning?":"从头开始游戏？","Controls":"操作","Sound Scanner":"声音扫描器","Mixer":"混音台","Inventory":"物品栏","Contact us":"联系我们","Any Problem?":"遇到问题？","Any problem with the game?":"游戏出现问题了吗？","Do not show this message again":"不再显示此提示"}
SETTER_PIDS=[24891,25049,25147,25148,25149,25262,25448,25554,25885,26034,26035,26036,26174,26282,26538,26781,27129,27322]
ITEM_TEXT={"Balloon":"气球","SodaCan":"汽水罐","Cassette":"磁带","Drum Stick":"鼓槌","Crystal":"水晶"}
def enc(s):
    b=s.encode("utf-8"); return struct.pack("<i",len(b))+b+b"\0"*((-len(b))%4)
def repl_off(raw, off, new):
    ln=struct.unpack_from("<i",raw,off)[0]
    return raw[:off]+enc(new)+raw[off+4+ln+((-ln)%4):]
def repl_all(raw, mapping, log, pid):
    out=bytearray(); i=0; n=0
    while i<len(raw)-4:
        ln=struct.unpack_from("<i",raw,i)[0]
        if 1<=ln<=2000 and i+4+ln<=len(raw):
            try: s=raw[i+4:i+4+ln].decode("utf-8")
            except UnicodeDecodeError: s=None
            if s and all(32<=ord(c)<127 or c in "\n\r\t" or ord(c)>0x7f for c in s) and s in mapping:
                out+=enc(mapping[s]); i+=4+ln+((-ln)%4); n+=1; log.append((pid,s)); continue
        out.append(raw[i]); i+=1
    out+=raw[i:]
    return bytes(out),n

st={}
for o in UnityPy.load(r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data\globalgamemanagers.assets").objects:
    if o.type.name=="MonoScript": st[o.path_id]=getattr(o.read(),"m_ClassName","")
env=UnityPy.load(ORIG+r"\level4.orig"); sf=list(env.files.values())[0]
log=[]; texts=0
for pid,obj in list(sf.objects.items()):
    if obj.type.name!="MonoBehaviour": continue
    raw=obj.get_raw_data()
    fid,spid=struct.unpack("<iq",raw[16:28]); cls=st.get(spid)
    if cls=="Text":
        ln=struct.unpack_from("<i",raw,252)[0]; old=raw[256:256+ln].decode("utf-8","replace")
        key=old.rstrip("\n")
        if key in TEXT_MAP:
            trail="\n" if old.endswith("\n") else ""
            obj.set_raw_data(raw[:252]+enc(TEXT_MAP[key]+trail)); texts+=1
    elif cls=="PlayMakerFSM" and pid in SETTER_PIDS:
        if pid in OFFSET_MAP:
            for off in sorted(OFFSET_MAP[pid], reverse=True):
                cur=raw[off+4:off+4+struct.unpack_from("<i",raw,off)[0]].decode("utf-8")
                if cur in ITEM_TEXT:
                    raw=repl_off(raw,off,ITEM_TEXT[cur]); log.append((pid,"OFF:"+cur))
        new,n=repl_all(raw,FSM_MAP,log,pid)
        if n: raw=new
        obj.set_raw_data(raw)
os.makedirs(OUT,exist_ok=True)
open(OUT+r"\level4","wb").write(sf.save())
print("texts",texts,"fsm",len(log))
for l in log[:5]: print(l)
