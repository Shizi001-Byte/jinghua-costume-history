# -*- coding: utf-8 -*-
"""1597c：会典/职掌的乐舞生冠服在哪；集礼四坛舞生服色对照。"""
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = {
    '明史': os.path.join(ROOT, 'tmp1581', 'mingshi.txt'),
    '会典': os.path.join(ROOT, 'tmp1581', 'huidian.txt'),
    '集礼': os.path.join(ROOT, 'tmp1596', 'jili.txt'),
    '职掌': os.path.join(ROOT, 'tmp1596', 'zhizhang.txt'),
}


def main():
    t = {k: io.open(v, encoding='utf-8', errors='ignore').read() for k, v in P.items()}

    for w in ['乐舞生冠服', '舞生冠服', '协律郎冠服', '乐工冠服', '乐工服色', '舞士']:
        print('词 %s : ' % w + ' | '.join('%s=%d' % (k, t[k].count(w)) for k in t))
    print()

    print('==== 集礼 舞士一人 各处（每坛一段起点） ====')
    s = t['集礼']
    for m in re.finditer('舞士一人', s):
        i = m.start()
        print(i, s[i:i + 150].replace('\n', '⏎'))
    print()

    print('==== 会典 舞生 后 30 处（找冠服段） ====')
    s2 = t['会典']
    hits = [m.start() for m in re.finditer('舞生', s2)]
    print('total', len(hits))
    for i in hits[-30:]:
        print(i, s2[max(0, i - 60):i + 100].replace('\n', '⏎'))


main()
