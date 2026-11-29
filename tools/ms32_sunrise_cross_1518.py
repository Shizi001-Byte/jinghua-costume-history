#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第 1518 轮：把「日出分作界」这个候选拿到第二个样本集（卷十二十九年段 9 块）上做外样本检验。

问题：1517 里日出界在卷十一 17/18 年 12 块上 12/12 全中，但它与固定晨界分不开。
换法：不再找决定性样本（卷十一 12 块里没有），而是问「这个界能不能走出卷十一」——
      若同一部授时历的卷十二 19 年段也用日出界，9 块应同样全中；若成片失败，则日出界的适用范围只到卷十一。

判据（与 1517 完全一致，不改参数）：朔时 >= 当日日出分 ⇒ 记次日（d0=59），否则当日（d0=0）。
19 批时刻与文中落点取自 round_notes['1512'/'1512d'] 的锁定值（真朔、北京时、分钟）。
"""
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ms32_sunrise_bound_1517 as S

S17 = S.rows()   # (年, 月, 干支, t_min, 日出min, d0库, d0模型, hit, 余量)

# 卷十二 十九年段 9 块：(标签, jdn, 朔时分钟, 文中落点 d0)
B19 = [
    ('十九年正月', 2189319, 1123.5, 59),
    ('二月',       2189349,  484.7,  0),
    ('三月',       2189378, 1134.9, 59),
    ('五月',       2189437,  644.6,  0),
    ('六月',       2189466, 1060.3, 59),
    ('秋七月',     2189496,   92.1,  0),
    ('八月',       2189525,  682.7,  0),
    ('九月',       2189554, 1432.4, 59),
    ('冬十月',     2189584,  911.1, 59),
]


def m2hm(x):
    """分钟 -> hh:mm。注意 fen_to_hm 吃的是万分制，19 批这里存的是分钟，不能混用。"""
    v = int(round(x))
    return '{:02d}:{:02d}'.format(v // 60, v % 60)


def pred(t_min, sunrise_min):
    return 59 if t_min >= sunrise_min else 0


def rows19():
    out = []
    for lab, jdn, t, d0 in B19:
        sf = S.sunrise_fen(jdn)
        sm = sf / S.RIZHOU * 1440.0
        p = pred(t, sm)
        out.append((lab, jdn, t, sm, d0, p, p == d0, t - sm))
    return out


def report():
    print('【日出界的外样本检验·卷十二十九年度 9 块】')
    print('  卷十一 17/18 年：12 块')
    hit12 = sum(1 for r in S17 if r[7])
    print(f'    日出界命中 {hit12}/12')
    print('  卷十二 19 年段：9 块（同一部授时历、不同转录本）')
    print('    标签        朔时     日出     文中  日出界  对   余量(分)')
    r19 = rows19()
    for lab, jdn, t, sm, d0, p, hit, marg in r19:
        th = m2hm(t)
        sh = m2hm(sm)
        print('    {:<8} {:>7} {:>7} {:>5} {:>6}  {}  {:+8.1f}'.format(lab, th, sh, d0, p, '✓' if hit else '✗', marg))
    hit19 = sum(1 for r in r19 if r[6])
    print(f'    日出界命中 {hit19}/9')
    bad = [(lab, t, sm) for lab, jdn, t, sm, d0, p, hit, m in r19 if not hit]
    print('  失败块：')
    for lab, t, sm in bad:
        th = m2hm(t)
        sh = m2hm(sm)
        print('    {}：朔 {} 在日出 {} 之后，按日出界应记次日，文中却记当日'.format(lab, th, sh))
    print('  失败块的共同位置：朔时都在日出之后、正午(720)之前 ⇒ 其界在正午一侧，不在日出一侧。')
    print('  与 1514 的「jdn=floor(jd+0.5) 正午界」同向；与 1515「18∩19 为空」互为解释。')
    print('  结论：日出界只解释卷十一 12 块；换到卷十二就成片破，故它是一条转录本/编者层的口径，')


def selftest():
    ok = fail = 0

    def chk(name, cond):
        nonlocal ok, fail
        if cond:
            ok += 1
        else:
            fail += 1
            print('  FAIL ' + name)

    chk('卷十一 12 块全中', all(r[7] for r in S17) and len(S17) == 12)
    r19 = rows19()
    chk('卷十二 9 块条数', len(r19) == 9)
    chk('卷十二命中 6 条', sum(1 for r in r19 if r[6]) == 6)
    chk('卷十二失败 3 条', sum(1 for r in r19 if not r[6]) == 3)
    chk('失败块含二月', any(lab == '二月' for lab, j, t, sm, d0, p, h, m in r19 if not h))
    chk('失败块含五月', any(lab == '五月' for lab, j, t, sm, d0, p, h, m in r19 if not h))
    chk('失败块含八月', any(lab == '八月' for lab, j, t, sm, d0, p, h, m in r19 if not h))
    chk('失败块朔时均 > 日出', all(t > sm for lab, j, t, sm, d0, p, h, m in r19 if not h))
    chk('失败块朔时均 < 720', all(t < 720 for lab, j, t, sm, d0, p, h, m in r19 if not h))
    chk('卷十二当日块 4 条', sum(1 for r in r19 if r[4] == 0) == 4)
    chk('卷十二次日块 5 条', sum(1 for r in r19 if r[4] == 59) == 5)
    chk('12 与 9 合计 21', len(S17) + len(r19) == 21)
    print(f'【日出界跨卷检验·自检】通过 = {ok} 条，失败 = {fail} 条')
    if fail:
        sys.exit(2)


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        selftest()
    else:
        report()
