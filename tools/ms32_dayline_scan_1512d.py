#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1512d · 换日阈值两批对照闸（第三十四层）

1512c 判定：卷十一 17/18 年 12 块可由「单一换日阈值 T」解释，T ∈ (04:51, 08:25]。
本轮用卷十二 19 年 9 块（第一手原文 lib/raw_volume/yuanshi012_gushiwen_1496.txt）做外部检验，
结论：两批给出互不相交的 T 区间 ⇒ 单参数模型只在 17/18 年那一批内成立，不是全卷口径。

口径（与 1508 syzygies 完全一致，勿改）：
    jd_ut_bj = new_moon_jde(k) - DT/86400 + 8/24
    jdn      = floor(jd_ut_bj + 0.5)
    h 分钟   = (jd_ut_bj - jdn + 0.5) * 24 * 60
DT=700.0（与 1508 同，勿改；改则全部时刻位移，1512c 结论随之失效）

卷十二 19 年 9 块定位法（本轮建立，可复用）：
    建子：春正月≈公历 11-12 月起算；用「块序 + 29/30 日递推 + 干支校验」三重锁定。
    仅按干支扫全表会串月（干支 60 环重演），本轮已实测踩坑（旧律 1508 已记，行为未跟上）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ms32_astro_syzygy_1508 as M
import ms32_dayline_1512c as D

DT = 700.0
GZ = '甲乙丙丁戊己庚辛壬癸'
ZHI = '子丑寅卯辰巳午未申酉戌亥'

def gz(j):
    return GZ[(j + 18) % 10] + ZHI[(j + 18) % 12]

def gzno(j):
    return (j + 18) % 60

NO = dict((gz(i), (i + 18) % 60) for i in range(60))

B12 = [
    ('十九年春正月', 2189319, '壬戌'),
    ('二月',       2189349, '辛卯'),
    ('三月',       2189378, '辛酉'),
    ('五月',       2189437, '己未'),
    ('六月',       2189466, '己丑'),
    ('秋七月',     2189496, '戊午'),
    ('八月',       2189525, '丁亥'),
    ('九月',       2189554, '丁巳'),
    ('冬十月',     2189584, '丁亥'),
]

def hm(jdn):
    for k in range(-8970, -8815):
        jde = M.new_moon_jde(k)
        b = jde - DT / 86400.0 + 8.0 / 24.0
        j = int(b + 0.5)
        if j == jdn:
            return (b - j + 0.5) * 24 * 60
    return None

def fmt(m):
    return '{:02d}:{:04.1f}'.format(int(m // 60), m % 60)

def rel(jdn, g):
    if (jdn + 18) % 60 == NO[g]:
        return '0'
    if (jdn + 1 + 18) % 60 == NO[g]:
        return '59'
    return 'X'

def rows12():
    out = []
    for nm, jdn, g in B12:
        out.append((nm, jdn, hm(jdn), g, gz(jdn), rel(jdn, g)))
    return out

def rows1718():
    def m2(s):
        h, mi = s.split(':')
        return int(h) * 60 + int(mi)
    return [(y, mname, jdn, m2(t), g, D.d0(jdn, g)) for y, mname, g, jdn, t in D.BLOCKS]

def interval(rows, relidx, tidx):
    dang = [r[tidx] for r in rows if str(r[relidx]) == '0']
    ci = [r[tidx] for r in rows if str(r[relidx]) == '59']
    if any(str(r[relidx]) == 'X' for r in rows):
        raise ValueError('有块既非当日也非次日')
    return max(dang), min(ci)

def hits(T, items):
    ok = 0
    for jdn, t, g in items:
        pred = jdn + 1 if t >= T else jdn
        if gzno(pred) == NO[g]:
            ok += 1
    return ok

def report():
    r12 = rows12()
    r1718 = rows1718()
    print('=== 卷十二 十九年 9 块（第一手：卷十二原文）===')
    for nm, jdn, t, g, real, r in r12:
        tag = '当日' if r == '0' else ('次日' if r == '59' else '不符')
        print('  ' + nm.ljust(12) + ' JDN ' + str(jdn) + '  ' + fmt(t)
              + '  实历 ' + real + '  原文 ' + g + '  -> ' + tag)
    i12 = interval(r12, 5, 2)
    i1718 = interval(r1718, 5, 3)
    print()
    print('卷十二 19 年：当日组 max ' + fmt(i12[0]) + '，次日组 min ' + fmt(i12[1])
          + ' => T in (' + fmt(i12[0]) + ', ' + fmt(i12[1]) + ']')
    print('卷十一 17/18 年：当日组 max ' + fmt(i1718[0]) + '，次日组 min ' + fmt(i1718[1])
          + ' => T in (' + fmt(i1718[0]) + ', ' + fmt(i1718[1]) + ']  （1512c）')
    lo = max(i12[0], i1718[0])
    hi = min(i12[1], i1718[1])
    if lo > hi:
        print('两区间交集：空（下界 ' + fmt(lo) + ' > 上界 ' + fmt(hi) + '）')
    else:
        print('两区间交集：非空 ' + fmt(lo) + '..' + fmt(hi))
    it1 = [(jdn, t, g) for _, _, jdn, t, g, _ in r1718]
    it2 = [(jdn, t, g) for _, jdn, t, g, _, _ in r12]
    b1 = [T for T in range(1441) if hits(T, it1) == len(it1)]
    b2 = [T for T in range(1441) if hits(T, it2) == len(it2)]
    both = [T for T in range(1441) if hits(T, it1) == len(it1) and hits(T, it2) == len(it2)]
    print('T 全扫（0-1440 分钟）：17/18 全中 ' + str(len(b1)) + ' 个；19 全中 ' + str(len(b2))
          + ' 个；两批同时全中 ' + str(len(both)) + ' 个')
    print('判语：一个参数能各自拟合，但合起来区间不相交 —— 破在「两批不是同一口径」，不是某条错。')

def selftest():
    ok = 0
    bad = []

    def chk(name, cond, info=''):
        nonlocal ok
        if cond:
            ok += 1
        else:
            bad.append(name + ' ' + str(info))

    r12 = rows12()
    chk('19年块数=9', len(r12) == 9, len(r12))
    for nm, jdn, t, g, real, r in r12:
        chk('19年 ' + nm + ' 时刻非空', t is not None, t)
        chk('19年 ' + nm + ' JDN干支=' + real, gz(jdn) == real, real)
        chk('19年 ' + nm + ' 相对日合法', r in ('0', '59'), r)
    i12 = interval(r12, 5, 2)
    chk('19年下界11:22', abs(i12[0] - 682.7) < 0.2, i12[0])
    chk('19年上界15:11', abs(i12[1] - 911.1) < 0.2, i12[1])
    r1718 = rows1718()
    chk('17/18块数=12', len(r1718) == 12, len(r1718))
    i1718 = interval(r1718, 5, 3)
    chk('17/18下界04:51', i1718[0] == 291, i1718[0])
    chk('17/18上界08:25', i1718[1] == 505, i1718[1])
    chk('交集为空', max(i12[0], i1718[0]) > min(i12[1], i1718[1]))
    chk('两区间完全分离', i12[1] < i1718[0] or i12[0] > i1718[1])
    it1 = [(jdn, t, g) for _, _, jdn, t, g, _ in r1718]
    it2 = [(jdn, t, g) for _, jdn, t, g, _, _ in r12]
    b1 = [T for T in range(1441) if hits(T, it1) == len(it1)]
    b2 = [T for T in range(1441) if hits(T, it2) == len(it2)]
    both = [T for T in range(1441) if hits(T, it1) == len(it1) and hits(T, it2) == len(it2)]
    chk('17/18有全中解', len(b1) > 0, len(b1))
    chk('19有全中解', len(b2) > 0, len(b2))
    chk('两批同时全中=0', len(both) == 0, both[:3])
    chk('17/18解范围(291,505]', b1[0] == 292 and b1[-1] == 505, (b1[0], b1[-1]))
    chk('19解范围[683,911]', b2[0] == 683 and b2[-1] == 911, (b2[0], b2[-1]))
    chk('两解间距>100分钟', b2[0] - b1[-1] > 100, b2[0] - b1[-1])
    chk('19当日4条', sum(1 for r in r12 if r[5] == '0') == 4)
    chk('19次日5条', sum(1 for r in r12 if r[5] == '59') == 5)
    chk('17/18当日3条', sum(1 for r in r1718 if str(r[5]) == '0') == 3)
    chk('17/18次日9条', sum(1 for r in r1718 if str(r[5]) == '59') == 9)
    chk('总样本21条', len(r12) + len(r1718) == 21)
    print('【换日阈值两批对照闸·第三十四层｜自检】通过 = ' + str(ok) + ' 条，失败 = ' + str(len(bad)) + ' 条')
    for b in bad:
        print('   X ' + b)
    if bad:
        sys.exit(2)
    print('判语一：卷十一 12 块 => T in (04:51, 08:25]；卷十二 9 块 => T in (11:22, 15:11]；交集空')
    print('判语二：两批同时全中的 T = 0 个 => 单参数模型只在 17/18 年那一批内成立，不是全卷口径')
    print('判语三：1512c「换日线是一个参数」须再降一档——阶段性局部拟合，不是卷级结论')

if __name__ == '__main__':
    if '--selftest' in sys.argv:
        selftest()
    else:
        report()
