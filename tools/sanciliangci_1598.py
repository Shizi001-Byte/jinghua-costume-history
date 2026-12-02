# -*- coding: utf-8 -*-
"""1598b 株/树/个三量词的来历：把「花钗N树」「大小花各九株」「翠松N株」三句排一排。"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BOOKS = {
    'mingshi': os.path.join(ROOT, 'tmp1581', 'mingshi.txt'),
    'huidian': os.path.join(ROOT, 'tmp1581', 'huidian.txt'),
    'jili': os.path.join(ROOT, 'tmp1596', 'jili.txt'),
    'zhizhang': os.path.join(ROOT, 'tmp1596', 'zhizhang.txt'),
}


def load(p):
    return io.open(p, encoding='utf-8', errors='replace').read()


def freq(t, w):
    return t.count(w)


def ctx(t, w, before=40, after=40, limit=40):
    out = []
    for m in re.finditer(re.escape(w), t):
        a = max(0, m.start() - before)
        b = min(len(t), m.end() + after)
        out.append({'at': m.start(), 'ctx': t[a:b].replace('\n', '|')})
        if len(out) >= limit:
            break
    return out


def slice_show(t, a, b, tag):
    print('---- %s [%d:%d] %d字' % (tag, a, b, b - a))
    print(t[a:b].replace('\n', '|'))


def main():
    texts = {k: load(p) for k, p in BOOKS.items()}
    res = {}

    # 一、四书关键词频
    for k, t in texts.items():
        res[k] = {
            '花钗': freq(t, '花钗'),
            '大小花': freq(t, '大小花'),
            '翠松': freq(t, '翠松'),
            '珠翟': freq(t, '珠翟'),
            '山松特髻': freq(t, '山松特髻'),
            '特髻': freq(t, '特髻'),
        }

    # 二、集礼花钗 82 次的位置分布（前后各 30 字里的朝代词）
    jl = texts['jili']
    hits = [m.start() for m in re.finditer('花钗', jl)]
    res['jili_huachai_pos'] = hits[:100]

    # 三、集礼「大小花各九株」上下文
    res['jili_daxiaohua'] = ctx(jl, '大小花各九株', 120, 160, 10)

    # 四、集礼国朝命妇段 385370 起 900 字
    res['jili_guochao_mingfu'] = jl[385370:386400].replace('\n', '|')

    # 五、集礼一品山头（找「特髻」最早处并读）
    res['jili_teji'] = ctx(jl, '特髻', 150, 220, 12)

    # 六、明史五年条 623448 起 1099 字
    ms = texts['mingshi']
    res['mingshi_5year'] = ms[623448:624560].replace('\n', '|')

    out = os.path.join(ROOT, 'data', 'sanciliangci_1598.json')
    io.open(out, 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False, indent=2))

    print('==== 四书词频')
    for k in ['mingshi', 'huidian', 'jili', 'zhizhang']:
        print(' %-10s' % k, ' '.join('%s=%d' % (a, b) for a, b in res[k].items()))

    print('==== 集礼 花钗 共 %d 处，前 30 位置：' % len(hits))
    print(' ', hits[:30])

    print('==== 集礼「大小花各九株」')
    for h in res['jili_daxiaohua']:
        print('  @%d %s' % (h['at'], h['ctx']))

    print('==== 集礼 特髻')
    for h in res['jili_teji']:
        print('  @%d %s' % (h['at'], h['ctx']))

    slice_show(jl, 385370, 386400, '集礼 国朝内外命妇冠服')
    slice_show(ms, 623448, 624560, '明史 洪武五年更定品官命妇冠服')

    print('=== json', out)


main()
