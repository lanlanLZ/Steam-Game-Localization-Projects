# -*- coding: utf-8 -*-
# DSH 汉化支持文件（试点阶段）
# 作用：1) 把游戏内 TTF 字体替换为思源黑体（OFL）；2) 无存档语言时默认 chinese；
#      3) 仅在环境变量 DSH_CN_TEST=1 时启用自动截图（验收用）。

init -10 python:

    import os as _cn_os

    _cn_test = (_cn_os.environ.get("DSH_CN_TEST") == "1")

    _cn_test_label = _cn_os.environ.get("DSH_CN_LABEL", "")

    _cn_test_shots = int(_cn_os.environ.get("DSH_CN_SHOT_N", "3"))

    _cn_font_file = "fonts/cn.ttf"

    _cn_font_bold = "fonts/cn_bold.ttf"

    _cn_seen = set()
    _cn_re_cjk = __import__("re").compile(u"[\u3400-\u9fff\uf900-\ufaff]")
    _cn_re_latin = __import__("re").compile(u"[A-Za-z]")
    _cn_live_path = u"__WORKSPACE__/scheherazade_cn/data/cn_dump/live_text.txt"
    _cn_live_n = [0]

    def _cn_has_cjk(s):
        return _cn_re_cjk.search(s) is not None

    def _cn_log_live(s):
        # 现场诊断：把“仍是英文”的显示文本记下来，供定位漏翻。
        # 带时间戳，方便区分“本次启动之后”的新条目与历史遗留。
        try:
            if _cn_live_n[0] >= 1500 or s in _cn_seen:
                return
            _cn_seen.add(s)
            _cn_live_n[0] += 1
            _ts = __import__("time").strftime("%Y-%m-%d %H:%M:%S")
            _f = __import__("io").open(_cn_live_path, "a", encoding="utf-8")
            _f.write(u"[%s] %r\n" % (_ts, s[:800]))
            _f.close()
        except Exception:
            pass

    # 每次启动写一条分隔标记，便于判断日志里哪些是“本次启动后”的新漏翻。
    try:
        _mark = __import__("io").open(_cn_live_path, "a", encoding="utf-8")
        _mark.write(u"=== launch %s ===\n" % (__import__("time").strftime("%Y-%m-%d %H:%M:%S"),))
        _mark.close()
    except Exception:
        pass

    def _cn_write_seen():
        try:
            _f = __import__("io").open(u"__WORKSPACE__/cn_dump/text_seen.txt", "w", encoding="utf-8")
            _f.write(u"\n".join(sorted(_cn_seen)))
            _f.close()
        except Exception:
            pass

    _cn_font_names = [
        "georgia.ttf",
        "Rockwell.ttf",
        "PRISTINA.TTF",
        "segoesc.ttf",
        "DejaVuSans.ttf",
        "Quicksand-Regular.ttf",
        "Quicksand-Bold.ttf",
    ]

    for _cn_fn in _cn_font_names:
        for _cn_b in (False, True):
            for _cn_i in (False, True):
                # 正文用 Medium，粗体请求走真正的 Bold 字重（避免合成加粗发虚）。
                if _cn_b:
                    config.font_replacement_map[(_cn_fn, _cn_b, _cn_i)] = (_cn_font_bold, False, _cn_i)
                else:
                    config.font_replacement_map[(_cn_fn, _cn_b, _cn_i)] = (_cn_font_file, False, _cn_i)


init -9 python:

    # 只有在玩家没有主动选过语言时才默认中文（之后会加语言切换按钮）。
    if renpy.game.preferences.language is None:
        renpy.game.preferences.language = "chinese"

    # 游戏的 screens 里界面文本没有用 _() 包起来，所以这里统一在 Text 显示层
    # 走一次 translate_string（没有对应译文时原样返回，不影响剧情文本）。
    # 多段文本（日记一类的 "\n\n" 拼接）逐段查表，单段整体查表。
    def _cn_translate_text(s):
        try:
            whole = renpy.translation.translate_string(s)
            if whole != s:
                return whole
        except Exception:
            pass
        if u"\n\n" in s:
            try:
                return u"\n\n".join(renpy.translation.translate_string(p) for p in s.split(u"\n\n"))
            except Exception:
                return s
        return s

    import renpy.text.text as _cn_text_mod

    if not hasattr(_cn_text_mod, "_cn_text_patched"):

        _cn_text_orig_init = _cn_text_mod.Text.__init__

        def _cn_text_init(self, text, *args, **kwargs):
            try:
                if isinstance(text, (str, unicode)):
                    _s = text
                    if isinstance(_s, str):
                        try:
                            _s = _s.decode("utf-8")
                        except Exception:
                            _s = None
                    if _s is not None and renpy.game.preferences.language == "chinese":
                        _t = _cn_translate_text(_s)
                        if _t == _s and len(_s) >= 2 and not _cn_has_cjk(_s) and _cn_re_latin.search(_s):
                            _cn_log_live(_s)
                        text = _t
            except Exception:
                pass
            _cn_text_orig_init(self, text, *args, **kwargs)

        _cn_text_mod.Text.__init__ = _cn_text_init
        _cn_text_mod._cn_text_patched = True

    # 有些 style 的字体名不在替换表里（例如角色名牌），
    # 直接在字体加载层把非 cn.ttf 的字体请求重定向到思源黑体。
    import renpy.text.font as _cn_font_mod

    if not hasattr(_cn_font_mod, "_cn_load_face_patched"):

        _cn_orig_load_face = _cn_font_mod.load_face

        def _cn_load_face(fn):
            try:
                if renpy.game.preferences.language == "chinese" and fn != _cn_font_file:
                    fn = _cn_font_file
            except Exception:
                pass
            return _cn_orig_load_face(fn)

        _cn_font_mod.load_face = _cn_load_face
        _cn_font_mod._cn_load_face_patched = True

    # 菜单选项不经过 Text 层，而是在 renpy.ast.Menu.execute 里走
    # config.say_menu_text_filter，这里把选项文本也送进翻译表。
    if not hasattr(renpy.config, "_cn_menu_filter_installed"):

        _cn_orig_menu_filter = renpy.config.say_menu_text_filter

        def _cn_menu_filter(s):
            try:
                if renpy.game.preferences.language == "chinese" and isinstance(s, (str, unicode)):
                    return renpy.translation.translate_string(s)
            except Exception:
                pass
            if _cn_orig_menu_filter is not None:
                return _cn_orig_menu_filter(s)
            return s

        renpy.config.say_menu_text_filter = _cn_menu_filter
        renpy.config._cn_menu_filter_installed = True


label dsh_cn_test:

    scene black

    "汉化测试：你好，世界！ABC 123"

    "第二行：确认字体、标点，以及「引号」和——破折号都正常。"

    return


label dsh_menu_test:

    $ open("__WORKSPACE__/cn_dump/menu_trace.txt", "a").write("label start\n")

    scene black

    menu:

        "Take a taxi.":
            pass

        "Take the subway.":
            pass

        "Ask Anna for a piggy-back ride!":
            pass

    $ open("__WORKSPACE__/cn_dump/menu_trace.txt", "a").write("label end\n")

    return


init 1000 python:

    # 逐句截图模式：只有显式设置 DSH_CN_SHOT_N 且没开自动模式时才启用。
    if _cn_test and _cn_os.environ.get("DSH_CN_SHOT_N") and _cn_os.environ.get("DSH_CN_AUTO") != "1":

        _cn_shot_count = [0]

        def _cn_screenshot_cb(event, **kwargs):
            if event == "slow_done":
                _cn_shot_count[0] += 1
                n = _cn_shot_count[0]
                try:
                    renpy.screenshot("__WORKSPACE__/shots/cn_say_%d.png" % n)
                except Exception:
                    pass
                if n >= _cn_test_shots:
                    _cn_write_seen()
                    renpy.quit()

        config.all_character_callbacks.append(_cn_screenshot_cb)

    if _cn_test and _cn_test_label:

        def _cn_start_cb():
            renpy.call_in_new_context(_cn_test_label)

        config.start_callbacks.append(_cn_start_cb)


init 1002 python:

    # 截图模式：DSH_CN_MENU=1 时，等待 DSH_CN_MENU_DELAY 秒（默认 3）后截图并退出。
    if _cn_test and _cn_os.environ.get("DSH_CN_MENU") == "1":

        import time as _cn_time

        _cn_menu_t0 = [_cn_time.time()]
        _cn_menu_delay = float(_cn_os.environ.get("DSH_CN_MENU_DELAY", "3"))
        _cn_menu_out = _cn_os.environ.get("DSH_CN_MENU_OUT", "__WORKSPACE__/shots/menu.png")

        def _cn_menu_cb():
            if _cn_time.time() - _cn_menu_t0[0] > _cn_menu_delay:
                try:
                    renpy.screenshot(_cn_menu_out)
                except Exception:
                    pass
                renpy.quit()

        _cn_old_periodic = config.periodic_callback

        def _cn_periodic():
            if _cn_old_periodic is not None:
                _cn_old_periodic()
            _cn_menu_cb()

        config.periodic_callback = _cn_periodic


init 1003 python:

    # 自动播放模式：DSH_CN_AUTO=1 时每 0.4 秒发一次 dismiss 推进对话，
    # 每 2 秒截图一张，最多 DSH_CN_AUTO_SHOTS 张（默认 20）后退出。
    if _cn_test and _cn_os.environ.get("DSH_CN_AUTO") == "1":

        import time as _cn_time2

        _cn_auto_t0 = [_cn_time2.time()]
        _cn_auto_shots = int(_cn_os.environ.get("DSH_CN_AUTO_SHOTS", "20"))
        _cn_auto_gap = float(_cn_os.environ.get("DSH_CN_AUTO_DISMISS", "0.4"))
        _cn_auto_period = float(_cn_os.environ.get("DSH_CN_AUTO_PERIOD", "2.0"))
        _cn_auto_last = [_cn_time2.time()]
        _cn_auto_n = [0]
        _cn_menu_seen_at = [0.0]
        _cn_auto_sel_last = [0.0]
        _cn_auto_log_last = [0.0]

        def _cn_auto_cb():
            now = _cn_time2.time()

            # 指定 screen 出现时截图退出（例如 DSH_CN_STOP_SCREEN=newspaper）。
            _cn_stop_screen = _cn_os.environ.get("DSH_CN_STOP_SCREEN", "")
            if _cn_stop_screen:
                try:
                    _ssd = renpy.display.screen.get_screen(_cn_stop_screen)
                except Exception:
                    _ssd = None
                if _ssd is not None:
                    try:
                        renpy.screenshot(_cn_os.environ.get("DSH_CN_STOP_SHOT", "__WORKSPACE__/shots/screen_found.png"))
                    except Exception:
                        pass
                    _cn_write_seen()
                    renpy.quit()
                    return

            # 技能/属性页面出现时立刻截图并退出，用于验证特质表翻译。
            if _cn_os.environ.get("DSH_CN_AUTO_STOP_STATS") == "1":
                for _nm in ("skills", "stats", "attributes", "traits", "skills_screen", "character_sheet"):
                    try:
                        _ssd = renpy.display.screen.get_screen(_nm)
                    except Exception:
                        _ssd = None
                    if _ssd is not None:
                        try:
                            renpy.screenshot("__WORKSPACE__/shots/stats_found.png")
                        except Exception:
                            pass
                        _cn_write_seen()
                        renpy.quit()
                        return

            try:
                _sd = renpy.display.screen.get_screen("choice")
            except Exception:
                _sd = None

            if _sd is not None:
                if _cn_os.environ.get("DSH_CN_AUTO_STOP_MENU") == "1":
                    if _cn_menu_seen_at[0] == 0.0:
                        _cn_menu_seen_at[0] = now
                        return
                    if now - _cn_menu_seen_at[0] < 1.2:
                        return
                    try:
                        renpy.screenshot("__WORKSPACE__/shots/menu_found.png")
                    except Exception:
                        pass
                    _cn_write_seen()
                    renpy.quit()
                    return
                if _cn_os.environ.get("DSH_CN_AUTO_MENU") == "1":
                    # 尝试用键盘选中（默认焦点通常在第一个选项上）。
                    renpy.queue_event("button_select", up=False)
                    renpy.queue_event("button_select", up=True)
                    renpy.queue_event("dismiss", up=False)
                    renpy.queue_event("dismiss", up=True)

            if _cn_os.environ.get("DSH_CN_AUTO_SELECT") == "1":
                if now - _cn_auto_sel_last[0] > 1.0:
                    _cn_auto_sel_last[0] = now
                    renpy.queue_event("button_select", up=False)
                    renpy.queue_event("button_select", up=True)

            if now - _cn_auto_last[0] > _cn_auto_gap:
                _cn_auto_last[0] = now
                renpy.queue_event("dismiss")
            if now - _cn_auto_t0[0] > _cn_auto_period * (_cn_auto_n[0] + 1):
                _cn_auto_n[0] += 1
                try:
                    renpy.screenshot("__WORKSPACE__/shots/auto_%02d.png" % _cn_auto_n[0])
                except Exception:
                    pass
                if now - _cn_auto_log_last[0] > 15.0:
                    _cn_auto_log_last[0] = now
                    _cn_write_seen()
                if _cn_auto_n[0] >= _cn_auto_shots:
                    _cn_write_seen()
                    renpy.quit()

        _cn_old_periodic2 = config.periodic_callback

        def _cn_periodic2():
            if _cn_old_periodic2 is not None:
                _cn_old_periodic2()
            _cn_auto_cb()

        config.periodic_callback = _cn_periodic2


init 1001 python:

    import io as _cn_io

    def _cn_check():
        renpy.arguments.takes_no_arguments()

        tr = renpy.game.script.translator
        out = []
        out.append(u"language=%r" % (renpy.game.preferences.language,))
        out.append(u"language_translates=%d" % len(tr.language_translates))
        out.append(u"default_translates=%d" % len(tr.default_translates))

        out.append(u"translate_string('New Game')=%r" % (renpy.translation.translate_string(u"New Game"),))
        out.append(u"translate_string('EASY')=%r" % (renpy.translation.translate_string(u"EASY"),))
        out.append(u"translate_string('Athletics')=%r" % (renpy.translation.translate_string(u"Athletics"),))
        out.append(u"translate_string('Take a taxi.')=%r" % (renpy.translation.translate_string(u"Take a taxi."),))
        _cn_stl = tr.strings.get(u"chinese", None)
        try:
            _cn_io = __import__("io")
            _cn_keys = _cn_io.open(r"__WORKSPACE__\cn_dump\keys.txt", encoding="utf-8").read().split(u"\n")
            for _cn_k in _cn_keys:
                _cn_k = _cn_k.rstrip(u"\r")
                if not _cn_k:
                    continue
                out.append(u"KEY %r -> %r" % (_cn_k[:50], renpy.translation.translate_string(_cn_k)[:50]))
        except Exception as _cn_ek:
            out.append(u"keys_err=%r" % (_cn_ek,))
        out.append(u"stl=%r attrs=%r" % (_cn_stl, [a for a in dir(_cn_stl) if not a.startswith("__")]))
        try:
            out.append(u"stl_map=%r" % (getattr(_cn_stl, "translations", None),))
        except Exception as e:
            out.append(u"stl_map_err=%r" % (e,))
        out.append(u"screens=%r" % (renpy.display.screen.screens,))
        try:
            _all = renpy.loader.listdirfiles()
            _hit = [x[1] for x in _all if any(k in x[1].lower() for k in ("skill", "wits", "charm", "stress", "athletic", "knowledge", "relationship", "dream", "inspiration"))]
            out.append(u"imagefiles=%r" % (sorted(_hit)[:200],))
        except Exception as _e2:
            out.append(u"imagefiles_err=%r" % (_e2,))

        try:
            _cn_chars = []
            for _k, _v in vars(renpy.store).items():
                if "haracter" in type(_v).__name__ or "ADV" in type(_v).__name__ or "NVL" in type(_v).__name__:
                    _cn_chars.append((_k, _v.name))
            out.append(u"characters=%r" % (sorted(_cn_chars),))
        except Exception as _e:
            out.append(u"characters_err=%r" % (_e,))

        for key in [
            (u"tutorials1_d656579a", u"chinese"),
            (u"tutorials1_9e4f58ec", u"chinese"),
            (u"tutorials1_3fcb7467", u"chinese"),
        ]:
            t = tr.language_translates.get(key, None)
            if t is None:
                out.append(u"%s -> MISSING" % (key[0],))
                continue
            codes = []
            for n in t.block:
                try:
                    codes.append(n.get_code())
                except Exception as e:
                    codes.append(u"<ERR %s>" % e)
            out.append(u"%s -> %s" % (key[0], u" | ".join(codes)))

        f = _cn_io.open(u"__WORKSPACE__\\cn_dump\\check.txt", "w", encoding="utf-8")
        f.write(u"\n".join(out))
        f.close()

        return False

    def _cn_screens_dump():
        renpy.arguments.takes_no_arguments()

        out = []
        seen = set()

        def walk(obj, depth, path):
            if depth > 8 or id(obj) in seen:
                return
            seen.add(id(obj))
            if isinstance(obj, (str, unicode)):
                return
            for attr in (u"text", u"text_", u"label", u"title", u"caption"):
                try:
                    v = getattr(obj, attr, None)
                except Exception:
                    v = None
                if isinstance(v, (str, unicode)) and v.strip():
                    out.append(u"%s .%s = %s" % (path, attr, v))
            children = None
            for attr in (u"children", u"child"):
                try:
                    children = getattr(obj, attr, None)
                except Exception:
                    children = None
                if children is not None:
                    break
            if children is None:
                return
            if not isinstance(children, (list, tuple)):
                children = [children]
            for i, c in enumerate(children):
                walk(c, depth + 1, u"%s[%d]" % (path, i))

        keys = sorted(renpy.display.screen.screens.keys())
        out.append(u"screen_keys=%d" % len(keys))
        out.append(u"names=%r" % ([k[0] for k in keys],))
        for k in keys:
            walk(renpy.display.screen.screens[k], 0, u"%s" % (k[0],))

        f = _cn_io.open(u"__WORKSPACE__\\cn_dump\\screens.txt", "w", encoding="utf-8")
        f.write(u"\n".join(out))
        f.close()
        return False

    renpy.arguments.register_command("dshscr", _cn_screens_dump)

    def _cn_scr2():
        renpy.arguments.takes_no_arguments()

        import re as _re
        seen = set()
        rows = []

        def grab(s):
            if isinstance(s, (str, unicode)):
                t = s.strip()
                if len(t) > 1 and _re.search(u"[A-Za-z]{2}", t):
                    return t
            return None

        def walk(obj, path, depth):
            if depth > 12:
                return
            if isinstance(obj, (str, unicode)):
                t = grab(obj)
                if t:
                    rows.append(u"%s = %s" % (path, t))
                return
            if isinstance(obj, (list, tuple)):
                for i, c in enumerate(obj):
                    walk(c, u"%s[%d]" % (path, i), depth + 1)
                return
            if isinstance(obj, dict):
                for k, v in obj.items():
                    walk(v, u"%s.%r" % (path, k), depth + 1)
                return
            if id(obj) in seen:
                return
            seen.add(id(obj))
            tn = type(obj).__name__
            if tn == "PyExpr":
                walk(getattr(obj, "expr", None), path + "<expr>", depth + 1)
                return
            if tn in ("module", "type", "function", "builtin_function_or_method"):
                return
            try:
                d = vars(obj)
            except Exception:
                return
            for k, v in d.items():
                if k.startswith("__"):
                    continue
                if isinstance(v, (str, unicode)):
                    t = grab(v)
                    if t:
                        rows.append(u"%s.%s = %s" % (path, k, t))
                elif isinstance(v, (list, tuple, dict)) or type(v).__name__ in ("PyExpr", "SLDisplayable", "SLScreen"):
                    walk(v, u"%s.%s" % (path, k), depth + 1)

        keys = sorted(renpy.display.screen.screens.keys())
        for k in keys:
            scr = renpy.display.screen.screens[k]
            walk(getattr(scr, "ast", scr), u"%s" % (k[0],), 0)

        f = _cn_io.open(u"__WORKSPACE__\\cn_dump\\scr2.txt", "w", encoding="utf-8")
        f.write(u"\n".join(rows))
        f.close()
        return False

    renpy.arguments.register_command("dshscr2", _cn_scr2)

    renpy.arguments.register_command("dshchk", _cn_check)














