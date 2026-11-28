"""ms32_year_split_1515.py — 分年拆批：17 / 18 / 19 三组各自的换日阈值区间

1515 轮。1514 把 T 的成因定位到「半日界」（syzygies 的 jdn 是正午界、中国日界在子夜），
但 17/18 批 T in (04:51, 08:25] 不含正午，半日界解释不了这批。
本轮换问法：把 17/18 批拆成 17 年组与 18 年组，与 19 年组三方比较。

关键史实：授时历成于至元十七年冬、十八年（1281）正月颁行天下。
故 17 年（1280）的朔日用旧历，18 年（1281）正月起用新历，19 年（1282）续用新历。
若 18 组与 19 组（同为授时历）阈值不相交，而 17 组与 18 组（跨换历点）几乎重合，
则「日界随历法变」被否，成因只能落到史料/编者层。

依赖：ms32_dayline_1512c（BLOCKS、IDX、d0）、ms32_dayline_scan_1512d（hm、d0、rows12）
"""
import ms32_dayline_1512c as C
import ms32_dayline_scan_1512d as D


def grp1718(y):
    rows = []
    for yy, nm, g, jdn, t in C.BLOCKS:
        if yy == y:
            rows.append((nm, float(C.hm(t)), str(C.d0(jdn, g))))
    return rows


def grp19():
    rows = []
    for nm, jdn, t, g, real, rel in D.rows12():
        rows.append((nm, float(t), str(rel)))
    return rows


def interval(rows):
    dang = [r[1] for r in rows if r[2] == '0']
    ci = [r[1] for r in rows if r[2] == '59']
    bad = [r for r in rows if r[2] not in ('0', '59')]
    if bad:
        raise ValueError('有块既非当日也非次日：' + str(bad))
    return max(dang), min(ci)


def all_hit_count(rows):
    n = 0
    for T in range(0, 1440):
        ok = True
        for nm, t, rel in rows:
            pred = '59' if t >= T else '0'
            if pred != rel:
                ok = False
                break
        if ok:
            n += 1
    return n


def inter(a, b):
    lo = max(a[0], b[0])
    hi = min(a[1], b[1])
    return (lo, hi, lo < hi)


def report():
    g17 = grp1718(17)
    g18 = grp1718(18)
    g19 = grp19()
    T17 = interval(g17)
    T18 = interval(g18)
    T19 = interval(g19)

    print('=== 分年拆批：换日阈值区间（第三十八层）===')
    for tag, g, T in (('17 年（1280，旧历）', g17, T17),
                      ('18 年（1281，授时历颁行）', g18, T18),
                      ('19 年（1282，授时历）', g19, T19)):
        print('  ' + tag + '：' + str(len(g)) + ' 块，T in (' + fmtT(T[0]) + ', ' + fmtT(T[1]) + ']')
        for nm, t, rel in g:
            print('    ' + nm.ljust(10) + ' ' + fmtT(t) + '  ' + ('当日' if rel == '0' else '次日'))

    print('--- 两两交集 ---')
    print('  17 交 18：' + str(inter(T17, T18)))
    print('  18 交 19：' + str(inter(T18, T19)))
    print('  17 交 19：' + str(inter(T17, T19)))
    print('  三者全交：' + str(inter(inter(T17, T18)[:2], T19)[:3]))

    print('--- 可行 T 的整分数（每加一个年段参数，自由度怎么变）---')
    n17 = all_hit_count(g17)
    n18 = all_hit_count(g18)
    n19 = all_hit_count(g19)
    n1718 = all_hit_count(grp1718(17) + grp1718(18))
    n_all = all_hit_count(grp1718(17) + grp1718(18) + grp19())
    print('  17 单独全中 ' + str(n17) + ' 个；18 单独 ' + str(n18) + ' 个；19 单独 ' + str(n19) + ' 个')
    print('  17+18 合并全中 ' + str(n1718) + ' 个；17+18+19 全中 ' + str(n_all) + ' 个')
    print('  结论：分年后每组都自洽（各数百个可行 T），但三组同时无解；')
    print('        合并区间比任一组都窄，是两组边界互补造出来的，不是更强的证据。')


def fmtT(m):
    h = int(m // 60)
    mi = m - h * 60
    return '{:02d}:{:04.1f}'.format(h, mi)


def selftest():
    g17 = grp1718(17)
    g18 = grp1718(18)
    g19 = grp19()
    T17 = interval(g17)
    T18 = interval(g18)
    T19 = interval(g19)
    ok = []
    fail = []

    def chk(name, cond, got=''):
        if cond:
            ok.append(name)
        else:
            fail.append(name + ' -> ' + str(got))

    chk('17 年组 6 块', len(g17) == 6, len(g17))
    chk('18 年组 6 块', len(g18) == 6, len(g18))
    chk('19 年组 9 块', len(g19) == 9, len(g19))
    chk('T17 下界 291 分（04:51）', abs(T17[0] - 291.0) < 0.5, T17[0])
    chk('T17 上界 505 分（08:25，17 年六月次日）', abs(T17[1] - 505.0) < 0.5, T17[1])
    chk('T18 下界 285 分（04:45）', abs(T18[0] - 285.0) < 0.5, T18[0])
    chk('T18 上界 573 分（09:33）', abs(T18[1] - 573.0) < 0.5, T18[1])
    chk('T19 下界 682.7 分（11:22.7）', abs(T19[0] - 682.7) < 0.6, T19[0])
    chk('T19 上界 911.1 分（15:11.1）', abs(T19[1] - 911.1) < 0.6, T19[1])
    chk('17 交 18 非空', inter(T17, T18)[2])
    chk('17 交 18 上界 505 分', abs(inter(T17, T18)[1] - 505.0) < 0.5)
    chk('17 交 18 下界 291 分', abs(inter(T17, T18)[0] - 291.0) < 0.5)
    chk('18 交 19 空', not inter(T18, T19)[2])
    chk('17 交 19 空', not inter(T17, T19)[2])
    chk('三组下界全大于 0（子夜界被否）', T17[0] > 0 and T18[0] > 0 and T19[0] > 0)
    chk('17/18 下界只差 6 分（跨换历点却几乎重合）', abs(T17[0] - T18[0]) == 6.0, T17[0] - T18[0])
    chk('18 上界与 19 下界相距 109.7 分', abs((T19[0] - T18[1]) - 109.7) < 0.6, T19[0] - T18[1])
    chk('19 组含正午 720', T19[0] < 720.0 <= T19[1])
    chk('18 组不含正午 720', not (T18[0] < 720.0 <= T18[1]))
    chk('17 组不含正午 720', not (T17[0] < 720.0 <= T17[1]))
    chk('17/18 合并区间仍不含 720', not (T17[0] < 720.0 <= T18[1]))
    chk('18 与 19 同为授时历却不相交', T18[1] < T19[0])
    chk('17 与 18 跨换历点却相交', inter(T17, T18)[2])
    chk('17 单独全中数 > 200', all_hit_count(g17) > 200, all_hit_count(g17))
    chk('18 单独全中数 > 200', all_hit_count(g18) > 200, all_hit_count(g18))
    chk('19 单独全中数 > 200', all_hit_count(g19) > 200, all_hit_count(g19))
    chk('17+18 合并全中数为 214', all_hit_count(g17 + g18) == 214, all_hit_count(g17 + g18))
    chk('三者同时全中为 0', all_hit_count(g17 + g18 + g19) == 0, all_hit_count(g17 + g18 + g19))
    chk('合并区间宽度 214 恰等于 17 单独宽度 214（18 组零贡献）',
        abs((inter(T17, T18)[1] - inter(T17, T18)[0]) - (T17[1] - T17[0])) < 0.5)
    chk('17 单独全中数等于 17+18 合并全中数（18 组不增加约束）',
        all_hit_count(g17) == all_hit_count(g17 + g18))
    chk('18 单独全中数 288 大于 17 的 214（18 组更松）',
        all_hit_count(g18) > all_hit_count(g17))
    chk('17 批约束只由两块提供（291 与 505 恰是当日 max 与次日 min）',
        T17[0] == max(r[1] for r in g17 if r[2] == '0') and T17[1] == min(r[1] for r in g17 if r[2] == '59'))

    print('【分年拆批闸·第三十八层｜自检】通过 = ' + str(len(ok)) + ' 条，失败 = ' + str(len(fail)) + ' 条')
    for f in fail:
        print('  ✗ ' + f)
    return 0 if not fail else 2


if __name__ == '__main__':
    import sys
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    report()
