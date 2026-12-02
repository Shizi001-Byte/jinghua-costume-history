# -*- coding: utf-8 -*-
"""1594 博鬓扇数考：四书分布 + 会典自注换算提取"""
import io, json, re

BOOKS = [
    ('明史', 'tmp1581/mingshi.txt'),
    ('会典', 'tmp1581/huidian.txt'),
    ('宋史', 'tmp1594/songshi.txt'),
    ('元史', 'tmp1594/yuanshi.txt'),
]
KWS = ['两博鬓', '双博鬓', '三博鬓', '博鬓', '博鬢', '两博鬢', '双博鬢', '三博鬢', '假鬓']
HEAD = {'两': 2, '双': 2, '三': 3}


def load(path):
    return io.open(path, encoding='utf-8', errors='ignore').read()


def find_all(text, kw):
    out, s = [], 0
    while True:
        i = text.find(kw, s)
        if i < 0:
            break
        out.append(i)
        s = i + 1
    return out


def ctx(text, i, before=40, after=26):
    return text[max(0, i - before):i + after]


def scan(books):
    res = {}
    for name, text in books.items():
        block = {'n_char': len(text), 'hits': {}}
        for kw in KWS:
            pos = find_all(text, kw)
            if pos:
                block['hits'][kw] = {'n': len(pos), 'at': pos[:20],
                                     'ctx': [ctx(text, p) for p in pos[:6]]}
        res[name] = block
    return res


def notes(text):
    """提取会典自注：X博鬢【左右共N扇】"""
    out = []
    for m in re.finditer(r'([两雙双三])博鬢[。、]?\s*【左右共([一二三四五六])扇】', text):
        out.append({'at': m.start(), 'form': m.group(1) + '博鬢',
                    'fan': m.group(2), 'raw': m.group(0)})
    return out


def count_seg(text, lo, hi):
    seg = text[lo:hi]
    return {k: seg.count(k) for k in ['博鬢', '博鬓', '鬢', '鬓', '鈿']}


def main():
    books = {n: load(p) for n, p in BOOKS}
    data = {'books': scan(books), 'kw': KWS,
            'huidian_notes': notes(books['会典']),
            'huidian_wai_seg': count_seg(books['会典'], 617860, 619000),
            'wai_seg_range': [617860, 619000]}
    io.open('data/boji_1594.json', 'w', encoding='utf-8').write(
        json.dumps(data, ensure_ascii=False, indent=2))
    print('notes', len(data['huidian_notes']))
    for n in data['huidian_notes']:
        print(' ', n['at'], n['raw'], '=>', '每侧' + str(HEAD[n['form'][0]]) + '扇')
    print('外命妇段', data['huidian_wai_seg'])
    for b in data['books']:
        print(b, data['books'][b]['n_char'],
              {k: v['n'] for k, v in data['books'][b]['hits'].items()})


main()
