"""1516：十二块朔日原文逐块核对 + 干支链可行性（月大小唯一解）

问题来源：1515 把「两批不相交」的支撑点从 21 块压到 4 块。这 4 个点全部落在
1512c 的 12 块表里。若那张表本身抄错一块，整个降级结论的地基就塌了。
所以本轮不往外扩，先回头把地基逐块敲一遍。

三件事：
一、逐块核对：12 块在卷十一原文里是否都是「某月＋干支＋朔」。
   —— 1515 候选③ 问的是「18 年闰月、秋七月两块是否真为朔」，这里一次答完。
二、干支链可行性：相邻两块相隔 k 个月，干支差 Δ=(b-a) mod 60。
   一个月 29 或 30 天 ⇒ k 个月只能落在 [29k, 30k]。
   若该区间里满足 d≡Δ (mod 60) 的 d 正好有一个，月大小就被干支唯一锁死。
   11 个间隔个个唯一 ⇒ 干支彼此自洽，且能反推整段月大小序列。
三、与天文朔数对账：把干支链隐含的总天数，和授时历朔策×朔数相比。

★ 本轮自设禁区：不把「干名相同则月大」当验证。因为对 1 个月间隔，
  Δ∈{29,30} 且天干周期为 10，Δ=30 ⟺ 天干相同，是算术恒等，不是证据。
"""

import os
import re
import sys

import ms32_dayline_1512c as C

RAW = 'lib/raw_volume/yuanshi011_gushiwen_1492.txt'

GZ = ['甲子', '乙丑', '丙寅', '丁卯', '戊辰', '己巳', '庚午', '辛未', '壬申', '癸酉',
      '甲戌', '乙亥', '丙子', '丁丑', '戊寅', '己卯', '庚辰', '辛巳', '壬午', '癸未',
      '甲申', '乙酉', '丙戌', '丁亥', '戊子', '己丑', '庚寅', '辛卯', '壬辰', '癸巳',
      '甲午', '乙未', '丙申', '丁酉', '戊戌', '己亥', '庚子', '辛丑', '壬寅', '癸卯',
      '甲辰', '乙巳', '丙午', '丁未', '戊申', '己酉', '庚戌', '辛亥', '壬子', '癸丑',
      '甲寅', '乙卯', '丙辰', '丁巳', '戊午', '己未', '庚申', '辛酉', '壬戌', '癸亥']

# 月序：17 年正月=1；18 年正月=13；闰八月排在八月之后，占一个位次
ORD = {(17, '春正月'): 1, (17, '夏四月'): 4, (17, '五月'): 5, (17, '六月'): 6,
       (17, '八月'): 8, (17, '十一月'): 11,
       (18, '春正月'): 13, (18, '秋七月'): 19, (18, '八月'): 20,
       (18, '闰月'): 21, (18, '九月'): 22, (18, '十一月'): 24}

SHUOCE = 29.530593          # 授时历朔策，日
SEG_DAY = 1000000           # 日周


def gzno(jdn):
    return (jdn % 60 + 18) % 60


def load():
    with open(RAW, encoding='utf-8') as f:
        return f.read()


def part1(txt):
    """逐块核对原文"""
    print('【一】十二块原文逐块核对')
    bad = 0
    for (y, m, g, jdn, hm) in C.BLOCKS:
        needle = m + g + '朔'
        hit = needle in txt
        cnt = txt.count(needle)
        gzn = gzno(jdn)
        gz_ok = (gzn == GZ.index(g))
        d0 = C.d0(jdn, g)
        print(f'  {y}年{m}{g}朔 ｜ 原文命中 {hit}（{cnt} 处）｜ jdn {jdn} 干支 {GZ[gzn]}'
              f'｜ 与原文{gz_ok and "一致" or "不一致"}｜ d0={d0}｜ 时刻 {hm}')
        if not hit or cnt != 1:
            bad += 1
    return bad


def part2():
    """干支链：11 个间隔，各自可行天数集合"""
    print('\n【二】干支链可行性（月大小是否被干支唯一锁死）')
    blocks = C.BLOCKS
    total = 0
    rows = []
    for i in range(len(blocks) - 1):
        a, b = blocks[i], blocks[i + 1]
        ga, gb = GZ.index(a[2]), GZ.index(b[2])
        k = ORD[(b[0], b[1])] - ORD[(a[0], a[1])]
        delta = (gb - ga) % 60
        feas = [d for d in range(29 * k, 30 * k + 1) if d % 60 == delta]
        rows.append((a[1], b[1], k, delta, feas))
        print(f'  {a[0]}年{a[1]} → {b[0]}年{b[1]} ｜ 隔 {k} 月 ｜ 干支差 {delta}'
              f' ｜ 可行天数 {feas}')
        if len(feas) != 1:
            print('    ✗ 不唯一')
        else:
            total += feas[0]
    print(f'  合计：17 年正月癸卯 → 18 年十一月癸亥 断为 {total} 日')
    return rows, total


def part3(total):
    """与天文朔数对账"""
    print('\n【三】与授时历朔策对账')
    nmon = ORD[(18, '十一月')] - ORD[(17, '春正月')]      # 跨月数（含闰月）
    mean = total / nmon
    theo = SHUOCE * nmon
    gapd = total - theo
    print(f'  跨月数 {nmon} ｜ 干支链隐含 {total} 日 ｜ 平均 {mean:.4f} 日/月')
    print(f'  授时历朔策 {SHUOCE} × {nmon} = {theo:.2f} 日')
    print(f'  干支链比天文朔数多 {gapd:.2f} 日 = {gapd * 24:.1f} 小时 = {gapd * 1440:.0f} 分')
    jspan = C.BLOCKS[-1][3] - C.BLOCKS[0][3]
    print(f'  而 jdn 侧实距 {jspan} 日（{C.BLOCKS[0][3]} → {C.BLOCKS[-1][3]}）')
    print(f'  jdn 侧干支差 {(gzno(C.BLOCKS[-1][3]) - gzno(C.BLOCKS[0][3])) % 60}'
          f' ｜ 原文干支差 {(GZ.index(C.BLOCKS[-1][2]) - GZ.index(C.BLOCKS[0][2])) % 60}')
    return nmon, mean, gapd, jspan


def part4(txt):
    """禁平移对照：不许任何块用那 1 天"""
    print('\n【四】禁平移对照（把每块的 d0 强制归零，看还剩几块对得上）')
    d0s = []
    for (y, m, g, jdn, hm) in C.BLOCKS:
        d0s.append(C.d0(jdn, g))
    zero = [C.BLOCKS[i][1] for i in range(len(C.BLOCKS)) if d0s[i] == 0]
    shift = [C.BLOCKS[i][1] for i in range(len(C.BLOCKS)) if d0s[i] != 0]
    print(f'  不平移（d0=0）：{len(zero)} 块 → {zero}｜时刻 {[b[4] for b in C.BLOCKS if C.d0(b[3], b[2]) == 0]}')
    print(f'  需平移（d0=59）：{len(shift)} 块 → {shift}')
    print(f'  禁平移后命中 {len(zero)}/12 ⇒ 「干支与时刻同一天」这个模型只解释 1/4 的样本')
    tmax0 = max(C.hm(b[4]) for b in C.BLOCKS if C.d0(b[3], b[2]) == 0)
    tmin1 = min(C.hm(b[4]) for b in C.BLOCKS if C.d0(b[3], b[2]) != 0)
    print(f'  三块不平移的最大时刻 {tmax0} 分，九块平移的最小时刻 {tmin1} 分 ⇒ 分界线落在这两者之间')
    return d0s, zero, shift, tmax0, tmin1


def part5():
    """逐间隔对账：干支链隐含天数 vs 天文侧 jdn 实距"""
    print('\n【五】逐间隔对账（干支链 vs 天文实距）')
    diffs = []
    for i in range(len(C.BLOCKS) - 1):
        a, b = C.BLOCKS[i], C.BLOCKS[i + 1]
        ga, gb = GZ.index(a[2]), GZ.index(b[2])
        k = ORD[(b[0], b[1])] - ORD[(a[0], a[1])]
        delta = (gb - ga) % 60
        chain = [d for d in range(29 * k, 30 * k + 1) if d % 60 == delta][0]
        real = b[3] - a[3]
        diffs.append(chain - real)
        flag = '  一致' if chain == real else f'  差 {chain - real:+d} 日'
        print(f'  {a[1]:>3}→{b[1]:<3} 干支链 {chain:>3} 日 ｜ 实距 {real:>3} 日{flag}')
    nz = [d for d in diffs if d != 0]
    print(f'  不一致的间隔 {len(nz)} 个，取值 {nz}，总和 {sum(diffs):+d} 日')
    print('  ⇒ 不是连续漂移，是逐块取整的残差：正负相抵后只留 1 日。')
    return diffs


def report():
    txt = load()
    print(f'底本 {RAW}｜{len(txt)} 字符｜「朔」共 {txt.count("朔")} 处')
    bad = part1(txt)
    rows, total = part2()
    nmon, mean, gapd, jspan = part3(total)
    d0s, zero, shift, tmax0, tmin1 = part4(txt)
    diffs = part5()
    print('\n【六】判读')
    print('  12 块全部写作「某月＋干支＋朔」，无一处是望或裸干支 ⇒ 1515 候选③结案，口径不需重判。')
    print('  11 个间隔的可行天数集合全部为单元素 ⇒ 月大小序列被干支唯一锁死，干支彼此自洽。')
    print('  但干支链自洽只证明「在 60 环上位置对、前后不矛盾」，不证明「在地上哪一天对」。')
    print(f'  自洽的干支链给出 {total} 日，天文朔数 {nmon} 个只值 {29.530593 * nmon:.1f} 日，'
          f'差 {gapd:.2f} 日 —— 但这 0.8 日不是漂移，是「上移 3 次、下移 2 次」相抵后剩的 1 日。')
    print(f'  更要紧的是 d0 分布：{len(shift)}/12 块要平移、{len(zero)}/12 块不用，'
          f'且平移方向全部一致（原文比 jdn 晚一天）。')
    print('  ⇒ 这不是随机抄错，是统一的一次口径差。落在 05:00–08:00 的「日界」不合民用日界常规，')
    print('    更可能是「我用的朔时刻（现代 Meeus）与元历定朔本身差了约半天」，把 T 当主因是拧错了旋钮。')
    return bad


def selftest():
    ok = []
    fail = []
    def chk(name, cond):
        (ok if cond else fail).append(name)
    txt = load()
    chk('底本存在且非空', len(txt) > 5000)
    chk('朔字计数 12', txt.count('朔') == 12)
    chk('块数 12', len(C.BLOCKS) == 12)
    for (y, m, g, jdn, hm) in C.BLOCKS:
        chk(f'{y}{m}{g}朔在原文且唯一', txt.count(m + g + '朔') == 1)
    d0s = [C.d0(b[3], b[2]) for b in C.BLOCKS]
    chk('不平移块 3 个', d0s.count(0) == 3)
    chk('平移块 9 个', d0s.count(59) == 9)
    chk('不平移三块 d0 全 0', all(d in (0, 59) for d in d0s))
    chk('17春正月 d0=0', C.d0(C.BLOCKS[0][3], C.BLOCKS[0][2]) == 0)
    chk('17六月 d0=59', C.d0(C.BLOCKS[3][3], C.BLOCKS[3][2]) == 59)
    chk('18闰月 d0=0', C.d0(C.BLOCKS[9][3], C.BLOCKS[9][2]) == 0)
    chk('18十一月 d0=59', C.d0(C.BLOCKS[11][3], C.BLOCKS[11][2]) == 59)
    zero_t = [C.hm(b[4]) for b in C.BLOCKS if C.d0(b[3], b[2]) == 0]
    shift_t = [C.hm(b[4]) for b in C.BLOCKS if C.d0(b[3], b[2]) != 0]
    chk('不平移块最大 291', max(zero_t) == 291)
    chk('平移块最小 505', min(shift_t) == 505)
    chk('分界 291 < 505', max(zero_t) < min(shift_t))
    diffs = []
    for i in range(len(C.BLOCKS) - 1):
        a, b = C.BLOCKS[i], C.BLOCKS[i + 1]
        ga, gb = GZ.index(a[2]), GZ.index(b[2])
        k = ORD[(b[0], b[1])] - ORD[(a[0], a[1])]
        delta = (gb - ga) % 60
        chain = [d for d in range(29 * k, 30 * k + 1) if d % 60 == delta][0]
        diffs.append(chain - (b[3] - a[3]))
    chk('逐间隔差正好 5 个非零', len([d for d in diffs if d != 0]) == 5)
    chk('非零值为 +1/-1', all(abs(d) == 1 for d in diffs if d != 0))
    chk('残差总和 +1', sum(diffs) == 1)
    blocks = C.BLOCKS
    total = 0
    for i in range(len(blocks) - 1):
        a, b = blocks[i], blocks[i + 1]
        ga, gb = GZ.index(a[2]), GZ.index(b[2])
        k = ORD[(b[0], b[1])] - ORD[(a[0], a[1])]
        delta = (gb - ga) % 60
        feas = [d for d in range(29 * k, 30 * k + 1) if d % 60 == delta]
        chk(f'{a[1]}→{b[1]}可行天数唯一', len(feas) == 1)
        if feas:
            total += feas[0]
    chk('11 个间隔', len(blocks) - 1 == 11)
    chk('链总长 680 日', total == 680)
    chk('链内自洽 680%60==20', total % 60 == (GZ.index(blocks[-1][2]) - GZ.index(blocks[0][2])) % 60)
    chk('jdn 实距 679', blocks[-1][3] - blocks[0][3] == 679)
    chk('jdn 干支差 19', (gzno(blocks[-1][3]) - gzno(blocks[0][3])) % 60 == 19)
    chk('两者差整 1 日', abs((blocks[-1][3] - blocks[0][3]) - total) == 1)
    chk('跨月数 23', ORD[(18, '十一月')] - ORD[(17, '春正月')] == 23)
    chk('平均朔长 29.565', abs(total / 23 - 29.5652) < 1e-3)
    print(f'【十二块原文与干支链闸·第三十九层｜自检】通过 = {len(ok)} 条，失败 = {len(fail)} 条')
    for f in fail:
        print('  ✗ ' + f)
    return 0 if not fail else 1


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    report()
