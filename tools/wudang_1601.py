# -*- coding: utf-8 -*-
"""1601：洪武元年/四年/五年三版命妇冠，逐字读，查有没有「材质层」「花种层」，以及各版分几档。"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MS = os.path.join(ROOT, 'tmp1581', 'mingshi.txt')
HD = os.path.join(ROOT, 'tmp1581', 'huidian.txt')
OUT = os.path.join(ROOT, 'tmp1601')
os.makedirs(OUT, exist_ok=True)


def rd(p):
    return io.open(p, encoding='utf-8', errors='ignore').read()


def main():
    ms = rd(MS)
    hd = rd(HD)
    seg = {'V1_元年': (622828, 623124), 'V2_四年': (623124, 623448), 'V3_五年': (623448, 624547)}
    buf = []
    for name, (a, b) in seg.items():
        t = ms[a:b]
        buf.append('=' * 70)
        buf.append('%s  偏移 %d-%d  字数 %d' % (name, a, b, len(t)))
        buf.append('=' * 70)
        buf.append(t)
        # 计数
        buf.append('--- 计量 ---')
        for w in ('品', '金', '银', '抹金银', '镀金', '牡丹', '月桂', '花钗', '树', '株', '翟', '珠', '翠', '特髻', '假鬓'):
            buf.append('  %-6s %d' % (w, t.count(w)))
        buf.append('')
    text = '\n'.join(buf)
    io.open(os.path.join(OUT, 'mingshi_v123.txt'), 'w', encoding='utf-8').write(text)
    print(text[:200])
    print('...')
    print('WROTE', len(text), 'chars')

    # 会典 洪武三年定 外命妇段
    print('=' * 70)
    print('会典 @617872 起 1400 字')
    print('=' * 70)
    h = hd[617872:619272]
    print(h)
    io.open(os.path.join(OUT, 'huidian_3nian.txt'), 'w', encoding='utf-8').write(h)


main()
