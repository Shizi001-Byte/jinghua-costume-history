#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1589：「内外官」前面到底跟过哪些字

1588 判据 A 盯着「后文有没有分述」，撞出 4 处总纲—分述反例。
这一轮换方向：盯「前文」——「内外」前面那个词是什么。

假设：X内外官 的读法，取决于 X 是「实体边界」还是「职司/机构」还是「没有」。
  X=门/城/墙/宫/京/殿/阙  => 空间
  X=职司/机构（军镇、东宫、王府、卫所） => 人事（该机构内官+外僚两班）
  无 X（内外官直接起头） => 词化统称，人事（京官+外官）

本脚本只统计，不判定。把「内外」前 4 字全摊出来，看 X 的分布。
"""

import io
import json
import os
import re
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = {
    'mingshi': os.path.join(BASE, 'tmp1581', 'mingshi.txt'),
    'huidian': os.path.join(BASE, 'tmp1581', 'huidian.txt'),
}
DST = os.path.join(BASE, 'data', 'xboundary_1589.json')

EDGE = '门城牆墙宫京殿阙阙街巷桥津渡关隘塞垒堡营'
# 实体边界字（含变体）
EDGE_SET = set('门城牆墙宫京殿阙街巷桥津渡关隘塞垒堡营塘沟濠河')

PAT = re.compile('内外(官员|官军|官校|官)')


def load(path):
    with io.open(path, encoding='utf-8', errors='ignore') as f:
        return f.read()


def scan(txt, book):
    rows = []
    for m in PAT.finditer(txt):
        at = m.start()
        pre4 = txt[max(0, at - 4):at]
        post_tail = m.group(1)
        rows.append({
            'book': book,
            'at': at,
            'pre4': pre4,
            'tail': post_tail,
            'ctx': txt[max(0, at - 14):at + len(m.group(0)) + 14].replace('\n', ' '),
        })
    return rows


def classify_x(pre4):
    """取紧邻的一字看是不是界标；没有 X 返回 'NONE'"""
    if not pre4:
        return 'NONE', ''
    last = pre4[-1]
    if last in EDGE_SET:
        return 'EDGE', last
    if last in '、，。○　 0123456789':
        return 'NONE', last
    return 'OTHER', pre4[-2:]


def main():
    out = {}
    for book, path in BOOKS.items():
        txt = load(path)
        rows = scan(txt, book)
        out[book] = {'chars': len(txt), 'n': len(rows), 'rows': rows}
        print('=' * 66)
        print(book, 'chars', len(txt), '内外官*', len(rows))
        cnt = Counter()
        for r in rows:
            kind, _ = classify_x(r['pre4'])
            cnt[kind] += 1
        print('  前一字类型:', dict(cnt))
        edge = Counter()
        other = Counter()
        for r in rows:
            kind, key = classify_x(r['pre4'])
            if kind == 'EDGE':
                edge[key] += 1
            elif kind == 'OTHER':
                other[r['pre4']] += 1
        print('  界标字 Top15:', edge.most_common(15))
        print('  非界标前4字 Top25:', other.most_common(25))

    with io.open(DST, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print('written', DST, os.path.getsize(DST))


if __name__ == '__main__':
    main()
