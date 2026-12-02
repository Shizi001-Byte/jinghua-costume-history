# -*- coding: utf-8 -*-
"""1596：四书编法对照（集礼／职掌／会典／明史）＋ 佛面环归属判定。

命妇冠服这条制度，四本书四种切法。本脚本只做抽取与计数，不下判断。
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {
    'jili': 'tmp1596/jili.txt',
    'zhizhang': 'tmp1596/zhizhang.txt',
    'huidian': 'tmp1581/huidian.txt',
    'mingshi': 'tmp1581/mingshi.txt',
}
WORDS = ['团衫', '圆衫', '佛面环', '佛面', '特髻', '山松', '花钗', '珠翟', '珠半开',
         '博鬓', '愽鬓', '愽鬂', '重雉', '庆云', '月桂', '牡丹', '霞帔', '褙子',
         '背子', '见集礼', '【见']


def load():
    d = {}
    for k, v in FILES.items():
        p = os.path.join(ROOT, v)
        d[k] = io.open(p, encoding='utf-8', errors='ignore').read()
    return d


def count_all(txts):
    out = {}
    for k, t in txts.items():
        out[k] = {'len': len(t), 'words': {w: t.count(w) for w in WORDS}}
    return out


def seg(txts):
    out = {}
    z = txts['zhizhang']
    a = z.find('命妇冠服\n一品冠用金事件')
    if a < 0:
        a = z.rfind('命妇冠服', 0, z.find('房屋器用等第'))
    b = z.find('房屋器用等第', a)
    out['zhizhang_mingfu'] = {'at': a, 'end': b, 'text': z[a:b]}
    j = txts['jili']
    a = j.find('　　内外命妇冠服')
    b = j.find('　　宫人冠服', a)
    out['jili_mingfu'] = {'at': a, 'end': b, 'text': j[a:b]}
    a = j.find('　　皇后冠服')
    b = j.find('　　皇妃冠服', a)
    out['jili_huanghou'] = {'at': a, 'end': b, 'text': j[a:b]}
    return out


def fomian(txts):
    """佛面环：明史两处逐字，其余三书计数。"""
    m = txts['mingshi']
    r = []
    for p in [623671, 624094]:
        r.append({'at': p, 'ctx': m[p - 150:p + 60]})
    tally = {k: txts[k].count('佛面') for k in txts}
    return {'mingshi_hits': r, 'fomian_tally': tally,
            'jili_jinjiao': [j for j in [m.start() for m in re.finditer('金脚', txts['jili'])]],
            }


def jili_ranks(txts):
    """集礼内外命妇七档：花钗N树／两愽鬓N钿／翟衣N等。"""
    t = txts['jili']
    a = t.find('　　内外命妇冠服')
    b = t.find('　　宫人冠服', a)
    s = t[a:b]
    pat = re.compile(r'([一二三四五六七八九])品[^一品]{0,6}?花钗([一二三四五六七八九])树两愽鬂([一二三四五六七八九])钿')
    return [{'rank': m.group(1), 'shu': m.group(2), 'dian': m.group(3)} for m in pat.finditer(s)]


def main():
    txts = load()
    res = {
        'counts': count_all(txts),
        'segments': seg(txts),
        'fomian': fomian(txts),
        'jili_ranks': jili_ranks(txts),
    }
    p = os.path.join(ROOT, 'data', 'sibian_1596.json')
    io.open(p, 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False, indent=2))
    print('jili_ranks', len(res['jili_ranks']), res['jili_ranks'])
    print('fomian_tally', res['fomian']['fomian_tally'])
    print('zhizhang_mingfu', res['segments']['zhizhang_mingfu']['at'],
          len(res['segments']['zhizhang_mingfu']['text']))
    print('jili_mingfu', res['segments']['jili_mingfu']['at'],
          len(res['segments']['jili_mingfu']['text']))
    print('saved', p, os.path.getsize(p))


main()
