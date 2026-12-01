#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1588：把 1587 立的「同段次序自证」判据拿去撞全库

判据只用过一次就不算判据。这里做的是给它量一个适用面：
1. 扫两书全部「内外」
2. 看它是否落在一个「有序次」的段落里（后文出现 >=2 个「次」）
3. 看后文有没有把人在「京／外」上重列（在京／在外／京官／外官／两京／内外杂职）
两条都中 => 候选，判据自称可判

本脚本只负责筛候选，不判对错。对错在笔记里人工判。
"""

import io
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = {
    'mingshi': os.path.join(BASE, 'tmp1581', 'mingshi.txt'),
    'huidian': os.path.join(BASE, 'tmp1581', 'huidian.txt'),
}
KEY = '内外'
POST = 500
PRE = 60
ORDER_MARK = '次'
RELIST = ['在京', '在外', '京官', '外官', '两京', '内外杂职']


def load(path):
    with io.open(path, encoding='utf-8', errors='ignore') as f:
        return f.read()


def find_all(txt, key):
    out = []
    i = 0
    while True:
        j = txt.find(key, i)
        if j < 0:
            break
        out.append(j)
        i = j + 1
    return out


def scan(txt):
    rows = []
    for at in find_all(txt, KEY):
        post = txt[at:at + POST]
        pre = txt[max(0, at - PRE):at]
        n_ci = post.count(ORDER_MARK)
        relist = [w for w in RELIST if w in post]
        rows.append({
            'at': at,
            'pre': pre.replace('\n', ' '),
            'post': post.replace('\n', ' '),
            'n_ci': n_ci,
            'relist': relist,
        })
    return rows


def main():
    out = {}
    for name, path in BOOKS.items():
        txt = load(path)
        rows = scan(txt)
        cand = [r for r in rows if r['n_ci'] >= 2 and r['relist']]
        out[name] = {
            'chars': len(txt),
            'total': len(rows),
            'n_cand': len(cand),
            'cand': cand,
        }
        print(name, 'chars', len(txt), '内外', len(rows), '候选', len(cand))
        for r in cand:
            print('  at', r['at'], '次', r['n_ci'], '重列', r['relist'])
    dst = os.path.join(BASE, 'data', 'order_selfproof_1588.json')
    with io.open(dst, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print('written', dst, os.path.getsize(dst))


if __name__ == '__main__':
    main()
