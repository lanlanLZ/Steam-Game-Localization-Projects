# -*- coding: utf-8 -*-
"""Build work/ui_zh_all.json = full Chinese map for every ASAMU.int UI key.

Existing Chinese values are preserved verbatim from the live ASAMU.int; the
`NEW` dict below supplies translations for the 205 strings still in English.
`{NL}` is expanded to a literal backslash-n (the localization line break).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LOC = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\Localization\INT\ASAMU.int'
OUT = os.path.join(HERE, '..', 'work', 'ui_zh_all.json')

NEW = {
    # ---------------- GFxASAMUMenu ----------------
    'YesLabel': '是',
    'NoLabel': '否',
    'MoreLabel': '更多',
    'LessLabel': '更少',
    'ConfirmLabel': '确认',
    'CancelLabel': '取消',
    'MenuTitleGraphicsLabel': '画面选项',
    'MenuTitleInputLabel': '操作选项',
    'MenuTitleKeysLabel': '按键绑定',
    'MenuTitleControllerLabel': '手柄布局',
    'VersionLabel': '版本 v.',
    'VersionNumber': '5188',
    'GraphicsOptionsLabel': '画面选项',
    'InputOptionsLabel': '操作选项',
    'KeysOptionsLabel': '按键绑定',
    'ControllerOptionsLabel': '手柄布局',
    'masterAudioSliderLabel': '主音量',
    'soundAudioSliderLabel': '音效音量',
    'musicAudioSliderLabel': '音乐音量',
    'voiceAudioSliderLabel': '语音音量',
    'SubtitlesLabel': '字幕',
    'ResolutionsLabel': '分辨率',
    'ResolutionsPopupTitleLabel': '保留此分辨率？',
    'FullscreenPopupTitleLabel': '保留全屏？',
    'FOVLabel': '视野',
    'VSyncLabel': '垂直同步',
    'MotionBlurLabel': '动态模糊',
    'FullscreenLabel': '全屏',
    'BloomLabel': '泛光',
    'SpeedlinesLabel': '速度线',
    'GammaLabel': '伽马',
    'TextureLabel': '材质质量',
    'DetailLabel': '细节等级',
    'MSAALabel': 'MSAA',
    'MouseSensitivityLabel': '鼠标灵敏度',
    'ControllerSensitivityLabel': '手柄灵敏度',
    'MouseSmoothingLabel': '鼠标平滑',
    'InvertMouseLabel': '反转视角',
    'RumbleLabel': '手柄震动',
    'BeamColorLabel': '光束颜色',
    'GoatModeLabel': '山羊模式',
    'MidasModeLabel': '点金模式',
    'ParkourModeLabel': '特技模式',
    'MapWorkshopName': '工坊',
    'MapSanctuaryName': '圣所',
    'MapVillageName': '村庄',
    'MapDarkcaveName': '裂隙',
    'MapStarhavenName': '星港',
    'MapIcecaveName': '冰洞',
    'MapEpilogueName': '尾声',
    'KeybindForwardLabel': '向前移动',
    'KeybindBackwardLabel': '向后移动',
    'KeybindStrafeLeftLabel': '左平移',
    'KeybindStrafeRightLabel': '右平移',
    'KeybindRunLabel': '奔跑',
    'KeybindJumpLabel': '跳跃',
    'KeybindPowerjumpLabel': '蓄力跳',
    'KeybindGrappleLabel': '抓钩/互动',
    'KeybindHintLabel': '按下你想分配的按键，ESC 取消。',
    'KeybindMoveLabel': '移动',
    'KeybindLookLabel': '视角',
    'KeybindMenuLabel': '菜单',
    'KeybindRestartLabel': '快速重开',
    'KeybindTTRestartLabel': '重开计时挑战',
    'XboxStickLabel': '摇杆布局',
    'XboxStickLayoutLabels[0]': '常规',
    'XboxStickLayoutLabels[1]': '左撇子',
    'XboxButtonLabel': '按键布局',
    'XboxButtonLayoutLabels[0]': '常规',
    'XboxButtonLayoutLabels[1]': '反转',
    'TextureQualityLabels[0]': '低',
    'TextureQualityLabels[1]': '中',
    'TextureQualityLabels[2]': '高',
    'TextureQualityLabels[3]': '自定义',
    'DetailQualityLabels[0]': '低',
    'DetailQualityLabels[1]': '高',
    'MSAAOptionsLabels[0]': '关闭',
    'MSAAOptionsLabels[1]': '2x',
    'MSAAOptionsLabels[2]': '4X',
    'MSAAOptionsLabels[3]': '8X',

    # ---------------- GFxASAMUPauseMenu ----------------
    'MenuTitlePausedLabel': '已暂停',
    'RestartCheckpointLabel': '从最近检查点重开',
    'ReturnToMainMenuLabel': '返回主菜单',
    'RestartPopupTitleLabel': '返回检查点？',
    'ExitPopupTitleLabel': '退出到桌面？',
    'MainMenuPopupTitleLabel': '退出到主菜单？',
    'CollectablesLabel': '收集品',

    # ---------------- GFxASAMUPauseMenuTimeTrial ----------------
    'RestartTimeTrialLabel': '重开计时挑战',
    'RestartTimeTrialPopupTitleLabel': '重开计时挑战？',

    # ---------------- GFxASAMUMainMenu ----------------
    'MenuTitleTimeTrialLabel': '计时挑战',
    'MenuTitleOverwriteLabel': '覆盖存档',
    'MenuTitleASAMULabel': 'A Story About My Uncle',
    'LanguageTestmapLabel': '启动测试地图',
    'OverwritePopupTitleLabel': '覆盖存档？',
    'DesktopPopupTitleLabel': '退出到桌面？',
    'LanguagePopupTitleLabel': '更改语言？',
    # keep the original two-line popup layout
    'OverwritePopupDescriptionLabel': '确定要覆盖{NL}之前的存档吗？',
    'DesktopPopupDescriptionLabel': '确定要退出{NL}并返回桌面吗？',

    # ---------------- ASAMUHUD ----------------
    'Tutorial_UseMouse': '使用鼠标环顾四周',
    'Tutorial_UseWASD': '使用 #MOVE# 移动{NL}使用 #MOUSE# 环顾四周',
    'Tutorial_SpaceToJump': '按住 #SPACE# 跳跃',
    'Tutorial_PressShiftToRun': '按住 #SHIFT# 奔跑',
    'Tutorial_HoldRMBPowerjump': '按住 #RMB# 为战衣充能{NL}松开即可蓄力跳',
    'Tutorial_RelaseRMBWhileSprinting': '充能后于冲刺中松开 #RMB#{NL}即可蓄力跃',
    'Tutorial_GrappleCharged': '抓钩装置已充能',
    'Tutorial_HoldLMBToDrag': '瞄准并按住 #LMB#{NL}把你拉向目标区域',
    'Tutorial_MarkShowsWhere': '[MARK] 显示弗雷德叔叔曾经抓过的地方{NL}但几乎任何地方你都能抓',
    'Tutorial_CrosshairWillLightUp': '进入抓钩范围时{NL}[CROSSHAIR] 会亮起',
    'Tutorial_ReleaseLMBToFlyForward': '抓钩过程中松开 #LMB#{NL}你就能向前飞出',
    'Tutorial_LitOrbsIndicateGrapples': '亮起的 [GRAPPLE] 表示{NL}你还剩几次抓钩',
    'Tutorial_CombinePowerJumpGrapple': '结合蓄力跳与抓钩{NL}到达更高的地方',
    'Tutorial_CombinePowerLeapGrapple': '结合蓄力跃与抓钩{NL}可到达远处的区域',
    'Tutorial_MovingObject': '抓钩抓在移动物体上时{NL}你会跟着一起移动',
    'Tutorial_SecondPowercore': '你找到了第二个能量核心{NL}现在落地前可以抓两次',
    'Tutorial_ThirdPowercore': '你找到了第三个能量核心{NL}现在你有三次抓钩',
    'Tutorial_SpaceToRocketboots': '空中按 #SPACE#{NL}使用火箭靴',
    'Tutorial_PressToInteract': '按 #LMB# 互动',
    'Tutorial_GrappleFlowers': '抓钩花朵可将其点亮',
    'Tutorial_CollectableFound': '你找到了一个收集品！{NL}收集更多可获得解锁内容',
    'Tutorial_RocketbootsReminder': '稍后再启动火箭靴并瞄准平台上空{NL}就能飞得更远',
    'Tutorial_Crystals': '用一次抓钩消耗水晶{NL}补满你的抓钩',
    'Tutorial_Zoom': '按住 #RMB# 缩放',
    'Tutorial_ProgressSaved': '你的进度已保存',
    'Tutorial_UnlockedUnlockable': '你获得了新的解锁内容！{NL}在 选项 > 解锁内容 中开启它',

    # ---------------- ASAMUHUDMovie / TimeTrial ----------------
    'MouseLabel': '鼠标',
    'NewBestTimeLabel': '新最佳成绩！',
    'CurrentTimeLabel': '时间',
    'TargetTimeLabel': '目标',
    'BestTimeLabel': '你的最佳',
    'NoDiceLabel': '未达成',

    # ---------------- ASAMUSettingsManager ----------------
    'NoneLabel': '无',
    'XboxLabels[0]': '移动',
    'XboxLabels[1]': '视角',
    'XboxLabels[2]': '奔跑',
    'XboxLabels[3]': '跳跃',
    'XboxLabels[4]': '蓄力跳',
    'XboxLabels[5]': '抓钩/互动',
    'XboxLabels[6]': '菜单',
    'XboxLabels[7]': '快速重开',
    'SupportedLanguages[0]': '---',
    'SupportedLanguages[1]': '英语',
    'SupportedLanguages[2]': '德语',
    'SupportedLanguages[3]': '法语',
    'SupportedLanguages[4]': '意大利语',
    'SupportedLanguages[5]': '波兰语',
    'SupportedLanguages[6]': '---',
    'SupportedLanguages[7]': '西班牙语（BETA）',
    'SupportedLanguages[8]': '葡萄牙语（BETA）',
    'SupportedLanguages[9]': '巴西葡萄牙语（BETA）',
    'SupportedLanguages[10]': '土耳其语（BETA）',
    'SupportedLanguages[11]': '芬兰语（BETA）',
    'SupportedLanguages[12]': '捷克语（BETA）',
    'SupportedLanguages[13]': '斯洛伐克语（BETA）',
    'SupportedLanguages[14]': '荷兰语（BETA）',
    'SupportedLanguages[15]': '匈牙利语（BETA）',
    'SupportedLanguagesINT[0]': '---',
    'SupportedLanguagesINT[1]': '英语',
    'SupportedLanguagesINT[2]': '德语',
    'SupportedLanguagesINT[3]': '法语',
    'SupportedLanguagesINT[4]': '意大利语',
    'SupportedLanguagesINT[5]': '波兰语',
    'SupportedLanguagesINT[6]': '---',
    'SupportedLanguagesINT[7]': '西班牙语',
    'SupportedLanguagesINT[8]': '葡萄牙语',
    'SupportedLanguagesINT[9]': '巴西葡萄牙语',
    'SupportedLanguagesINT[10]': '土耳其语',
    'SupportedLanguagesINT[11]': '芬兰语',
    'SupportedLanguagesINT[12]': '捷克语',
    'SupportedLanguagesINT[13]': '斯洛伐克语',
    'SupportedLanguagesINT[14]': '荷兰语',
    'SupportedLanguagesINT[15]': '匈牙利语',

    # ---------------- GFxASAMUWorkshopMonitor ----------------
    'WelcomeLabel': '欢迎来到',
    'LeverLabel': '拉下拉杆以发射',
    'StartingLabel': '启动中',
    'InitializingLabel': '初始化中',
    'FindingLabel': '正在寻找目标',
    'FoundLabel': '已找到目标',
    'OpeningLabel': '开启穹顶',

    # ---------------- GFxASAMUCredits ----------------
    'PressESCLabel': '按住 [ESC] 跳过',
    'CrewLabel': '制作团队',
    'ArtistLabel': '美术',
    'HRManagerLabel': '人事经理',
    'WriterLabel': '编剧',
    'CharacterArtistLabel': '角色美术',
    'ProgrammerLabel': '程序',
    'UILabel': '界面',
    'SoundDesignLabel': '音效设计',
    'ComposerLabel': '作曲',
    'DesignLabel': '设计',
    'ProjectManagerLabel': '项目经理',
    'LeadArtistLabel': '美术主管',
    'LeadAnimatorLabel': '动画主管',
    'VoiceActorLabel': '配音',
    'NarratorLabel': '旁白',
    'UncleLabel': '弗雷德叔叔',
    'DaughterLabel': '女儿',
    'HandAnimatorLabel': '手部动画',
    'AdditionalAnimationLabel': '附加动画',
    'AdditionalAssetsLabel': '附加素材',
    'TrailersLabel': '预告片',
    'TranslationsLabel': '翻译',
    'TranslationLabel': '翻译',
    'SpecialThanksLabel': '特别感谢',
    'PlaytestersLabel': '试玩人员',
    'CSSThanksLabel': '感谢所有帮助这款游戏问世的人',
    'FriendsLabel': '致我们的朋友、家人与所爱之人',
    'FriendsThanksLabel': '感谢这段时间以来的所有支持',
}


def read_int(path):
    raw = open(path, 'rb').read()
    bom = raw.startswith(b'\xff\xfe')
    return (raw[2:] if bom else raw).decode('utf-16-le'), bom


def parse(text):
    cur, sec = {}, None
    for line in text.split('\n'):
        m = re.match(r'^\s*\[(.+?)\]\s*$', line)
        if m:
            sec = m.group(1)
            continue
        m = re.match(r'^\s*([A-Za-z0-9_\[\]]+)="(.*)"\s*$', line)
        if m:
            cur[m.group(1)] = m.group(2)
    return cur


def main():
    text, _ = read_int(LOC)
    cur = parse(text)
    en = json.load(open(os.path.join(HERE, '..', 'work', 'strings_en.json'), encoding='utf-8'))
    keys = [x['key'] for x in en['ui'] if x['file'] == 'ASAMU.int']

    def cjk(s):
        return any('\u4e00' <= c <= '\u9fff' for c in s)

    enmap0 = {x['key']: x['value'].strip('"') for x in en['ui'] if x['file'] == 'ASAMU.int'}
    out, kept, fresh = {}, 0, 0
    unresolved = []
    for k in keys:
        old = cur.get(k)
        if k in NEW:
            v = NEW[k].replace('{NL}', '\\n')
            out[k] = v
            fresh += 1
        elif old is not None and (cjk(old) or old != enmap0.get(k)):
            out[k] = old
            kept += 1
        else:
            unresolved.append((k, old))
    if unresolved:
        print('UNRESOLVED:')
        for k, v in unresolved:
            print(' ', k, '=', v)
        sys.exit(1)

    # every key present, no ASCII-only leftovers except whitelisted
    left = [k for k, v in out.items() if not cjk(v)]
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('total=%d kept=%d new=%d -> %s' % (len(out), kept, fresh, OUT))
    print('non-CJK values (%d): %s' % (len(left), left))
    # sanity: placeholder / escape equality against English source
    enmap = {x['key']: x['value'].strip('"') for x in en['ui'] if x['file'] == 'ASAMU.int'}
    bad = []
    for k, v in out.items():
        ev = enmap.get(k, '')
        p1 = re.findall(r'\[[A-Z0-9_ ]+\]|#[A-Z0-9_]+#|%[sd]|\\n', ev)
        p2 = re.findall(r'\[[A-Z0-9_ ]+\]|#[A-Z0-9_]+#|%[sd]|\\n', v)
        if sorted(p1) != sorted(p2):
            bad.append((k, p1, p2))
    if bad:
        print('PLACEHOLDER MISMATCH (%d):' % len(bad))
        for k, p1, p2 in bad:
            print(' ', k, '|EN:', p1, '|ZH:', p2)
    else:
        print('placeholders OK')


if __name__ == '__main__':
    main()
