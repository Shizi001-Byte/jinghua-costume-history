#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第三十三层｜换日线单参数闸（ms32_dayline_1512c.py）

1512b 判「12 朔里 9 条需 +1 容差 ⇒ 容差是自由度、唯一解强度下调」。本轮复核该判语
本身是否判过头。

核心事实（先算出，再解释）：
  · 红 (jdn+OFF)%60 与 原文干支 的差，只可能是 0 或 59（因为 +1 后梧差 1）。
  · 12 块的差不是随机分布：3 块 = 0，9 块 = 59，且
      差=0  的 3 块时刻 = 04:51 / 03:58 / 04:45（全 ≤ 04:51）
      差=59 的 9 块时刻 ≥ 08:25
    严格分离，无交错。
  ⇒ 不是「每块两自由度凑出来」，是「一个换日时刻 T 把 12 块劈成两组」：
     朔时刻 h ≥ T → 干支记次日（jdn+1）；h < T → 记当日（jdn）。
     T 从 12 条不等式反解，可行区间 (04:51, 08:25)，长 3 小时 34 分。

  所以正确的强度表述是：
    ✗ 不是「12 个独立约束全中」（1508 原话）
    ✗ 也不是「2^12 自由度里撞中一组」（1512b 原话）——每块两个分支恰有一个命中，
       可行组合数实为 1
    ✓ 是「1 个连续参数 T + 12 个不等式，可行区间非空且很宽」

  仍未解决的问题：12 条样本的时刻没有一个落在 (04:51, 08:25) 之内，
  所以「固定阈值」与「随季节漂移的日出阈值」两种假说都被容许，本批数据判不了。

判据：区间必须由 12 条自行反解、不得手填；反例注入（T 挪出区间）必须各错 1 条。
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ms32_ring_offset_1512b as M12B
import ms32_astro_syzygy_1508 as M1508

GZ = '甲乙丙丁戊己庚辛壬癸'
ZHI = '子丑寅卯辰巳午未申酉戌亥'
NAMES = [GZ[i % 10] + ZHI[i % 12] for i in range(60)]
IDX = {n: i for i, n in enumerate(NAMES)}
OFF = (60 - 2189082 % 60) % 60

MONTH = {'春正月': 1, '二月': 2, '三月': 3, '夏四月': 4, '五月': 5, '六月': 6,
         '秋七月': 7, '八月': 8, '闰月': 8, '九月': 9, '冬十月': 10,
         '十一月': 11, '十二月': 12}

# 12 朔：(年, 月块名, 原文干支, 1508 实算 JDN, 硬编码时刻 hh:mm)
BLOCKS = [
    (17, '春正月', '癸卯', 2188581, '04:51'),
    (17, '夏四月', '壬申', 2188669, '10:55'),
    (17, '五月', '辛丑', 2188698, '21:13'),
    (17, '六月', '辛未', 2188728, '08:25'),
    (17, '八月', '庚午', 2188787, '11:40'),
    (17, '十一月', '己亥', 2188876, '13:55'),
    (18, '春正月', '戊戌', 2188935, '18:52'),
    (18, '秋七月', '甲午', 2189112, '03:58'),
    (18, '八月', '甲子', 2189141, '15:01'),
    (18, '闰月', '癸巳', 2189171, '04:45'),
    (18, '九月', '癸亥', 2189200, '21:07'),
    (18, '十一月', '癸亥', 2189260, '09:33'),
]


def hm(t):
    return int(t[:2]) * 60 + int(t[3:])


def fmt(m):
    return '%02d:%02d' % (m // 60, m % 60)


def d0(jdn, g):
    """(jdn+OFF)%60 与原文干支的差，模 60"""
    return ((jdn + OFF) % 60 - IDX[g]) % 60


def model_hit(t_min, jdn, g, T_min):
    """阈值模型：小时 t_min >= T_min 记次日（jdn+1），否则记当日（jdn）"""
    j = jdn + 1 if t_min >= T_min else jdn
    return (j + OFF) % 60 == IDX[g]


def recheck_times():
    """用 1508 syzygies 重算 12 块时刻，与硬编码比对（容差 1 分钟）"""
    sy = {jdn: jde for k, jde, jdn in M1508.syzygies()}
    out = []
    for y, m, g, j, t in BLOCKS:
        assert j in sy, 'JDN %d 不在 1508 朔表' % j
        h = (sy[j] - j + 0.5) * 24 * 60
        out.append((j, t, h))
    return out


def solve_interval():
    """由 12 条自行反解 T 的可行区间，返回 (下界, 上界)"""
    lo, hi = -1, 24 * 60 + 1
    for y, m, g, j, t in BLOCKS:
        if d0(j, g) == 0:      # 当日命中 ⇒ T 必须晚于该时刻
            lo = max(lo, hm(t))
        elif d0(j, g) == 59:   # 次日命中 ⇒ T 必须早于该时刻
            hi = min(hi, hm(t))
        else:
            raise AssertionError('块 %s 差既非 0 也非 59：%d' % (m, d0(j, g)))
    return lo, hi


def report():
    lo, hi = solve_interval()
    print('【换日线单参数闸·第三十三层｜对照表】')
    print('%-10s %-4s %-9s %-6s %-3s %-4s' % ('块', '干支', 'JDN', '时刻', 'd0', '判'))
    for y, m, g, j, t in BLOCKS:
        d = d0(j, g)
        print('%d年%-8s %-4s %-9d %-6s %-3d %-4s' % (y, m, g, j, t, d,
              '当日' if d == 0 else '次日+1'))
    print('反解阈值区间 = (%s, %s)，宽 %d 分钟（%.2f 小时）'
          % (fmt(lo), fmt(hi), hi - lo, (hi - lo) / 60.0))
    print('样本时刻落在区间内 = %d 条 ⇒ 固定阈值与日出阈值不可判'
          % sum(1 for y, m, g, j, t in BLOCKS if lo < hm(t) < hi))
    print('同批数据：只许当日(jdn) 命中 %d/12；只许次日(jdn+1) 命中 %d/12'
          % (sum(1 for y, m, g, j, t in BLOCKS if d0(j, g) == 0),
             sum(1 for y, m, g, j, t in BLOCKS if d0(j, g) == 59)))


def selftest():
    ok, fail = 0, []

    def chk(c, msg):
        nonlocal ok
        if c:
            ok += 1
        else:
            fail.append(msg)

    # 常量
    chk(OFF == 18, 'OFF 应为 18')
    chk(IDX['甲子'] == 0 and IDX['癸亥'] == 59, '干支序号')
    chk(len(BLOCKS) == 12, '12 块')
    chk(len(NAMES) == 60, '干支表 60')

    # 时刻复算（凭证）
    for j, t, h in recheck_times():
        chk(abs(h - hm(t)) <= 1, 'JDN %d 时刻复算 %s vs 硬编码 %s' % (j, fmt(int(h)), t))

    # 差只可能 0 或 59
    for y, m, g, j, t in BLOCKS:
        chk(d0(j, g) in (0, 59), '块 %s 差应 0/59，实得 %d' % (m, d0(j, g)))

    d0s = [d0(j, g) for y, m, g, j, t in BLOCKS]
    chk(sum(1 for d in d0s if d == 0) == 3, '当日命中应 3 条')
    chk(sum(1 for d in d0s if d == 59) == 9, '次日命中应 9 条')

    ok_t = [hm(t) for y, m, g, j, t in BLOCKS if d0(j, g) == 0]
    nx_t = [hm(t) for y, m, g, j, t in BLOCKS if d0(j, g) == 59]
    chk(sorted(ok_t) == [238, 285, 291], '当日 3 条时刻应 3:58/4:45/4:51，实得 %s'
        % [fmt(x) for x in sorted(ok_t)])
    chk(max(ok_t) == 291, '当日最晚应 04:51')
    chk(min(nx_t) == 505, '次日最早应 08:25，实得 %s' % fmt(min(nx_t)))
    chk(max(ok_t) < min(nx_t), '两组时刻必须严格分离（max当日 < min次日）')

    # 单调性：按时刻升序，差序列只能是 0 段在前、59 段在后，无交错
    seq = sorted(((hm(t), d0(j, g)) for y, m, g, j, t in BLOCKS))
    signs = [d for _, d in seq]
    chk(signs == sorted(signs), '按时刻升序差序列不得交错，实得 %s' % signs)

    # 反解区间
    lo, hi = solve_interval()
    chk(lo == 291, '区间下界应 04:51，实得 %s' % fmt(lo))
    chk(hi == 505, '区间上界应 08:25，实得 %s' % fmt(hi))
    chk(hi - lo == 214, '区间宽应 214 分钟')
    chk(hi - lo < 240, '区间宽应小于 4 小时')

    # 阈值模型命中
    for T in (300, 360, 480):  # 05:00 / 06:00 / 08:00 都在区间内
        hit = sum(1 for y, m, g, j, t in BLOCKS if model_hit(hm(t), j, g, T))
        chk(hit == 12, 'T=%s 应命中 12/12，实得 %d' % (fmt(T), hit))

    # 反例注入：T 挪出区间，各错 1 条且错在边界那一条
    for T, want_bad in ((288, '04:51'), (510, '08:25')):
        bad = [(t, j, g) for y, m, g, j, t in BLOCKS if not model_hit(hm(t), j, g, T)]
        chk(len(bad) == 1, 'T=%s 应只错 1 条，实得 %d' % (fmt(T), len(bad)))
        chk(bad and bad[0][0] == want_bad, 'T=%s 错的应是 %s' % (fmt(T), want_bad))

    # 每块 or 分支唯一 ⇒ 可行组合数 1，不是 2^12
    combos = 1
    for y, m, g, j, t in BLOCKS:
        opts = [b for b in (0, 1) if ((j + b + OFF) % 60) == IDX[g]]
        chk(len(opts) == 1, '块 %s 应恰一个可行分支' % m)
        combos *= len(opts)
    chk(combos == 1, '2^12 组合中可行组合数应为 1，实得 %d' % combos)

    # 冬夏分组：两组各自区间必须都包含交集，且样本不落交集内
    win = [y for y, m, g, j, t in BLOCKS if MONTH[m] in (11, 12, 1, 2)]
    sum_ = [y for y, m, g, j, t in BLOCKS if MONTH[m] in (5, 6, 7, 8, 9)]
    w_lo = max(hm(t) for y, m, g, j, t in BLOCKS if MONTH[m] in (11, 12, 1, 2) and d0(j, g) == 0)
    w_hi = min(hm(t) for y, m, g, j, t in BLOCKS if MONTH[m] in (11, 12, 1, 2) and d0(j, g) == 59)
    s_lo = max(hm(t) for y, m, g, j, t in BLOCKS if MONTH[m] in (5, 6, 7, 8, 9) and d0(j, g) == 0)
    s_hi = min(hm(t) for y, m, g, j, t in BLOCKS if MONTH[m] in (5, 6, 7, 8, 9) and d0(j, g) == 59)
    chk(len(win) == 4 and len(sum_) == 7, '冬 4 条 / 夏 7 条，实得 %d/%d' % (len(win), len(sum_)))
    chk((w_lo, w_hi) == (291, 573), '冬组区间应 (04:51, 09:33)，实得 (%s, %s)' % (fmt(w_lo), fmt(w_hi)))
    chk((s_lo, s_hi) == (285, 505), '夏组区间应 (04:45, 08:25)，实得 (%s, %s)' % (fmt(s_lo), fmt(s_hi)))
    chk(max(w_lo, s_lo) == 291 and min(w_hi, s_hi) == 505, '冬夏交集应 (04:51, 08:25)')
    inwin = sum(1 for y, m, g, j, t in BLOCKS if 291 < hm(t) < 505)
    chk(inwin == 0, '落在判别窗口内的样本应 0 条，实得 %d' % inwin)

    if fail:
        print('【换日线单参数闸·第三十三层｜自检】通过 = %d 条，失败 = %d 条' % (ok, len(fail)))
        for f in fail:
            print('  ✗', f)
        return False
    print('【换日线单参数闸·第三十三层｜自检】通过 = %d 条，失败 = 0 条' % ok)
    print('  换日线是一个参数不是十二个：3 条记当日(≤04:51)、9 条记次日(≥08:25)，严格分离')
    print('  反解 T ∈ (04:51, 08:25)，宽 214 分钟；T=05:00/06:00/08:00 均命中 12/12；挪到 04:48 或 08:30 各错 1 条')
    print('  每块两分支恰一个命中 ⇒ 可行组合数 1，1512b 的「2^12 自由度」判过头')
    print('  但强度仍非「12/12 唯一解」：1 参数 + 12 不等式，是区间不是点；且 0 样本落在窗口内，固定阈值与日出阈值不可判')
    return True


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(0 if selftest() else 1)
    report()
