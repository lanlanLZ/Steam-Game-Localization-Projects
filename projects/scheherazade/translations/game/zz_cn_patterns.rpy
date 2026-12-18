# -*- coding: utf-8 -*-
# 运行时格式串的中文处理（日期、灵感/技能提示、关系变动、日记长文本）。
# 注意：本文件刻意不使用反斜杠字面量，换行统一用 NL = chr(10) 构造，
# 正则里的空白/数字/问号都写成字符类，避免转义层级出错。

init -8 python:

    import re as _cn_re

    _CN_NL = chr(10)
    _CN_NL2 = chr(10) * 2

    _cn_months = {
        "January": 1, "February": 2, "March": 3, "April": 4,
        "May": 5, "June": 6, "July": 7, "August": 8,
        "September": 9, "October": 10, "November": 11, "December": 12,
    }

    _cn_month_re = _cn_re.compile(u"^(%s)[ ]+([0-9]{1,2})$" % u"|".join(_cn_months))
    _cn_month_year_re = _cn_re.compile(u"^(%s)[ ]+([0-9]{1,2})[ ]?,[ ]?([0-9]{4})$" % u"|".join(_cn_months))
    _cn_insp_re = _cn_re.compile(u"^Current Inspirations:[ ]*([0-9]+)$")
    _cn_stress_re = _cn_re.compile(u"^Current Stress$")
    _cn_learn_re = _cn_re.compile(u"^Where can I learn (.+)[?]$")
    _cn_inspire_re = _cn_re.compile(u"^Where can I be inspired by (.+)[?]$")
    _cn_rel_re = _cn_re.compile(u"^[+]([0-9]+) Relationship with (.+)$")
    _cn_expand_re = _cn_re.compile(u"^Expand (.+?)[ ]+([-+]?[0-9]+)$")
    _cn_plus_re = _cn_re.compile(u"^[+]([0-9]+) (.+)$")
    _cn_effect_re = _cn_re.compile(u"^[*][ ]+(.+?)[ ]+([-+][0-9]+)$")
    _cn_typeeff_re = _cn_re.compile(u"^(.+?)[ ]+Type[ ]+([-+][0-9]+)$")
    _cn_typefirst_re = _cn_re.compile(u"^([-+]?[0-9]+)[ ]+(.+?)[ ]+Type$")
    _cn_adv_re = _cn_re.compile(u"^Today, I went on the Adventure of (.+)$")
    _cn_skilldesc_re = _cn_re.compile(u"^([A-Z][A-Za-z' -]{1,30})[.] (.+)$")
    _cn_nameeff_re = _cn_re.compile(u"^([A-Za-z][A-Za-z' -]{1,30})[ ]+([-+][0-9]+)$")
    _cn_inspname_re = _cn_re.compile(u"^(.+?)[ ]+Inspirations$")
    _cn_relinsp_re = _cn_re.compile(u"^Relationship with (.+?)[ ]+Inspirations$")
    _cn_expandbonus_re = _cn_re.compile(u"^Expand (.+?)[ ]+([0-9]+)[ ]+with Bonus$")
    _cn_tag_l_re = _cn_re.compile(u"^[{][^{}]+[}]")
    _cn_tag_r_re = _cn_re.compile(u"[{]/[^{}]+[}]$")
    _cn_obs_title_re = _cn_re.compile(u"^(Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Eleven|Twelve)[ ]+Obstacles$")
    _cn_obs_line_re = _cn_re.compile(u"^([0-9]+[a-b]?)[ ]*-[ ]*(.+)$")
    _cn_numdot_re = _cn_re.compile(u"^([0-9]+)[.][ ]+(.+)$")
    _cn_slotdate_re = _cn_re.compile(u"^([0-9]+)[.][ ]+([A-Z][a-z]{2})[ ]+([0-9]{1,2}),[ ]+([0-9]{1,2}):([0-9]{2})$")
    _cn_mon_abbr = {
        u"Jan": 1, u"Feb": 2, u"Mar": 3, u"Apr": 4, u"May": 5, u"Jun": 6,
        u"Jul": 7, u"Aug": 8, u"Sep": 9, u"Oct": 10, u"Nov": 11, u"Dec": 12,
    }
    _cn_obs_num = {
        u"Two": u"两", u"Three": u"三", u"Four": u"四", u"Five": u"五",
        u"Six": u"六", u"Seven": u"七", u"Eight": u"八", u"Nine": u"九",
        u"Ten": u"十", u"Eleven": u"十一", u"Twelve": u"十二",
    }

    _cn_stat_types = {
        u"Wits": u"机敏", u"Athletics": u"运动", u"Charm": u"魅力",
        u"Knowledge": u"学识", u"Stress": u"压力",
        u"Relationship": u"人际关系", u"Dream": u"梦想",
        u"General": u"通用", u"Strength": u"力量",
    }

    def _cn_pattern(s):
        m = _cn_month_year_re.match(s)
        if m:
            return u"%s年%d月%d日" % (m.group(3), _cn_months[m.group(1)], int(m.group(2)))
        m = _cn_month_re.match(s)
        if m:
            return u"%d月%d日" % (_cn_months[m.group(1)], int(m.group(2)))
        m = _cn_insp_re.match(s)
        if m:
            return u"当前灵感：%s" % m.group(1)
        if _cn_stress_re.match(s):
            return u"当前压力"
        m = _cn_learn_re.match(s)
        if m:
            return u"在哪里能学到「%s」？" % renpy.translation.translate_string(m.group(1))
        m = _cn_inspire_re.match(s)
        if m:
            return u"在哪里能获得「%s」的灵感？" % renpy.translation.translate_string(m.group(1))
        m = _cn_rel_re.match(s)
        if m:
            return u"与%s的关系 +%s" % (renpy.translation.translate_string(m.group(2)), m.group(1))
        m = _cn_expand_re.match(s)
        if m:
            return u"提升%s %s" % (renpy.translation.translate_string(m.group(1)), m.group(2))
        m = _cn_plus_re.match(s)
        if m:
            name = m.group(2)
            zh = _cn_stat_types.get(name) or renpy.translation.translate_string(name)
            if zh != name:
                return u"%s +%s" % (zh, m.group(1))
        m = _cn_effect_re.match(s)
        if m:
            name = m.group(1)
            zh = _cn_stat_types.get(name) or renpy.translation.translate_string(name)
            if zh != name:
                return u"* %s %s" % (zh, m.group(2))
        m = _cn_typefirst_re.match(s)
        if m:
            name = m.group(2)
            zh = _cn_stat_types.get(name) or renpy.translation.translate_string(name)
            if zh != name:
                return u"%s类 %s" % (zh, m.group(1))
        m = _cn_typeeff_re.match(s)
        if m:
            name = m.group(1)
            zh = _cn_stat_types.get(name) or renpy.translation.translate_string(name)
            if zh != name:
                return u"%s类 %s" % (zh, m.group(2))
        m = _cn_adv_re.match(s)
        if m:
            name = m.group(1)
            zh = renpy.translation.translate_string(u"Story " + name)
            if zh == u"Story " + name:
                zh = renpy.translation.translate_string(name)
            if zh.startswith(u"故事·"):
                zh = zh[3:]
            return u"今天我踏上了新的冒险——%s" % zh
        m = _cn_skilldesc_re.match(s)
        if m:
            nm = m.group(1)
            desc = m.group(2)
            nmz = renpy.translation.translate_string(nm)
            descz = renpy.translation.translate_string(desc)
            if nmz != nm and descz != desc:
                return u"%s。%s" % (nmz, descz)
        m = _cn_nameeff_re.match(s)
        if m:
            name = m.group(1)
            zh = _cn_stat_types.get(name) or renpy.translation.translate_string(name)
            if zh != name:
                return u"%s %s" % (zh, m.group(2))
        m = _cn_obs_title_re.match(s)
        if m:
            return u"%s道障碍" % _cn_obs_num[m.group(1)]
        m = _cn_obs_line_re.match(s)
        if m:
            parts = m.group(2).split(u" or ")
            zh = [renpy.translation.translate_string(p) for p in parts]
            if all(z != p for z, p in zip(zh, parts)):
                return u"%s - %s" % (m.group(1), u" 或 ".join(zh))
        m = _cn_relinsp_re.match(s)
        if m:
            person = renpy.translation.translate_string(m.group(1))
            return u"与%s的关系灵感" % person
        m = _cn_inspname_re.match(s)
        if m:
            nm = m.group(1)
            zh = renpy.translation.translate_string(nm)
            if zh != nm:
                return u"%s灵感" % zh
        m = _cn_expandbonus_re.match(s)
        if m:
            nm = renpy.translation.translate_string(m.group(1))
            return u"扩充%s %s（含加成）" % (nm, m.group(2))
        m = _cn_slotdate_re.match(s)
        if m:
            mon = _cn_mon_abbr.get(m.group(2))
            if mon:
                return u"%s. %d月%d日 %s:%s" % (m.group(1), mon, int(m.group(3)), m.group(4), m.group(5))
        m = _cn_numdot_re.match(s)
        if m:
            inner = _cn_core(m.group(2))
            if inner is not None:
                return u"%s. %s" % (m.group(1), inner)
        return None

    # 调试：记录 Text.__init__ 收到的文本（DSH_CN_LOG=1 时）。
    import renpy.text.text as _cn_tm

    if not hasattr(_cn_tm, "_cn_textlog_patched"):
        _cn_prev_text_init = _cn_tm.Text.__init__

        def _cn_text_init_log(self, text, *args, **kwargs):
            try:
                if _cn_os.environ.get("DSH_CN_LOG") == "1":
                    if not isinstance(text, (str, unicode)):
                        f = open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/text_types.txt", "a")
                        f.write(repr(type(text)) + u" " + repr(text)[:300] + _CN_NL)
                        f.close()
                    elif u"Something awful" in text or u"Dear Diary" in text:
                        f = open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/text_types.txt", "a")
                        f.write(u"STR len=%d %s" % (len(text), repr(text)) + _CN_NL)
                        f.close()
                elif isinstance(text, (str, unicode)) and (
                        u"* " in text or u"Inspirations" in text
                        or u"General" in text or u"with Bonus" in text):
                    # 现场诊断：把可疑文本的原文记下来，便于对照为什么没命中。
                    f = open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/live_text.txt", "a")
                    f.write(repr(text)[:500] + _CN_NL)
                    f.close()
                elif not isinstance(text, (str, unicode)):
                    # 列表/元组形式的文本（Ren'Py 也允许把多行写成 list），一并记录。
                    try:
                        joined = u" ".join(x for x in text if isinstance(x, (str, unicode)))
                    except Exception:
                        joined = u""
                    if u"* " in joined or u"Inspirations" in joined or u"General" in joined:
                        f = open(r"__WORKSPACE__/scheherazade_cn/data/cn_dump/live_text.txt", "a")
                        f.write(u"LIST " + repr(text)[:500] + _CN_NL)
                        f.close()
            except Exception:
                pass
            _cn_prev_text_init(self, text, *args, **kwargs)

        _cn_tm.Text.__init__ = _cn_text_init_log
        _cn_tm._cn_textlog_patched = True

    def _cn_core(core):
        t = renpy.translation.translate_string(core)
        if t != core:
            return t
        p = _cn_pattern(core)
        if p is not None:
            return p
        if core.startswith(u"* "):
            inner = core[2:]
            t = renpy.translation.translate_string(inner)
            if t == inner:
                p = _cn_pattern(inner)
                if p is not None:
                    return u"* " + p
            else:
                return u"* " + t
        # 带冒号的标题（灵感名、障碍名等在列表里会加冒号）
        if core.endswith(u":") and len(core) > 2:
            t = _cn_core(core[:-1])
            if t is not None:
                return t + u"："
        pre = u""
        suf = u""
        mid = core
        while True:
            m = _cn_tag_l_re.match(mid)
            if not m:
                break
            pre += m.group(0)
            mid = mid[len(m.group(0)):]
        while True:
            m = _cn_tag_r_re.search(mid)
            if not m:
                break
            suf = m.group(0) + suf
            mid = mid[:m.start()]
        if mid != core:
            t = _cn_core(mid)
            if t is not None:
                return pre + t + suf
        return None

    def _cn_try_line(v):
        """单行文本的中文化：整行 → 去首尾空白 → 格式规则 → “* ” 前缀 → 剥标签再试。"""
        body = v.lstrip()
        lead = v[:len(v) - len(body)]
        trail = body[len(body.rstrip()):]
        core = body.strip()
        t = _cn_core(core)
        if t is not None:
            return lead + t + trail
        return None

    def _cn_translate_text(s):
        # 1) 整串命中优先：有些 strings 本身就是带换行的整块条目。
        t = renpy.translation.translate_string(s)
        if t != s:
            return t
        # 2) 长文本（日记、悬浮框、效果列表）：
        #    先按空行分段整段查表（日记每段是一条完整译文），
        #    该段不中再退回逐行处理（每行仍会走规则）。
        #    关键点：只要有一段命中就必须继续处理其他段，
        #    不能因为“整串变了”就提前返回，否则最后一段会漏翻。
        if _CN_NL in s:
            out = []
            changed = False
            for para in s.split(_CN_NL2):
                pt = renpy.translation.translate_string(para)
                if pt != para:
                    out.append(pt)
                    changed = True
                    continue
                lines = []
                for seg in para.split(_CN_NL):
                    lt = _cn_try_line(seg)
                    if lt is None:
                        lines.append(seg)
                    else:
                        changed = True
                        lines.append(lt)
                out.append(_CN_NL.join(lines))
            if changed:
                return _CN_NL2.join(out)
            return s
        lt = _cn_try_line(s)
        return lt if lt is not None else s
