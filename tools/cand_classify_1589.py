#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1589：把 1588 筛出的 45 条候选逐条摊开，只抽判据要看的那一小段

1588 只人工判了 7 处（16/05/09/10/11/17/20），其余 38 条一个没读。
这轮不重跑扫描，直接读 data/order_selfproof_1588.json，对每条候选：

1. 列出窗口里每个「次」后面跟的两个字（看它是不是序列信号）
2. 列出每个「在京/在外/京官/外官/两京/内外杂职」的前 6 后 22 字
   —— 判据 A 要问的就是「这个重列，跟的是人还是规矩」

输出一份紧凑表给人工读，不做任何自动判定。
"""

import io
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, 'data', 'order_selfproof_1588.json')
DST = os.path.join(BASE, 'data', 'cand_classify_1589.json')

MARKS = ['在京', '在外', '京官', '外官', '两京', '内外杂职']
CI = '次'


def load(path):
    with io.open(path, encoding='utf-8') as f:
        return json.load(f)


def ci_after(post):
    out = []
    i = 0
    while True:
        j = post.find(CI, i)
        if j < 0:
            break
        out.append(post[j + 1:j + 3])
        i = j + 1
    return out


def mark_spans(post):
    out = []
    for w in MARKS:
        i = 0
        while True:
            j = post.find(w, i)
            if j < 0:
                break
            out.append({
                'w': w,
                'at': j,
                'ctx': post[max(0, j - 6):j + len(w) + 22],
            })
            i = j + 1
    out.sort(key=lambda x: x['at'])
    return out


def main():
    d = load(SRC)
    rows = []
    for book in ('mingshi', 'huidian'):
        for r in d[book]['cand']:
            rows.append({
                'book': book,
                'at': r['at'],
                'pre': r['pre'],
                'n_ci': r['n_ci'],
                'ci_next': ci_after(r['post']),
                'marks': mark_spans(r['post']),
            })
    with io.open(DST, 'w', encoding='utf-8') as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)

    print('候选总数', len(rows), 'written', DST, os.path.getsize(DST))
    print('=' * 70)
    for n, r in enumerate(rows, 1):
        tail = '、'.join([m['w'] + '》' + m['ctx'] for m in r['marks'][:4]])
        print('%02d %s@%d 次=%d 次后=%s' % (n, r['book'], r['at'], r['n_ci'],
                                          ','.join([x for x in r['ci_next'] if x.strip()])[:40]))
        print('   前|' + r['pre'][-34:])
        print('   列|' + tail)


if __name__ == '__main__':
    main()
