#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1587：把「守门内外」三处的邻域摆出来

只做两件事：
1. 找全「守门内外」，取前后各 240 字
2. 数邻域里的空间词与人事词（只数，不判）

判断不在这里。这里只负责把「这段话在说什么」摆到桌面上。
"""

import io
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = {
    'mingshi': os.path.join(BASE, 'tmp1581', 'mingshi.txt'),
    'huidian': os.path.join(BASE, 'tmp1581', 'huidian.txt'),
}
SPACE_WORDS = ['门', '城', '殿', '丹墀', '桥', '街', '闕', '阙', '墙', '内外']
RANK_WORDS = ['品', '职', '班', '衙门', '员', '序立', '入班', '来朝']
KEY = '守门内外'
WIN = 240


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


def count_words(text, words):
    d = {}
    for w in words:
        c = text.count(w)
        if c:
            d[w] = c
    return d


def describe(txt, at, key):
    a = max(0, at - WIN)
    b = min(len(txt), at + len(key) + WIN)
    pre = txt[a:at]
    post = txt[at + len(key):b]
    return {
        'at': at,
        'pre': pre.replace('\n', ' '),
        'post': post.replace('\n', ' '),
        'space_pre': count_words(pre, SPACE_WORDS),
        'space_post': count_words(post, SPACE_WORDS),
        'rank_pre': count_words(pre, RANK_WORDS),
        'rank_post': count_words(post, RANK_WORDS),
    }


def main():
    out = {}
    for name, path in BOOKS.items():
        txt = load(path)
        hits = find_all(txt, KEY)
        rows = [describe(txt, at, KEY) for at in hits]
        out[name] = {'chars': len(txt), 'total': len(hits), 'rows': rows}
        print(name, 'chars', len(txt), '守门内外', len(hits))
        for r in rows:
            print('  at', r['at'], 'space', r['space_pre'], r['space_post'],
                  'rank', r['rank_pre'], r['rank_post'])
    dst = os.path.join(BASE, 'data', 'shoumen_neiwai_1587.json')
    with io.open(dst, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('written', dst, os.path.getsize(dst))


if __name__ == '__main__':
    main()
