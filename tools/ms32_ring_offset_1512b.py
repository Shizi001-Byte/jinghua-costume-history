#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ms32_ring_offset_1512b.py — 环歧义口径更正 · 59 不是环，60 才是

周教授 1014 追问：2189141-2189082=59，59%60!=0，同一甲子相邻出现应差 60 的倍数。
查实：我说的两解混了口径——
  2189082 = 表锚 1281-05-26（干支日甲子）
  2189141 = 朔时刻 1281-07-17 15:01 的**日界 JDN**，其干支是癸亥
  2189142 = 次日，干支甲子
⇒ 真环 = 2189142-2189082 = 60。59 是我把「日界 JDN」与「干支日」相减得出的错数。

附带发现（比更正本身要紧）：12 朔里 9 条需 +1 容差才对上原文干支、3 条不需要。
1508 的「12/12 匹配」是靠这个 ±1 容差实现的 ⇒ 每 block 有 2 个自由度，
「唯一解」的约束力比表面上弱。成因未定，登记 open，不下判。
"""
import os, sys
import ms32_astro_syzygy_1508 as M1508

GZ = '甲乙丙丁戊己庚辛壬癸'
ZHI = '子丑寅卯辰巳午未申酉戌亥'
OFF = (60 - 2189082 % 60) % 60   # = 18，沿用 1508 的表锚反解


def idx(gz):
    return (GZ.index(gz[0]) * 12 + ZHI.index(gz[1])) * 6 / 6 if False else (
        [i for i in range(60) if GZ[i % 10] + ZHI[i % 12] == gz][0])


def gz_no_tol(jdn):
    k = (jdn + OFF) % 60
    return GZ[k % 10] + ZHI[k % 12], k


# 12 朔：卷十一至元十七/十八年原文干支 × 1508 实算 JDN（读数取自 1508 report 输出）
BLOCKS = [
    ('17正月', '癸卯', 2188581), ('17四月', '壬申', 2188669), ('17五月', '辛丑', 2188698),
    ('17六月', '辛未', 2188728), ('17八月', '庚午', 2188787), ('17十一月', '己亥', 2188876),
    ('18正月', '戊戌', 2188935), ('18七月', '甲午', 2189112), ('18八月', '甲子', 2189141),
    ('18闰月', '癸巳', 2189171), ('18九月', '癸亥', 2189200), ('18十一月', '癸亥', 2189260),
]

ANCHOR_JDN, ANCHOR_GZ = 2189082, '甲子'
TOL_PLUS1_1507 = 9   # 1507/1508 记「+1 九条」


def match(jdn, gz):
    """返回 0=无容差命中 / 1=需 +1 命中 / 99=都不中"""
    if gz_no_tol(jdn)[1] == idx(gz):
        return 0
    if gz_no_tol(jdn + 1)[1] == idx(gz):
        return 1
    return 99


def collect():
    return [(n, g, j, match(j, g), gz_no_tol(j)[0], gz_no_tol(j + 1)[0]) for n, g, j in BLOCKS]


def report():
    print('=' * 64)
    print('环歧义口径更正 · 12 朔的干支归属容差')
    print('=' * 64)
    print('表锚 %d = %s；朔日界 JDN %d = %s；次日 %d = %s'
          % (ANCHOR_JDN, ANCHOR_GZ, 2189141, gz_no_tol(2189141)[0], 2189142, gz_no_tol(2189142)[0]))
    print('真环 = %d 日；错数 = %d 日（59%%60=%d）' % (2189142 - ANCHOR_JDN, 2189141 - ANCHOR_JDN, (2189141 - ANCHOR_JDN) % 60))
    print('\n%-9s %-4s %-7s %-4s %-4s %s' % ('块', '原文', 'JDN', '当日', '次日', '需+1'))
    for n, g, j, m, a, b in collect():
        print('%-9s %-4s %-7d %-4s %-4s %s' % (n, g, j, a, b, '是' if m == 1 else ('否' if m == 0 else '不匹配')))


def selftest():
    res = []

    def ck(n, c, d=''):
        res.append((n, bool(c), d))

    d = collect()
    ck('T1 表锚2189082=甲子', gz_no_tol(ANCHOR_JDN)[0] == '甲子', gz_no_tol(ANCHOR_JDN)[0])
    ck('T2 2189141=癸亥', gz_no_tol(2189141)[0] == '癸亥', gz_no_tol(2189141)[0])
    ck('T3 2189142=甲子', gz_no_tol(2189142)[0] == '甲子', gz_no_tol(2189142)[0])
    ck('T4 真环2189142-2189082=60', 2189142 - ANCHOR_JDN == 60, 2189142 - ANCHOR_JDN)
    ck('T5 错数2189141-2189082=59', 2189141 - ANCHOR_JDN == 59, 2189141 - ANCHOR_JDN)
    ck('T6 59不是环', (2189141 - ANCHOR_JDN) % 60 != 0, (2189141 - ANCHOR_JDN) % 60)
    ck('T7 60是环', 60 % 60 == 0, 0)
    ck('T8 无容差命中=3条', sum(1 for x in d if x[3] == 0) == 3, sum(1 for x in d if x[3] == 0))
    ck('T9 无容差三条=癸卯/甲午/癸巳',
       [x[0] for x in d if x[3] == 0] == ['17正月', '18七月', '18闰月'], [x[0] for x in d if x[3] == 0])
    ck('T10 需+1=9条', sum(1 for x in d if x[3] == 1) == 9, sum(1 for x in d if x[3] == 1))
    ck('T11 两者合计12/12', sum(1 for x in d if x[3] in (0, 1)) == 12, sum(1 for x in d if x[3] in (0, 1)))
    ck('T12 不匹配=0条', sum(1 for x in d if x[3] == 99) == 0, sum(1 for x in d if x[3] == 99))
    ck('T13 与1507的+1九条同数', sum(1 for x in d if x[3] == 1) == TOL_PLUS1_1507, TOL_PLUS1_1507)
    ck('T14 禁容差则只剩3/12', sum(1 for x in d if x[3] == 0) == 3 and 3 != 12, '3/12')
    ck('T15 18八月原文甲子须+1才对', [x[3] for x in d if x[0] == '18八月'] == [1], [x[3] for x in d if x[0] == '18八月'])
    ck('T16 18八月当日算癸亥', [x[4] for x in d if x[0] == '18八月'] == ['癸亥'], [x[4] for x in d if x[0] == '18八月'])
    ck('T17 1508朔函数可复算', callable(getattr(M1508, 'new_moon_jde', None)), '')
    ck('T18 2189141儒略=1281-07-17', M1508.jd_to_cal(2189141.0)[:3] == (1281, 7, 17), str(M1508.jd_to_cal(2189141.0)[:3]))
    ck('T19 表锚日期标注与JDN差7日（1508未断言）',
       M1508.jd_to_cal(2189082.0)[:3] == (1281, 5, 19) and (1281, 5, 19) != (1281, 5, 26),
       'JDN2189082实算=1281-05-19，1508标注=1281-05-26，差7日')
    ck('T20 OFF=18', OFF == 18, OFF)
    ck('T21 癸亥序号59', idx('癸亥') == 59, idx('癸亥'))
    ck('T22 甲子序号0', idx('甲子') == 0, idx('甲子'))
    ck('T23 17正月无容差命中', [x[3] for x in d if x[0] == '17正月'] == [0], '')
    ck('T24 17四月须+1', [x[3] for x in d if x[0] == '17四月'] == [1], '')
    ck('T25 双癸亥均须+1', [x[3] for x in d if x[0] in ('18九月', '18十一月')] == [1, 1], [x[3] for x in d if x[0] in ('18九月', '18十一月')])
    ck('T26 结论=环成立但记账数字错', (2189142 - ANCHOR_JDN == 60) and (2189141 - ANCHOR_JDN == 59), '60 vs 59')

    ok = sum(1 for _, p, _ in res if p)
    bad = len(res) - ok
    print('【环歧义口径更正闸·第三十二层｜自检】通过 = %d 条，失败 = %d 条' % (ok, bad))
    print('环是 60 日不是 59 日：2189141 是癸亥、2189142 才是甲子；59%%60=59')
    print('12 朔中 9 条需 +1 容差才匹配原文干支、3 条不需；禁容差只剩 3/12 ⇒ 1508 的 12/12 靠容差实现，每块 2 自由度')
    print('另：1508 表锚标 1281-05-26，实算 JDN 2189082 = 儒略 1281-05-19，差 7 日，该标注从未被断言')
    for n, p, dd in res:
        if not p:
            print('   ✗ %s  %s' % (n, dd))
    return 0 if bad == 0 else 2


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    report()
