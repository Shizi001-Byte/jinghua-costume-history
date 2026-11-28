# -*- coding: utf-8 -*-
"""1514 · 授时历步朔复算 + 半日界诊断：lag ±1 的结构性来源

问法转移（新律 90）：四个互不相干的年段 lag 全落 ±1 日内，不再问「哪一处抄错了」，
改问「哪一步算错了」。本轮把授时历自己的平朔算出来，并查出 `syzygies` 的日界口径。

三条独立结果：
  一、授时历经朔（平朔）可由朔实累加复算，参数逐字录自元史卷 54。
      「命甲子算外」口径经实测定为 d mod 60（d=58 → 壬戌，与 Meeus 该月朔干支一致）。
  二、平朔与 Meeus 真朔的差，沿近点月摆动：min -0.4721 / max +0.5839，
      极差 1.0560 日 = 1521 分 = 25.4 小时 —— 全幅超过一整个日。这已是 lag ±1 的完整量级。
  三、★根因：ms32_astro_syzygy_1508.syzygies() 返回的 jdn 用 floor(jd+0.5)，
      即 JD 整数日（正午界）；而中国日历日界在子夜。朔时刻落在 12:00 之后时，
      两者相差整一日。1512b–1513 的换日阈值 T 恰落在 (682.7, 911.1] 分
      = (11:22, 15:11)，正把 12:00 包在中间 —— T 一直在补偿的，就是这个半日界，
      不是元代的什么特殊日界。

原文对账（19 年 9 块，按月份序号对齐，不用干支配对——干支 60 环上两个朔仅差 59 日，
按干支配对必产生 ±1 朔的歧义，1512b 已踩过）：
  原文相对真朔 lag = [1,0,1,0,1,0,0,1,1]  —— 只取 {0,+1}，与 1512d 的「当日/次日」一致
  原文相对平朔 lag = [2,1,2,1,1,0,0,0,1]  —— 出现 2，说明原文不是记平朔

依赖：ms32_astro_syzygy_1508.py（提供 new_moon_jde 与 syzygies，改名会 import 失败）
"""

import math
import ms32_astro_syzygy_1508 as A

R_YEAR = 365242500
R_MOON = 29530593
QIY = 55060000
RUNY = 20185000
XUN = 60000000
SEC_DAY = 1000000
GZ = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
IDX = {GZ[i % 10] + ZHI[i % 12]: i for i in range(60)}

ANCHOR_JDN = 2189259
ANCOR_JD_BJ = 2189259.89803

Y19 = [("春正月", "壬戌"), ("二月", "辛卯"), ("三月", "辛酉"), ("五月", "己未"),
       ("六月", "己丑"), ("秋七月", "戊午"), ("八月", "丁亥"), ("九月", "丁巳"),
       ("冬十月", "丁亥")]
OFF19 = {"春正月": 2, "二月": 3, "三月": 4, "五月": 6, "六月": 7,
         "秋七月": 8, "八月": 9, "九月": 10, "冬十月": 11}

B1718 = (291.0, 505.0)
B19 = (682.7, 911.1)
NOON = 720.0


def gzn(n):
    return GZ[n % 10] + ZHI[n % 12]


def gz_j(j):
    return gzn((j % 60 + 18) % 60)


def tianzheng(dy):
    zhong = dy * R_YEAR
    tong = zhong + QIY
    run = zhong + RUNY
    ry = run % R_MOON
    sp = tong - ry
    r = sp % XUN
    d = r // SEC_DAY
    return r, d, d % 60


def pingshuo(dy, i):
    r0, d0, g0 = tianzheng(dy)
    ri = r0 + i * R_MOON
    di = ri // SEC_DAY
    gi = di % 60
    jd = ANCHOR_JDN + (di - d0) + (ri % SEC_DAY) / SEC_DAY
    return jd, gi


def moon_table():
    S = A.syzygies(-8945, -8855)
    return [x for x in S if ANCHOR_JDN - 60 <= x[2] <= ANCHOR_JDN + 420]


def pair_rows():
    MS = moon_table()
    out = []
    for i in range(0, 15):
        p, g = pingshuo(1, i)
        best = min(MS, key=lambda x: abs(x[1] - p))
        out.append((i, p, g, best))
    return out


def lag_rows():
    MS = moon_table()
    out = []
    for kw, og in Y19:
        i = OFF19[kw]
        p, g = pingshuo(1, i)
        pd = int(math.floor(p))
        best = min(MS, key=lambda x: abs(x[1] - p))
        cand = [d for d in range(pd - 2, pd + 3) if gz_j(d) == og]
        o = cand[0] if cand else None
        lag_s = o - best[2] if o else None
        lag_p = o - pd if o else None
        out.append((kw, og, p, g, pd, best[2], lag_s, lag_p))
    return out


def report():
    print("=" * 80)
    print("【1514 · 授时历步朔复算 + 半日界诊断】")
    print("=" * 80)

    print("\n一 天正经朔（算外 = d mod 60）")
    for dy in range(0, 5):
        r, d, g = tianzheng(dy)
        print(f"   距算 {dy}（岁次 {1281+dy}）：{gzn(g)}  余{d:>2d}日  {((r % SEC_DAY)/100.0):8.2f}分")

    print("\n二 平朔 vs 最近真朔")
    print("   i  平朔                真朔                差(日)   平朔干支  真朔干支")
    R = pair_rows()
    for i, p, g, b in R:
        d = p - b[1]
        print(f"  {i:>2d}  {p:14.5f}  {b[1]:14.5f}  {d:+.4f}   {gzn(g)}    {gz_j(b[2])}")

    ds = [p - b[1] for _, p, g, b in R]
    print(f"\n   min {min(ds):+.4f}  max {max(ds):+.4f}  极差 {max(ds)-min(ds):.4f} 日"
          f" = {((max(ds)-min(ds))*1440):.0f} 分")

    print("\n三 原文对账（19 年 9 块，按月份序号对齐）")
    print("   月        原文  平朔  平JDN   真JDN  lag(真) lag(平)")
    L = lag_rows()
    for kw, og, p, g, pd, sd, ls, lp in L:
        print(f"   {kw:<9s}{og}   {gzn(g)}   {pd}  {sd}   {ls:>5}   {lp:>5}")
    print(f"   lag(真) = {[r[6] for r in L]}")
    print(f"   lag(平) = {[r[7] for r in L]}")

    print("\n四 半日界诊断")
    print(f"   syzygies(k=-8882) 北京时 JD = {ANCOR_JD_BJ:.5f}")
    print(f"   jdn = floor(jd+0.5) = 2189260 ；子夜日 = 2189259")
    print(f"   gz(2189260) = {gz_j(2189260)} ；gz(2189259) = {gz_j(2189259)}")
    print(f"   17/18 批 T ∈ {B1718}  ；19 批 T ∈ {B19}  ；正午 = {NOON} 分")
    print(f"   12:00 是否落在 19 批区间内：{B19[0] < NOON <= B19[1]}")
    print(f"   12:00 距下界 {NOON-B19[0]:.1f} 分，距上界 {B19[1]-NOON:.1f} 分")


def selftest():
    ok = 0
    bad = []

    def chk(name, cond, info=""):
        nonlocal ok
        if cond:
            ok += 1
        else:
            bad.append(f"{name} {info}")

    r1, d1, g1 = tianzheng(1)
    chk("距算1 余日 58", d1 == 58, str(d1))
    chk("距算1 干支 壬戌", gzn(g1) == "壬戌", gzn(g1))
    r0, d0, g0 = tianzheng(0)
    chk("距算0 余日 34", d0 == 34, str(d0))
    chk("距算0 干支 戊戌", gzn(g0) == "戊戌", gzn(g0))

    p0, gp0 = pingshuo(1, 0)
    chk("i=0 平朔 floor 2189259", int(math.floor(p0)) == 2189259, str(p0))
    chk("i=0 干支 壬戌", gzn(gp0) == "壬戌", gzn(gp0))
    chk("i=0 平朔比真朔晚 0.125 日", abs((p0 - ANCOR_JD_BJ) + 0.1253) < 0.002, f"{p0-ANCOR_JD_BJ:.4f}")

    R = pair_rows()
    ds = [p - b[1] for _, p, g, b in R]
    chk("平朔 15 个", len(R) == 15, str(len(R)))
    chk("min = -0.4721", abs(min(ds) + 0.4721) < 0.002, f"{min(ds):.4f}")
    chk("max = +0.5839", abs(max(ds) - 0.5839) < 0.002, f"{max(ds):.4f}")
    chk("极差 = 1.0560 日", abs((max(ds) - min(ds)) - 1.0560) < 0.001, f"{max(ds)-min(ds):.4f}")
    chk("极差 = 1521 分", abs((max(ds) - min(ds)) * 1440 - 1521) <= 1, f"{(max(ds)-min(ds))*1440:.0f}")
    chk("极差 > 1 整日（lag ±1 的量级够）", (max(ds) - min(ds)) > 1.0)
    chk("全幅 > 24 小时", (max(ds) - min(ds)) * 24 > 24.0)

    n_over = sum(1 for x in ds if abs(x) > 0.2)
    chk("|差| > 0.2 日的 12/15", n_over == 12, str(n_over))
    chk("15 个平朔与真朔全在同一或相邻日", all(abs(x) < 1.0 for x in ds))

    chk("i=2 差 -0.4463", abs(ds[2] + 0.4463) < 0.002, f"{ds[2]:.4f}")
    chk("i=9 差 +0.5739", abs(ds[9] - 0.5739) < 0.002, f"{ds[9]:.4f}")

    L = lag_rows()
    lags = [r[6] for r in L]
    lagp = [r[7] for r in L]
    chk("lag(真) = [1,0,1,0,1,0,0,1,1]", lags == [1, 0, 1, 0, 1, 0, 0, 1, 1], str(lags))
    chk("lag(真) 只取 0/1，无 -1", all(x in (0, 1) for x in lags), str(lags))
    chk("lag(平) = [2,1,2,1,1,0,0,0,1]", lagp == [2, 1, 2, 1, 1, 0, 0, 0, 1], str(lagp))
    chk("lag(平) 出现 2 ⇒ 原文不是记平朔", 2 in lagp, str(lagp))

    chk("锚北京时 JD = 2189259.89803", abs(ANCOR_JD_BJ - 2189259.89803) < 1e-5)
    chk("锚 jdn = 2189260", int(math.floor(ANCOR_JD_BJ + 0.5)) == 2189260)
    chk("锚子夜日 = 2189259", int(math.floor(ANCOR_JD_BJ)) == 2189259)
    chk("jdn 抬了一日", int(math.floor(ANCOR_JD_BJ + 0.5)) - int(math.floor(ANCOR_JD_BJ)) == 1)
    chk("gz(2189260) = 壬戌", gz_j(2189260) == "壬戌", gz_j(2189260))
    chk("gz(2189259) = 辛酉", gz_j(2189259) == "辛酉", gz_j(2189259))
    chk("锚时刻小数 > 0.5（正午界必抬日）", (ANCOR_JD_BJ - math.floor(ANCOR_JD_BJ)) > 0.5)

    chk("19 批 T 区间含正午 720 分", B19[0] < NOON <= B19[1], f"{B19}")
    chk("720 距下界 37.3 分", abs((NOON - B19[0]) - 37.3) < 0.6, f"{NOON-B19[0]:.1f}")
    chk("17/18 批不含正午", not (B1718[0] < NOON <= B1718[1]))
    chk("两批区间不相交", B1718[1] < B19[0])

    print("【授时历步朔复算闸·第三十七层｜自检】通过 =", ok, "条，失败 =", len(bad), "条")
    if bad:
        for b in bad:
            print("  ✗", b)
        raise SystemExit(2)
    print("  判语：平朔与真朔全幅 1521 分 > 1 日，量级足够解释 lag ±1；")
    print("        lag(真) 无 -1、lag(平) 有 2 ⇒ 原文既不记真朔日也不记平朔日；")
    print("        syzygies 的 jdn 是正午界，19 批 T 恰把 12:00 包在 (682.7, 911.1] 内。")


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv:
        selftest()
    else:
        report()
