p=r"__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\Localization\INT\ASAMU.int"
t=open(p,'rb').read().decode('utf-16').replace('\r\n','\n')
cur=None
for l in t.split('\n'):
    if l.startswith('['): cur=l; print('\n'+l)
    elif cur and cur.startswith('[GFxASAMUMainMenu]') or (cur and cur.startswith('[ASAMUHUD]') and 'HUD' in l):
        print(l)
