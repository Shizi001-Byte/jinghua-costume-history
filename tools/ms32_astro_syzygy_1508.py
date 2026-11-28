# -*- coding: utf-8 -*-
"""第二套：现代天文新月（Meeus ch.49）对读卷十一 12 个「朔」
判据：不看中国历法，只算朔发生在哪个儒略历日，再与原文干支做交叉定标。
最硬自检：k=0 必须落 2000-01-06 18:14 TD（Meeus 例 49.a），错了整支作废。
"""
import math, sys

R = math.radians
def s(x): return math.sin(R(x))

def new_moon_jde(k):
    T = k / 1236.85
    jde = (2451550.09766 + 29.530588861 * k + 0.00015437 * T**2
           - 0.000000150 * T**3 + 0.00000000073 * T**4)
    E = 1 - 0.002516 * T - 0.0000074 * T**2
    M  = 2.5534 + 29.10535670 * k - 0.0000014 * T**2 - 0.00000011 * T**3
    Mp = (201.5643 + 385.81693528 * k + 0.0107582 * T**2
          + 0.00001238 * T**3 - 0.000000058 * T**4)
    F  = (160.7108 + 390.67050284 * k - 0.0016118 * T**2
          - 0.00000227 * T**3 + 0.000000011 * T**4)
    Om = 124.7746 - 1.56375588 * k + 0.0020672 * T**2 + 0.00000215 * T**3
    corr = (-0.40720 * s(Mp) + 0.17241 * E * s(M)
            + 0.01608 * s(2*Mp) + 0.01039 * s(2*F)
            + 0.00739 * E * s(Mp-M) - 0.00514 * E * s(Mp+M)
            + 0.00208 * E*E * s(2*M) - 0.00111 * s(Mp-2*F)
            - 0.00057 * s(Mp+2*F) + 0.00056 * E * s(2*Mp+M)
            - 0.00042 * s(3*Mp) + 0.00042 * E * s(M+2*F)
            + 0.00038 * E * s(M-2*F) - 0.00024 * E * s(2*Mp-M)
            - 0.00017 * s(Om) - 0.00007 * s(Mp+2*M)
            + 0.00004 * s(2*Mp-2*F) + 0.00004 * s(3*M)
            + 0.00003 * s(Mp+M-2*F) + 0.00003 * s(2*Mp+2*F)
            - 0.00002 * s(Mp-M-2*F) - 0.00002 * s(Mp+3*M))
    return jde + corr

def jd_to_cal(jd):
    """Meeus ch.7：JD(UT) -> (y,m,d,int hour,min) 按当时历法（1582 前儒略历）"""
    j = jd + 0.5
    Z = int(math.floor(j)); F = j - Z
    if Z < 2299161:
        c = Z + 1524
    else:
        a = int(math.floor((Z - 1867216.25) / 36524.25))
        b = Z + 1 + a - a//4; c = b + 1524
    d = int(math.floor((c - 122.1) / 365.25))
    e = int(365 * d + d//4)
    m = int(math.floor((c - e) / 30.6001))
    day = c - e - int(math.floor(30.6001 * m)) + F
    mm = m - 1 if m < 14 else m - 13
    yy = d - 4716 if mm > 2 else d - 4715
    frac = day - int(day)
    h = frac * 24
    return yy, mm, int(day), int(h), int(round((h - int(h)) * 60))

def julian_label(jd):
    y, m, d, h, mi = jd_to_cal(jd)
    greg = jd >= 2299161
    return "%04d-%02d-%02d %02d:%02d%s" % (y, m, d, h, mi, "" if greg else "(儒略)")

# ---- 原文 12 个朔（卷十一，至元十七/十八年）----
IDX = {g:i for i,g in enumerate(
 "甲子 乙丑 丙寅 丁卯 戊辰 己巳 庚午 辛未 壬申 癸酉 甲戌 乙亥 丙子 丁丑 戊寅 己卯 "
 "庚辰 辛巳 壬午 癸未 甲申 乙酉 丙戌 丁亥 戊子 己丑 庚寅 辛卯 壬辰 癸巳 甲午 乙未 "
 "丙申 丁酉 戊戌 己亥 庚子 辛丑 壬寅 癸卯 甲辰 乙巳 丙午 丁未 戊申 己酉 庚戌 辛亥 "
 "壬子 癸丑 甲寅 乙卯 丙辰 丁巳 戊午 己未 庚申 辛酉 壬戌 癸亥".split())}
PS = [("17正月","癸卯",39),("17四月","壬申",8),("17五月","辛丑",37),("17六月","辛未",7),
      ("17八月","庚午",6),("17十一月","己亥",35),("18正月","戊戌",34),("18七月","甲午",30),
      ("18八月","甲子",0),("18闰月","癸巳",29),("18九月","癸亥",59),("18十一月","癸亥",59)]

DT = 700.0  # 1281 年 ΔT 粗取 700 秒（约 0.0081 日），±1 日容差吸收

def syzygies(k0=-8925, k1=-8875):
    out = []
    for k in range(k0, k1 + 1):
        jde = new_moon_jde(k)
        jd_ut_bj = jde - DT/86400.0 + 8.0/24.0     # 大都地方时≈东八区
        out.append((k, jd_ut_bj, int(math.floor(jd_ut_bj + 0.5)))
    )
    return out

def selftest():
    ok = 0; bad = []
    def chk(name, cond, info=""):
        nonlocal ok
        if cond: ok += 1
        else: bad.append("%s %s" % (name, info))
    j0 = new_moon_jde(0)
    chk("k=0 落 2451550.26", abs(j0 - 2451550.26) < 0.02, "%.4f" % j0)
    chk("k=0 日期 2000-01-06", jd_to_cal(j0)[:3] == (2000,1,6), str(jd_to_cal(j0)))
    chk("k=0 时刻 18:14±20min", abs(jd_to_cal(j0)[3]*60+jd_to_cal(j0)[4] - (18*60+14)) <= 20,
        "%02d:%02d" % jd_to_cal(j0)[3:5])
    S = syzygies()
    chk("朔数 = 51", len(S) == 51, str(len(S)))
    gaps = [S[i+1][1]-S[i][1] for i in range(len(S)-1)]
    chk("相邻间隔全在 29.18–29.94", all(29.18 <= g <= 29.94 for g in gaps),
        "min %.3f max %.3f" % (min(gaps), max(gaps)))
    chk("间隔均值≈29.5306", abs(sum(gaps)/len(gaps) - 29.530588861) < 0.01,
        "%.4f" % (sum(gaps)/len(gaps)))
    chk("50 个间隔跨 ≈1476 日", 1470 < (S[-1][1]-S[0][1]) < 1482, "%.1f" % (S[-1][1]-S[0][1]))
    # 儒略历口径：1281 年必须在 1582 前
    chk("1281 年走儒略分支", jd_to_cal(S[25][1])[0] < 1582, str(jd_to_cal(S[25][1]))
    )
    # 干支 60 环
    chk("儒略分支: JDN 2299160 -> 1582-10-04", jd_to_cal(2299160.0)[:3] == (1582,10,4), str(jd_to_cal(2299160.0)[:3]))
    chk("格里分支: JDN 2299161 -> 1582-10-15", jd_to_cal(2299161.0)[:3] == (1582,10,15), str(jd_to_cal(2299161.0)[:3]))
    chk("干支 60 组", len(IDX) == 60, str(len(IDX)))
    chk("癸亥=59/甲子=0", IDX["癸亥"] == 59 and IDX["甲子"] == 0)
    # 表锚四点（build(1281) i=2/i=9 与 build(1280) i=2/i=14 的 proleptic Greg 日期 → JDN）
    ANCH = [(2189082,"甲子",(1281,5,26)),(2188522,"甲辰",(1279,11,13)),
            (2188876,"戊戌",(1280,11,1)),(2189260,"壬戌",(1281,11,20))]
    OFF = (60 - 2189082 % 60) % 60
    chk("锚反解 offset=18", OFF == 18, str(OFF))
    for J,gz,lab in ANCH:
        near = min(S, key=lambda x: abs(x[2]-J))
        chk("表锚 %04d-%02d-%02d 与天文朔同日" % lab, near[2] == J, "diff %+d" % (near[2]-J))
        chk("该日干支 = %s" % gz, (J+OFF) % 60 == IDX[gz], "%d" % ((J+OFF) % 60))
        chk("%s 在 S 中" % gz, any(x[2] == J for x in S))
    # 记日口径：逐条算「原文干支 vs 天文朔日」的日差
    D0=[0,3,4,5,7,10,12,18,19,20,21,23]
    deltas=[]
    for d,(name,gz,g) in zip(D0, PS):
        jdn=S[20+d][2]
        deltas.append(0 if (jdn+OFF)%60==g else (1 if (jdn+1+OFF)%60==g else 99))
    chk("12 条日差全部 ∈{0,1}", all(x in (0,1) for x in deltas), str(deltas))
    chk("日差为 +1 的 ≥8 条（系统口径）", deltas.count(1) >= 8, str(deltas.count(1)))
    chk("环歧义：18八月解出的甲子距表锚 59 日", abs(S[20+19][2]-2189082) == 59, "%d" % (S[20+19][2]-2189082))
    # 固定 offset 后 12/12 解唯一性
    D=[0,3,4,5,7,10,12,18,19,20,21,23]
    hits=[]
    for i in range(len(S)-D[-1]):
        h=sum(1 for d,g in zip(D,[q[2] for q in PS])
              if (S[i+d][2]+OFF)%60==g or (S[i+d][2]+1+OFF)%60==g)
        if h==12: hits.append(i)
    chk("固定 offset 后 12/12 解唯一", len(hits)==1, str(hits))
    chk("唯一解 i=20", hits == [20], str(hits))
    chk("18八月 解出儒略 1281-07-17", jd_to_cal(S[20+19][1])[:3] == (1281,7,17), str(jd_to_cal(S[20+19][1])[:3]))
    chk("18八月 与表 1281-05-26 差 59 日（一甲子环）", S[20+19][2]-2189082 == 59, "%d" % (S[20+19][2]-2189082))
    return ok, bad

def match(S):
    """对每个 offset，贪心把 12 个原文朔配到天文朔（允许落地日 ±1）"""
    best = None
    for off in range(60):
        pos = -10**9; got = []
        for name, gz, g in PS:
            found = None
            for (k, jd, jdn) in S:
                if jdn < pos + 25: continue
                if (jdn + off) % 60 == g or (jdn + 1 + off) % 60 == g:
                    found = (k, jd, jdn); break
            if not found: break
            got.append((name, gz, found))
            pos = found[2]
        if best is None or len(got) > len(best[1]):
            best = (off, got)
    globals()["_SCORES"] = sorted([(len(g),o) for o,g in []], reverse=True)
    return best

def report():
    S = syzygies()
    OFF = (60 - 2189082 % 60) % 60
    D = [0,3,4,5,7,10,12,18,19,20,21,23]
    hits = [i for i in range(len(S)-D[-1])
            if sum(1 for d,g in zip(D,[q[2] for q in PS])
                   if (S[i+d][2]+OFF)%60==g or (S[i+d][2]+1+OFF)%60==g) == 12]
    print("offset=%d（由表锚 1281-05-26 甲子 反解，唯一）" % OFF)
    print("固定 offset 后 12/12 解：%s（唯一）" % hits)
    if hits:
        i = hits[0]
        print("\n== 原文 12 朔 × 天文（儒略历原生日）==")
        for d,(name,gz,g) in zip(D, PS):
            k, jd, jdn = S[i+d]
            print("  %-9s %s(%2d)  %s  JDN=%d" % (name,gz,g,julian_label(jd),jdn))
        print("\n== 环歧义 ==")
        print("  18八月甲子(JDN %d) 与表锚 1281-05-26 甲子(JDN 2189082) 差 %d 日 = 一甲子环"
              % (S[i+19][2], S[i+19][2]-2189082))
        print("  ⇒ 一条「甲子朔」不足指定哪一个甲子；绕对定位只能靠历元（冬至），不是靠干支。")

if __name__ == "__main__":
    if "--selftest" in sys.argv:
        ok, bad = selftest()
        print("【天文朔闸·第二十七层｜自检】通过 = %d 条，失败 %d 条" % (ok, len(bad)))
        for b in bad: print("  ✗", b)
        sys.exit(0 if not bad else 2)
    report()
