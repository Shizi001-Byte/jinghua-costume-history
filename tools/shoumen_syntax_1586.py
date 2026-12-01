#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1586：把「守门」这个词的句法地位数出来（会典／明史）

只做三件事：
1. 计数（出现几次）
2. 取上下文（前 6 字、后 8 字）
3. 按后接首字做粗归类（PERSONISH / VERBISH / OTHER）

判断不在这里。这里只负责把「后接什么」摆到桌面上。
"""

import io
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = {
    'mingshi': os.path.join(BASE, 'tmp1581', 'mingshi.txt'),
    'huidian': os.path.join(BASE, 'tmp1581', 'huidian.txt'),
}
HEAD_PERSON = set('官军卒校旗士户总挥监臣史事戚相领等各将兵员铺')
HEAD_VERB = set('不勿毋严谨怠者之必当须宜在於于以则即')


def load(path):
    with io.open(path, encoding='utf-8', errors='ignore') as f:
        return f.read()


def scan(txt, key='守门', pre=6, post=8):
    rows = []
    n = len(txt)
    i = 0
    while True:
        j = txt.find(key, i)
        if j < 0:
            break
        a = max(0, j - pre)
        b = min(n, j + len(key) + post)
        rows.append((j, txt[a:j], txt[j + len(key):b]))
        i = j + 1
    return rows


def tally(seq):
    d = {}
    for k in seq:
        d[k] = d.get(k, 0) + 1
    return sorted(d.items(), key=lambda x: -x[1])


def main():
    out = {}
    for name, path in BOOKS.items():
        txt = load(path)
        rows = scan(txt)
        nxt1, nxt2, prv1 = [], [], []
        cls = {'PERSONISH': 0, 'VERBISH': 0, 'OTHER': 0}
        detail = []
        for at, pre, post in rows:
            if post:
                nxt1.append(post[0])
                nxt2.append(post[:2])
            if pre:
                prv1.append(pre[-1])
            head = post[0] if post else ''
            if head in HEAD_PERSON:
                c = 'PERSONISH'
            elif head in HEAD_VERB:
                c = 'VERBISH'
            else:
                c = 'OTHER'
            cls[c] += 1
            detail.append({'at': at, 'pre': pre, 'post': post, 'cls': c})
        out[name] = {
            'chars': len(txt),
            'total': len(rows),
            'nxt1_top': tally(nxt1)[:40],
            'nxt2_top': tally(nxt2)[:40],
            'prv1_top': tally(prv1)[:20],
            'cls': cls,
            'rows': detail,
        }
        print(name, 'chars', len(txt), 'hits', len(rows), cls)
    dst = os.path.join(BASE, 'data', 'shoumen_syntax_1586.json')
    with io.open(dst, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('written', dst, os.path.getsize(dst))


if __name__ == '__main__':
    main()
