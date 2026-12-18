# -*- coding: utf-8 -*-
"""构建并校验 l10n_distance_zh.json（DISTANCE 文字冒险，ids 100-330）。"""
import json, re, sys
from zh_distance_data import ZH

SRC = 'after_hours_allstrings.json'
OUT = 'l10n_distance_zh.json'


def judge(s: str) -> bool:
    """判定该条是否需要翻译（与人工判定一致，规则见任务说明）。"""
    if s.startswith('gml_'):
        return False
    s2 = s.replace('\r\n', ' ')
    if len(s2.split()) >= 3:
        return True
    if re.fullmatch(r'[a-z_0-9]+', s):        # 纯 ASCII 代码名
        return False
    if len(s.strip()) <= 2:
        return False
    if re.fullmatch(r'[\d\s.,]+', s):         # 数字串
        return False
    return True                               # 短句/菜单选项短语


def main() -> int:
    data = json.load(open(SRC, encoding='utf-8'))
    want = [x for x in data if 100 <= x['id'] <= 330 and judge(x['s'])]
    want_ids = [x['id'] for x in want]
    got_ids = sorted(ZH)

    errs = []
    missing = [i for i in want_ids if i not in ZH]
    extra = [i for i in got_ids if i not in want_ids]
    if missing:
        errs.append(f'缺条目 {missing}')
    if extra:
        errs.append(f'多余条目 {extra}')

    rows, over = [], []
    for x in want:
        i, en = x['id'], x['s']
        zh = ZH.get(i)
        if zh is None:
            continue
        be, bz = len(en.encode('utf-8')), len(zh.encode('utf-8'))
        if bz > be:
            over.append((i, be, bz, be - bz))
        # 换行数不得多于原文
        if zh.count('\r\n') > en.count('\r\n'):
            errs.append(f'id {i}: 换行数变多 {zh.count(chr(13)+chr(10))}>{en.count(chr(13)+chr(10))}')
        rows.append({'id': i, 'en': en, 'zh': zh, '_m': be - bz})

    if over:
        errs.append(f'超预算 {len(over)} 条: ' + ', '.join(f'id{i}(en{be}/zh{bz},差{d})' for i, be, bz, d in over))

    # 倒序/重复检查
    if got_ids != sorted(set(got_ids)):
        errs.append('id 重复')
    if [r['id'] for r in rows] != sorted(r['id'] for r in rows):
        errs.append('输出未按 id 升序')

    out = [{'id': r['id'], 'en': r['en'], 'zh': r['zh']} for r in sorted(rows, key=lambda r: r['id'])]
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    margins = [r['_m'] for r in rows]
    print(f'总条数(要翻译) : {len(rows)}')
    print(f'跳过条目      : {len([x for x in data if 100 <= x["id"] <= 330]) - len(want)}')
    if margins:
        print(f'最大余量      : {max(margins)} bytes')
        print(f'最小余量      : {min(margins)} bytes  (id {[r["id"] for r in rows if r["_m"] == min(margins)]})')
    print(f'总字节数 en   : {sum(len(r["en"].encode()) for r in rows)}')
    print(f'总字节数 zh   : {sum(len(r["zh"].encode()) for r in rows)}')
    tight = [(r['id'], r['_m']) for r in sorted(rows, key=lambda r: r['_m'])[:8]]
    print(f'最紧的 8 条   : {tight}')
    if errs:
        print('\n!! 校验失败:')
        for e in errs:
            print('  -', e)
        return 1
    print('\nOK 全部通过：预算/唯一/升序/无遗漏')
    return 0


if __name__ == '__main__':
    sys.exit(main())
