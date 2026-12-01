# -*- coding: utf-8 -*-
# 1590：明史卷67 冠服志（卷末段）条目序列抽取
# 目的：把「内外官亲属冠服」前后各条按「XXX冠服：」切出来，做条目序列与相邻互斥关系
import io, json, re

SRC = 'tmp1581/mingshi.txt'
OUT = 'data/juan67_seq_1590.json'
A, B = 618581, 632500          # 卷67 冠服志尾段（1581 已标 618581-630050，此处略放宽）


def load(a, b):
    s = io.open(SRC, encoding='utf-8', errors='replace').read()
    return s, s[a:b]


def split_items(seg, base):
    # 条目头样式：「XX冠服：」或「XX巾服：」或「XX冠服」单独成句
    pat = re.compile(r'([\u4e00-\u9fa5、]{2,14}(?:冠服|巾服|衣服|服)：)')
    hits = []
    for m in pat.finditer(seg):
        hits.append({'at': base + m.start(), 'head': m.group(1)})
    # 加上每条正文：从本条头到下一处「　　」段首
    out = []
    for i, h in enumerate(hits):
        st = h['at'] - base
        nxt = hits[i + 1]['at'] - base if i + 1 < len(hits) else len(seg)
        body = seg[st:nxt]
        body = body.strip()
        out.append({'at': h['at'], 'head': h['head'], 'n_char': len(body), 'body': body[:400]})
    return out


def find(s, key):
    i = s.find(key)
    return i


def main():
    s, seg = load(A, B)
    items = split_items(seg, A)
    # 特种：内使冠服内的弘治元年边镃奏（蟒无角无足）
    i_bian = s.find('蟒无角')
    i_25 = s.find('二十五年，令文武官父兄')
    i_1 = s.find('内外官父、兄、伯、叔')
    d = {
        'src': SRC,
        'range': [A, B],
        'n_items': len(items),
        'items': items,
        'marks': {
            'yuan_nian_relatives_at': i_1,
            'yuan_nian_relatives_text': s[i_1:i_1 + 30] if i_1 > 0 else '',
            'nian25_relatives_at': i_25,
            'nian25_relatives_text': s[i_25:i_25 + 32] if i_25 > 0 else '',
            'bian_yong_at': i_bian,
            'bian_yong_text': s[i_bian - 40:i_bian + 40] if i_bian > 0 else '',
        },
    }
    io.open(OUT, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2))
    print('items', len(items))
    for it in items:
        print(it['at'], it['n_char'], it['head'])


if __name__ == '__main__':
    main()
