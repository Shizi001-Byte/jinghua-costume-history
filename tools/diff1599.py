# -*- coding: utf-8 -*-
"""1599b：集礼国朝命妇段 vs 明史洪武元年版 逐字 diff；并查「假鬓」「开头」「半开」"""
import io
import os
import re
import difflib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tmp1599', 'dump2.txt')

PUNC = '，。、；：？！「」『』（）【】《》〈〉·—…　 \n\r\t'


def clean(s):
    s = re.sub(r'【[^】]*】', '', s)
    return ''.join(c for c in s if c not in PUNC)


def main():
    b = []
    ms = io.open(os.path.join(ROOT, 'tmp1581', 'mingshi.txt'), encoding='utf-8').read()
    jl = io.open(os.path.join(ROOT, 'tmp1596', 'jili.txt'), encoding='utf-8').read()
    hd = io.open(os.path.join(ROOT, 'tmp1581', 'huidian.txt'), encoding='utf-8').read()
    zz = io.open(os.path.join(ROOT, 'tmp1596', 'zhizhang.txt'), encoding='utf-8').read()

    # 集礼国朝段：从「国朝命妇一品冠花钗九树」到「余同六品」
    s = jl.find('国朝命妇一品冠花钗九树')
    e = jl.find('余同六品', s)
    jl_seg = jl[s:e + 4]
    # 明史 V1
    ms_seg = ms[622828:623124]

    cj, cm = clean(jl_seg), clean(ms_seg)
    b.append('集礼段 %d 字(净) / 明史元年版 %d 字(净)' % (len(cj), len(cm)))
    b.append('集礼净文：' + cj)
    b.append('明史净文：' + cm)
    b.append('')
    b.append('--- 逐字 diff（集礼 a / 明史 b）---')
    sm = difflib.SequenceMatcher(None, cj, cm)
    n = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            continue
        n += 1
        b.append('[%s] 集礼@%d「%s」→ 明史@%d「%s」  上下文：%s' % (
            tag, i1, cj[i1:i2], j1, cm[j1:j2], cj[max(0, i1 - 12):i1 + 12]))
    b.append('差异块共 %d 处' % n)
    b.append('')

    for kw in ['假鬓', '假鬂', '开头', '半开']:
        for name, txt in [('明史', ms), ('会典', hd), ('集礼', jl), ('职掌', zz)]:
            ps = []
            p = 0
            while True:
                p = txt.find(kw, p)
                if p < 0:
                    break
                ps.append(p)
                p += 2
            if ps:
                b.append('%s「%s」%d 处 %s' % (name, kw, len(ps), ps))
        b.append('')

    b.append('=== 「开头」「半开」全部原句（明史）===')
    for kw in ['开头', '半开']:
        p = 0
        while True:
            p = ms.find(kw, p)
            if p < 0:
                break
            b.append('@%d %s' % (p, ms[max(0, p - 45):p + 30]))
            p += 2

    b.append('')
    b.append('=== 「假鬓」全部原句（四书）===')
    for name, txt in [('明史', ms), ('会典', hd), ('集礼', jl), ('职掌', zz)]:
        for kw in ['假鬓', '假鬂']:
            p = 0
            while True:
                p = txt.find(kw, p)
                if p < 0:
                    break
                b.append('%s@%d %s' % (name, p, txt[max(0, p - 50):p + 40]))
                p += 2

    io.open(OUT, 'w', encoding='utf-8').write('\n'.join(b))
    print('ok', OUT)


main()
