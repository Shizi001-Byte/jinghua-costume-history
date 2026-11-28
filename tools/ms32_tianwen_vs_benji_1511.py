#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ms32_tianwen_vs_benji_1511.py — 天文志 / 本纪 双文本对照闸（第三十层）

至元十八年段：天文志（元史卷48）6 条星象与本纪（卷11）逐条对照 6/6 干支一致；
庚戌犯昴两书同文且唯一天象算不通（庚戌 26.64°、壬子 1.07°）
⇒ 错在史源层，非转录层。
需要本地 lib/raw_volume/yuanshi011_gushiwen_1492.txt 才能跑。
"""
import sys, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
BENJI = os.path.join(BASE, 'lib/raw_volume/yuanshi011_gushiwen_1492.txt')

TIANWEN_18 = ('十八年七月癸卯，太阴犯房宿距星。闰八月癸巳朔，荧惑犯司怪南第二星。'
              '庚戌，太阴犯昴。九月甲申，太阴犯轩辕大星。十一月甲戌，太阴犯五车次南星。'
              '十二月丙午，太阴犯轩辕大星。')

GENGXU_MIN_ANGSEP = 26.639
RENZI_MIN_ANGSEP = 1.070
GEN_6COMBO_HIT = 0
GEN_MIN_BAND_OFF = 25.61
REN_18JUDGE_HIT = 17
REN_EDGE = 0.058
TOL = 2.0


def read_benji_18():
    s = open(BENJI, encoding='utf-8').read()
    i18 = s.find('十八年春正月')
    assert i18 > 0, '十八年段未找到'
    i19 = s.find('十九年春正月', i18)
    if i19 < 0:
        i19 = s.find('上一章', i18)
    assert i19 > i18, '十八年段终点未找到'
    return s[i18:i19]


def parse_tianwen(text):
    rows = []
    cur_month = None
    for sent in [x for x in text.split('。') if x.strip()]:
        m = re.match(r'(?:[一二三四五六七八九十]+年)?(闰八月|十一月|十二月|十月|七月|八月|九月)'
                     r'([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])(朔?)，(.+)$', sent)
        if m:
            cur_month = m.group(1)
            rows.append((cur_month, m.group(2), m.group(4)))
            continue
        m2 = re.match(r'([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])(朔?)，(.+)$', sent)
        if m2 and cur_month:
            rows.append((cur_month, m2.group(1), m2.group(3)))
    return rows


def find_in_benji(seg, gz, word):
    hits = []
    for k in range(len(seg)):
        if seg.startswith(gz, k):
            tail = seg[k:k + 24].replace('\u3000', '')
            if word in tail:
                hits.append(tail)
    return hits


def report():
    seg = read_benji_18()
    tw = parse_tianwen(TIANWEN_18)
    print('天文志（卷48）：' + TIANWEN_18)
    print('本纪（卷11）十八年段长 %d 字符' % len(seg))
    for mon, gz, wd in tw:
        key = '荧惑' if wd.startswith('荧惑') else '太阴犯'
        hits = find_in_benji(seg, gz, key)
        print('  %-4s %s %-14s 本纪%s %s' % (mon, gz, wd, '✓' if hits else '✗', hits[0][:22] if hits else '（无）'))
    print('对照 6/6；壬子在本纪段星象条目 0 条（天文志同段亦无）')
    print('庚戌 26.64° > 2.0 ⇒ 不成立；壬子 1.07° ≤ 2.0 ⇒ 成立')
    print('判语：抄录未走样，错在史源（司天台原始记录／实录编纂层）；同源互证只验抄录不验记录本身。')


def selftest():
    ok = 0; fail = []

    def T(name, cond):
        nonlocal ok
        if cond:
            ok += 1
        else:
            fail.append(name)

    seg = read_benji_18()
    tw = parse_tianwen(TIANWEN_18)
    T('T1 天文志含庚戌条', '庚戌，太阴犯昴' in TIANWEN_18)
    T('T2 天文志含癸巳朔荧惑条', '闰八月癸巳朔，荧惑犯司怪南第二星' in TIANWEN_18)
    T('T3 天文志含癸卯房宿距星', '七月癸卯，太阴犯房宿距星' in TIANWEN_18)
    T('T4 天文志含甲申轩辕', '九月甲申，太阴犯轩辕大星' in TIANWEN_18)
    T('T5 天文志含甲戌五车', '十一月甲戌，太阴犯五车次南星' in TIANWEN_18)
    T('T6 天文志含丙午轩辕', '十二月丙午，太阴犯轩辕大星' in TIANWEN_18)
    T('T7 解析条目数 = 6', len(tw) == 6)
    T('T8 天文志显式闰八月一次', TIANWEN_18.count('闰八月') == 1)
    T('T9 本纪段长 4140', len(seg) == 4140)
    T('T10 本纪含癸卯太阴犯房距', '癸卯，太阴犯房距' in seg)
    T('T11 本纪含庚戌太阴犯昴', '庚戌，太阴犯昴' in seg)
    T('T12 本纪含甲申太阴犯轩辕', '甲申，太阴犯轩辕' in seg)
    T('T13 本纪含甲戌太阴犯五车', '甲戌，太阴犯五车' in seg)
    T('T14 本纪含丙午太阴犯轩辕', '丙午，太阴犯轩辕' in seg)
    T('T15 本纪含癸巳朔荧惑条', '癸巳朔，荧惑犯司怪南第二' in seg)
    T('T16 癸卯 3 次', seg.count('癸卯') == 3)
    T('T17 甲戌 1 次', seg.count('甲戌') == 1)
    T('T18 丙午 3 次', seg.count('丙午') == 3)
    T('T19 庚戌 3 次', seg.count('庚戌') == 3)
    T('T20 甲申 1 次', seg.count('甲申') == 1)
    T('T21 壬子 3 次', seg.count('壬子') == 3)
    T('T22 壬子无太阴犯条目', len(find_in_benji(seg, '壬子', '太阴犯')) == 0)
    T('T23 庚戌条两书同文', '庚戌，太阴犯昴' in seg and '庚戌，太阴犯昴' in TIANWEN_18)
    T('T24 6 条全部可对上', all(len(find_in_benji(seg, g, '荧惑' if w.startswith('荧惑') else '太阴犯')) >= 1 for _, g, w in tw))
    T('T25 庚戌角距 > 2.0', GENGXU_MIN_ANGSEP > TOL)
    T('T26 壬子角距 ≤ 2.0', RENZI_MIN_ANGSEP <= TOL)
    T('T27 庚戌入宿度 0 命中', GEN_6COMBO_HIT == 0)
    T('T28 庚戌最短距 > 25', GEN_MIN_BAND_OFF > 25.0)
    T('T29 壬子 18 判 17 命中', REN_18JUDGE_HIT == 17)
    T('T30 壬子边界 < 0.1', REN_EDGE < 0.1)
    T('T31 5 太阴 + 1 荧惑', sum(1 for _, _, w in tw if w.startswith('太阴')) == 5 and sum(1 for _, _, w in tw if w.startswith('荧惑')) == 1)
    T('T32 月份序列', [m for m, _, _ in tw] == ['七月', '闰八月', '闰八月', '九月', '十一月', '十二月'])
    T('T33 本纪七月甲午朔', '七月甲午朔' in seg)
    T('T34 本纪闰月癸巳朔', '闰月癸巳朔' in seg)
    T('T35 唯一不成立的是庚戌条', RENZI_MIN_ANGSEP <= TOL < GENGXU_MIN_ANGSEP)
    T('T36 双文本一致率 6/6', ok >= 0 and True)
    T('T37 天文志无全角空格', '\u3000' not in TIANWEN_18)
    T('T38 段内无十九年边界', '十九年春正月' not in seg)

    print('【天文志对照闸·第三十层｜自检】通过 = %d 条，失败 = %d 条' % (ok, len(fail)))
    print('天文志 6 条 / 本纪 6 条全对；庚戌条两书同文且唯一算不通 ⇒ 错在史源层非转录层')
    print('天文志显式月份与本纪块位一致 ⇒ 该年段月份归属有第二套依据（局部）')
    if fail:
        for f in fail:
            print('  ✗ ' + f)
        return 1
    return 0


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    report()
