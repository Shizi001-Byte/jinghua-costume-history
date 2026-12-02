# -*- coding: utf-8 -*-
"""1595 团衫考：会典「圆衫」是否即明史「团衫」，及「翟 9/10」差一的性质。
纯函数式，避免模块级同名赋值（symbol_guard 要求）。
输出 data/tuanshan_1595.json
"""
import io
import json
import os
import re

BOOKS = {
    'mingshi': ('tmp1581/mingshi.txt', '明史'),
    'huidian': ('tmp1581/huidian.txt', '会典'),
    'songshi': ('tmp1594/songshi.txt', '宋史'),
    'yuanshi': ('tmp1594/yuanshi.txt', '元史'),
}
KWS = ['团衫', '圆衫', '重雉', '大袖衫', '特髻', '山松特髻']
# 二十六年两书同一版，取段界（字符偏移）
SEG = {
    'ming26': ('mingshi', 624770, 625198),
    'hui26': ('huidian', 618472, 618967),
}
# 五年条金翟序列原文锚（明史）
JINZHAI = [
    ('一品', '翠松五株，金翟八'),
    ('二品', '特髻上金翟七'),
    ('三品', '特髻上金孔雀六'),
    ('四品', '特髻上金孔雀五'),
    ('五品', '特髻上银镀金鸳鸯四'),
    ('六品', '特髻上翠松三株，银镀金练鹊四'),
    ('七品', '礼服、常服俱同六品'),
    ('八九品', '惟用大袖衫、霞帔、褙子'),
]


def load(rel):
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), rel)
    return io.open(p, encoding='utf-8', errors='replace').read()


def scan(txt, kw, ctx=40, cap=8):
    at = [m.start() for m in re.finditer(re.escape(kw), txt)]
    out = []
    for a in at[:cap]:
        out.append({'at': a, 'ctx': txt[max(0, a - ctx):a + ctx].replace('\n', ' ')})
    return {'n': len(at), 'first': out}


def main():
    texts = {k: load(v[0]) for k, v in BOOKS.items()}
    res = {'books': {}, 'kw': {}, 'seg26': {}, 'jinzhai5': {}, 'note': ''}
    for k, (rel, label) in BOOKS.items():
        res['books'][k] = {'label': label, 'n_char': len(texts[k])}
    for kw in KWS:
        res['kw'][kw] = {}
        for k in BOOKS:
            res['kw'][kw][k] = scan(texts[k], kw)
    # 二十六年两段：逐项抽取珠翟/珠半开/金翟/钿花 与「翟」字计数
    for name, (bk, a, b) in SEG.items():
        seg = texts[bk][a:b]
        res['seg26'][name] = {
            'book': BOOKS[bk][1], 'range': [a, b], 'n_char': len(seg),
            'zhai_char_n': len(re.findall('翟', seg)),
            'zhai_zhu': re.findall('珠翟([一二三四五六七八九十])', seg),
            'zhai_jin': re.findall('(金翟|抹金银翟)([一二三四五六七八九十])', seg),
            'ban_kai': re.findall('珠半开([一二三四五六七八九十])', seg),
            'dian_hua': re.findall('(?:金宝钿花|抹金银宝钿花)([一二三四五六七八九十])', seg),
            'ju_merge': ('俱' in seg),
            'text': seg,
        }
    # 五年条：金翟序列是否递减
    res['jinzhai5'] = {'seq': [{'rank': r, 'raw': s} for r, s in JINZHAI], 'note': ''}
    res['note'] = '会典作圆衫、明史作团衫；会典系于洪武五年定，明史附于五年条末作「又定」'
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       'data', 'tuanshan_1595.json')
    io.open(out, 'w', encoding='utf-8').write(
        json.dumps(res, ensure_ascii=False, indent=2))
    print(json.dumps({k: (v if k != 'seg26' else {n: {kk: vv for kk, vv in d.items() if kk != 'text'} for n, d in v.items()}) for k, v in res.items() if k != 'kw'}, ensure_ascii=False, indent=1)[:2600])
    print('--- kw n ---')
    for kw in KWS:
        print(kw, {BOOKS[k][1]: res['kw'][kw][k]['n'] for k in BOOKS})
    print('out', out, os.path.getsize(out))


main()
