# -*- coding: utf-8 -*-
"""1600：会典二十六年珠翟段逐品数 vs 明史四档。"""
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = io.open(os.path.join(ROOT, 'tmp1581', 'huidian.txt'), encoding='utf-8', errors='ignore').read()

POS = [618487, 618498, 618566, 618707, 618851]


def dump():
    out = []
    for p in POS:
        seg = T[max(0, p - 260):p + 620]
        out.append('=' * 20 + ' @%d ' % p + '=' * 20)
        out.append(seg.replace('\n', ' '))
        out.append('')
    return '\n'.join(out)


def pin_nums():
    """把会典段里「N品…珠翟N个」抽出来。"""
    rows = []
    for p in POS:
        seg = T[max(0, p - 400):p + 300]
        for m in re.finditer(r'([一二三四五六七八九])品', seg):
            rows.append((p, m.group(1) + '品', seg[m.start():m.start() + 120].replace('\n', ' ')))
    return rows


def main():
    io.open(os.path.join(ROOT, 'tmp1600', 'huidian_zhudi.txt'), 'w', encoding='utf-8').write(dump())
    print('--- 珠翟 全部出现 ---')
    for m in re.finditer('珠翟', T):
        print(m.start(), T[m.start() - 30:m.start() + 90].replace('\n', ' '))
    print()
    print('--- 逐品行 ---')
    seen = set()
    for p, pin, s in pin_nums():
        k = (p, pin)
        if k in seen:
            continue
        seen.add(k)
        print(p, pin, s[:110])


main()
