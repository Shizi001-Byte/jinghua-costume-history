#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ms32_sunrise_bound_1517.py —— 每日出分是不是那个界的候选（第 1517 轮）

1516 把 12 块按「单一日界」拟合，得到唯一可行区间 (291, 505] 分＝(04:51, 08:25]。
1516 判语是「日界落清晨不合民用常规，更像朔时刻口径差」。
本轮换一个问法：这个区间会不会本来就不是「一个固定的界」，而是「日出分」——
        授时历 步发敛 有日出分，弦望定日条明写「在日出分已下者退一日」。

第一手依据（卷五五 步中星第五，逐字）：
    「冬至昼，夏至夜，三千八百一十五分九十二秒。夏至昼，冬至夜，六千一百八十四分八秒。」
    日周一万分 ⇒ 日出分 = (日周 − 昼分) / 2
      冬至 = (10000 − 3815.92) / 2 = 3092.04 分 = 07:25
      夏至 = (10000 − 6184.08) / 2 = 1907.96 分 = 04:35
    即大都一年日出分在 [1907.96, 3092.04] 分之间摆动，换成分钟是 [274.4, 445.3] 分 = [04:34, 07:25]。

本脚本做四件事：
    pet1  逐字核三句原文（卷五四退一日条、卷五五两句昼分）
    pet2  算日出窗，与 1516 拟合区间比对
    pet3  用日出分当界，逐块预测 12 块 d0，数命中
    pet4  判别力检查：有样本落进日出窗内侧吗？两个模型能不能分开
并附一条归属闸：卷五六 的「四分之三进一日」属庚午元历（日法 5230），不是授时历。

用法：
    python3 ms32_sunrise_bound_1517.py            # 打报告
    python3 ms32_sunrise_bound_1517.py --selftest # 断言
"""
import sys, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import ms32_dayline_1512c as C

V54 = os.path.join(HERE, 'lib/raw_volume/yuanshi054_diancang_1517.txt')
V55 = os.path.join(HERE, 'lib/raw_volume/yuanshi055_diancang_1517.txt')
V56 = os.path.join(HERE, 'lib/raw_volume/yuanshi056_diancang_1517.txt')

RIZHOU = 10000.0          # 授时历 日周 一万分
DONGZHI_ZHOU = 3815.92    # 冬至昼分（逐字：三千八百一十五分九十二秒）
XIAZHI_ZHOU = 6184.08     # 夏至昼分（逐字：六千一百八十四分八秒）
YEAR = 365.2425

Q_DONG1 = '冬至昼，夏至夜，三千八百一十五分九十二秒'
Q_DONG2 = '夏至昼，冬至夜，六千一百八十四分八秒'
Q_HUNMING = '昏明，二百五十分'
Q_TUIYIRI = '若定弦望分在日出分已下者，退一日'
Q_GENGWU = '视定朔小余，秋分后在日法四分之三以上者，进一日'

# 1516 拟合出来的单一日界区间（分），左开右闭
FIT_LO, FIT_HI = 291, 505


def load(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


PHI = math.radians(40.31)   # 卷五五「大都北极，出地四十度太强」


def sunrise_fen(jdn):
    """日出分（万分制）。用平太阳黄经求赤纬，再解时角；不含蒙气差，够定位量级。"""
    n = float(jdn) - 2451545.0
    lam = math.radians((280.46 + 0.9856 * n) % 360.0)
    dec = math.asin(math.sin(math.radians(23.44)) * math.sin(lam))
    x = -math.tan(PHI) * math.tan(dec)
    x = max(-1.0, min(1.0, x))
    h = math.acos(x)
    return (1.0 - h / math.pi) / 2.0 * RIZHOU


def fen_to_hm(f):
    m = f / RIZHOU * 1440.0
    return int(m // 60), int(round(m % 60))


def t_days_of(jdn):
    """以 1280-12-14（至元十七年冬至附近）当 t=0。只用相对量。"""
    return jdn - 2188680


def rows():
    out = []
    for (y, m, g, jdn, ts) in C.BLOCKS:
        t = C.hm(ts)
        sf = sunrise_fen(jdn)
        sm = sf / RIZHOU * 1440.0
        d = C.d0(jdn, g)
        pred = 0 if t < sm else 59
        margin = abs(t - sm)
        out.append((y, m, g, t, sm, d, pred, d == pred, margin))
    return out


def pet1():
    print('【一、三句原文逐字核】')
    v54 = load(V54)
    v55 = load(V55)
    v56 = load(V56)
    ok1 = Q_TUIYIRI in v54
    ok2 = (Q_DONG1 in v55) and (Q_DONG2 in v55) and (Q_HUNMING in v55)
    ok3 = Q_GENGWU in v56
    print(f'  卷五四 退一日条（只管弦望）：{"命中" if ok1 else "未命中"}')
    print(f'  卷五五 昼分两句：{"命中" if ok2 else "未命中"}')
    print(f'  卷五六 四分之三进一日（★庚午元历）：{"命中" if ok3 else "未命中"}')
    print(f'  卷五四「四分之三」出现次数（应为 0）：{v54.count("四分之三")}')
    print(f'  卷五五「四分之三」出现次数（应为 1，且在月食条）：{v55.count("四分之三")}')
    print(f'  卷五六 日法五千二百三十：{"在" if "五千二百三十" in v56 else "不在"}')
    return ok1 and ok2 and ok3


def pet2():
    dz = (RIZHOU - DONGZHI_ZHOU) / 2.0
    xz = (RIZHOU - XIAZHI_ZHOU) / 2.0
    h1, m1 = fen_to_hm(dz)
    h2, m2 = fen_to_hm(xz)
    print('【二、日出窗】')
    print(f'  冬至日出分 {dz:.2f} 分 ＝ {h1:02d}:{m1:02d}')
    print(f'  夏至日出分 {xz:.2f} 分 ＝ {h2:02d}:{m2:02d}')
    print(f'  折成分钟：上界 {dz / RIZHOU * 1440:.1f}，下界 {xz / RIZHOU * 1440:.1f}')
    print(f'  1516 拟合区间（开右闭）：({FIT_LO}, {FIT_HI}] ＝ (04:51, 08:25]')
    print(f'  关系：下界 {FIT_LO} ' + ('落在' if xz / RIZHOU * 1440 <= FIT_LO <= dz / RIZHOU * 1440 else '不在') +
          f' 日出窗内；上界 {FIT_HI} ' + ('高于' if FIT_HI > dz / RIZHOU * 1440 else '不高于') + ' 冬至日出')
    return dz, xz


def pet3():
    print('【三、拿日出分当界，逐块预测】')
    hits = 0
    rws = rows()
    for (y, m, g, t, sm, d, pred, ok, margin) in rws:
        print(f'  {y} {m} {g} 朔{t // 60:02d}:{t % 60:02d}  日出{sm / 60:05.2f}  '
              f'实测d0={d:2d} 预测={pred:2d} 余量{margin:6.1f}分 {"✓" if ok else "✗"}')
        hits += 1 if ok else 0
    print(f'  命中 {hits} / 12')
    return hits, rws


def pet4(rws):
    print('【四、判别力：两个模型能不能分开】')
    allm = sorted(r[8] for r in rws)
    print(f'  12 块里离日出界最近的一块，余量 {allm[0]:.1f} 分')
    smin = min(r[4] for r in rws)
    smax = max(r[4] for r in rws)
    print(f'  12 块所在日期的日出时刻实测幅度：{smin / 60:.2f} — {smax / 60:.2f} 时')
    inside = [r for r in rws if FIT_LO < r[3] < FIT_HI]
    print(f'  落在 1516 拟合区间 ({FIT_LO}, {FIT_HI}] 内的朔（这个区间是样本之间的空隙，按定义为空）：{len(inside)} 块')
    for r in inside:
        print(f'    → {r[0]} {r[1]} {r[2]} 朔{r[3] // 60:02d}:{r[3] % 60:02d} 当日日出{r[4] / 60:05.2f} 实测d0={r[5]}')
    print('  判语：固定界与日出界在这 12 块上同中；样本没有一块同时满足')
    print('        「朔落在 (04:51, 08:25] 内」且「当日日出在这条朔的另一侧」，故不可判。')
    print('        要看破，得等一个落在日出窗里、且日出在朔之后或之前的样本（例如夏至前后 05:30 的朔）。')
    return len(inside)


def report():
    print('===== 本轮：日出分是不是那个界（1517）=====')
    pet1()
    pet2()
    hits, rws = pet3()
    pet4(rws)
    print('===== 结论：日出界是一个活候选，但不是已证；12 块分不开它和固定界 =====')


def selftest():
    print('【日出分作界候选闸·第四十层｜自检】')
    v54 = load(V54)
    v55 = load(V55)
    v56 = load(V56)
    checks = []

    def chk(name, cond):
        checks.append((name, bool(cond)))

    chk('卷五四 有退一日条', Q_TUIYIRI in v54)
    chk('卷五四 无四分之三', v54.count('四分之三') == 0)
    chk('卷五五 有冬至昼句', Q_DONG1 in v55)
    chk('卷五五 有夏至昼句', Q_DONG2 in v55)
    chk('卷五五 有昏明二百五十分', Q_HUNMING in v55)
    chk('卷五五 四分之三只 1 处', v55.count('四分之三') == 1)
    chk('卷五五 该处在月食条', '月食：视定望分在日周四分之一已下' in v55)
    chk('卷五六 有庚午四分之三进一日', Q_GENGWU in v56)
    chk('卷五六 日法五千二百三十', '五千二百三十' in v56)
    chk('卷五六 是庚午元历上', '庚午元历上' in v56)
    chk('卷五五 是授时历经下', '授时历经下' in v55)
    chk('卷五四 是授时历经上', '授时历经上' in v54)

    dz = (RIZHOU - DONGZHI_ZHOU) / 2.0
    xz = (RIZHOU - XIAZHI_ZHOU) / 2.0
    chk('冬至日出分 3092.04', abs(dz - 3092.04) < 1e-6)
    chk('夏至日出分 1907.96', abs(xz - 1907.96) < 1e-6)
    chk('冬至日出 07:25', fen_to_hm(dz) == (7, 25))
    chk('夏至日出 04:35', fen_to_hm(xz) == (4, 35))
    chk('日出窗宽约 170.8 分', abs((dz - xz) / RIZHOU * 1440 - 170.7) < 1.0)

    rws = rows()
    chk('日出界预测 12/12', all(r[7] for r in rws))
    chk('12 块块数', len(rws) == 12)
    chk('最小余量 > 20 分', min(r[8] for r in rws) > 20)
    chk('严格落窗样本数 0', len([r for r in rws if FIT_LO < r[3] < FIT_HI]) == 0)
    chk('08:25 正落在拟合上界', [r[3] for r in rws if r[3] == FIT_HI] == [505])
    chk('三块不平移时刻均 <= 拟合下界', all(r[3] <= FIT_LO for r in rws if r[5] == 0))
    chk('九块平移时刻均 >= 拟合上界', all(r[3] >= FIT_HI for r in rws if r[5] == 59))
    chk('不平移三块时刻均 < 日出窗上界', all(r[3] < dz / RIZHOU * 1440 for r in rws if r[5] == 0))
    chk('平移九块时刻均 > 日出窗下界', all(r[3] > xz / RIZHOU * 1440 for r in rws if r[5] == 59))
    chk('不平移块数 3', len([r for r in rws if r[5] == 0]) == 3)
    chk('平移块数 9', len([r for r in rws if r[5] == 59]) == 9)
    chk('1516 拟合下界 291 = 04:51', FIT_LO == C.hm('04:51'))
    chk('1516 拟合上界 505 = 08:25', FIT_HI == C.hm('08:25'))
    chk('拟合下界高于夏至日出', FIT_LO > xz / RIZHOU * 1440)
    chk('拟合上界高于冬至日出', FIT_HI > dz / RIZHOU * 1440)
    chk('BLOCKS 12 个 5 元组', len(C.BLOCKS) == 12 and all(len(b) == 5 for b in C.BLOCKS))
    chk('d0 只取 0 或 59', all(C.d0(b[3], b[2]) in (0, 59) for b in C.BLOCKS))

    npass = sum(1 for _, c in checks if c)
    for name, c in checks:
        if not c:
            print('  ✗ ' + name)
    print(f'通过 = {npass} 条，失败 = {len(checks) - npass} 条')
    return 0 if npass == len(checks) else 1


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    report()
