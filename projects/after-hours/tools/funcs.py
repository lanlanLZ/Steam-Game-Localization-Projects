import re,struct
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
data=open(p,'rb').read(4300000)
for token in [b'draw_text', b'draw_set_font', b'string_width', b'font_add', b'draw_text_ext', b'draw_text_transformed', b'string_length', b'keyboard_check', b'audio_play_sound']:
    idx=[m.start() for m in re.finditer(re.escape(token), data)]
    print(token.decode(), len(idx), idx[:5])
