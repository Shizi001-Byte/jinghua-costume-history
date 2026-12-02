# -*- coding: utf-8 -*-
"""1599：明史命妇五版 vs 集礼国朝段——同一年？同一批人？"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MS = os.path.join(ROOT, 'tmp1581', 'mingshi.txt')
JL = os.path.join(ROOT, 'tmp1596', 'jili.txt')
OUT = os.path.join(ROOT, 'tmp1599', 'dump1.txt')


def w(buf, s):
    buf.append(s)


def main():
    os.makedirs(os.path.join(ROOT, 'tmp1599'), exist_ok=True)
    ms = io.open(MS, encoding='utf-8').read()
    jl = io.open(JL, encoding='utf-8').read()
    b = []

    w(b, '=' * 70)
    w(b, '【一】明史命妇段 622700–625300 五个版本切分')
    seg = ms[622700:625300]
    marks = [622828, 623124, 623448, 624547, 624770]
    for i, m in enumerate(marks):
        end = marks[i + 1] if i + 1 < len(marks) else 625300
        t = ms[m:end]
        w(b, '--- V%d @%d len=%d ---' % (i + 1, m, len(t)))
        w(b, t)
        w(b, '')

    w(b, '=' * 70)
    w(b, '【二】集礼 @385370 国朝内外命妇段 1030 字')
    w(b, jl[385370:385370 + 1100])
    w(b, '')

    w(b, '=' * 70)
    w(b, '【三】集礼全书「洪武」出现位置（前后 40 字）')
    p = 0
    n = 0
    while True:
        p = jl.find('洪武', p)
        if p < 0:
            break
        n += 1
        w(b, '@%d  %s' % (p, jl[max(0, p - 40):p + 50].replace('\n', ' ')))
        p += 2
    w(b, '集礼「洪武」共 %d 处' % n)
    w(b, '')

    w(b, '=' * 70)
    w(b, '【四】明史命妇段 622700–625300 内「花钗」「翠松」「山松」「特髻」位置')
    for kw in ['花钗', '翠松', '山松', '特髻', '金翟', '珠翟']:
        ps = []
        p = 622700
        while True:
            p = ms.find(kw, p, 625300)
            if p < 0:
                break
            ps.append(p)
            p += 2
        w(b, '%s: %d 处 %s' % (kw, len(ps), ps))

    io.open(OUT, 'w', encoding='utf-8').write('\n'.join(b))
    print('written', OUT, sum(len(x) for x in b))


main()
