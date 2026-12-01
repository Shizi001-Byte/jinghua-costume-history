# -*- coding: utf-8 -*-
# 1585：给「内外」做全书搭配统计——检验 1584 判据，并处理 1584 自陈的最大威胁
# 威胁：『守门内外官』或可按空间（门里门外）读。若空间读成立，1584 全轮作废。
# 检验法：若「内外」可作空间词，则它应与地点名词直接搭配（X内外 / 内外X，X∈城·门·宫·库·府）。
# 若全书「门内外」「内外门」这类三字连文极稀或为零，则空间读缺语法先例。
import io
import os
import re
import json
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(BASE, 'tmp1581')
BOOKS = [('mingshi', os.path.join(TMP, 'mingshi.txt')),
         ('huidian', os.path.join(TMP, 'huidian.txt'))]
PLACE = '城门宫库府垣阙阙禁苑市坊院司寺观仓场'
PAT = re.compile('内外')

def load(p):
    with io.open(p, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()

def scan(text):
    nxt1 = Counter()
    prv1 = Counter()
    loc = []
    for m in PAT.finditer(text):
        i = m.start()
        a = text[i - 1] if i >= 1 else '^'
        b = text[i + 2] if i + 2 < len(text) else '$'
        nxt1[b] += 1
        prv1[a] += 1
        if a in PLACE or b in PLACE:
            loc.append((i, text[max(0, i - 8):i + 10]))
    return nxt1, prv1, loc

def tri(text, pats):
    out = {}
    for p in pats:
        out[p] = len(re.findall(p, text))
    return out

def main():
    res = {'books': {}}
    for name, p in BOOKS:
        t = load(p)
        nxt1, prv1, loc = scan(t)
        res['books'][name] = {
            'chars': len(t),
            'total_neiwai': len(PAT.findall(t)),
            'nxt1_top': nxt1.most_common(30),
            'prv1_top': prv1.most_common(30),
            'place_adjacent': len(loc),
            'place_rows': [{'at': i, 'ctx': c} for i, c in loc][:200],
            'tri': tri(t, ['门内外', '内外门', '城内外', '内外城', '宫内外', '内外宫',
                           '内外官', '内外臣', '内外官军', '内外官员', '内外人等',
                           '京城内外', '皇城内外', '内外衙门', '内外诸司']),
        }
    out = os.path.join(BASE, 'data', 'neiwai_1585.json')
    with io.open(out, 'w', encoding='utf-8') as f:
        f.write(json.dumps(res, ensure_ascii=False, indent=1))
    print('written', out, os.path.getsize(out), 'B')
    for k, v in res['books'].items():
        print('==', k, 'chars', v['chars'], 'total', v['total_neiwai'], 'place_adj', v['place_adjacent'])
        print('  tri', v['tri'])
        print('  nxt1', v['nxt1_top'][:12])
        print('  prv1', v['prv1_top'][:12])

if __name__ == '__main__':
    main()
