# -*- coding: utf-8 -*-
# 1591 v2：卷67 冠服诸条切分（段首约束 + 允许顿号 + 排除「XX年，定…」续句 + 收界到宝玺节前）
import io, json, re, os

SRC = 'tmp1581/mingshi.txt'
t = io.open(SRC, encoding='utf-8', errors='ignore').read()

LO, HI = 618581, 630115   # 上限收到「明初宝玺十七」之前


def find_items(text):
    pat = re.compile(r'(?m)^\u3000\u3000([^\u3000\n：，。]{2,30})[：]')
    raw = []
    for m in pat.finditer(text):
        a = m.start() + 2
        if not (LO <= a <= HI):
            continue
        raw.append({'at': a, 'head': m.group(1) + '：', 'pre14': text[max(0, a - 14):a]})
    kept, dropped = [], []
    for it in raw:
        # 前 14 字以「年，」结尾 => 是「洪武五年，更定…」这类续句，不是独立条目
        if re.search(r'年[，,]$', it['pre14']):
            it['reason'] = '续句：前接「XX年，」'
            dropped.append(it)
        else:
            kept.append(it)
    for i, it in enumerate(kept):
        nxt = kept[i + 1]['at'] if i + 1 < len(kept) else HI
        it['n_char'] = nxt - it['at']
        it['body'] = text[it['at']:min(nxt, it['at'] + 400)]
    return kept, dropped


def find_versions(text, lo, hi):
    keys = ['洪武元年定', '四年，以古天子', '五年，更定品', '二十四年定制', '二十六年定']
    hits = []
    for k in keys:
        i = text.find(k, lo, hi)
        if i >= 0:
            hits.append({'key': k, 'at': i})
    hits.sort(key=lambda x: x['at'])
    for j, h in enumerate(hits):
        end = hits[j + 1]['at'] if j + 1 < len(hits) else hi
        h['n_char'] = end - h['at']
        h['text'] = text[h['at']:min(end, h['at'] + 320)]
    return hits


items, dropped = find_items(t)
items = [x for x in items if x['at'] < HI]   # 排除边界外首条（明初宝玺十七）
for i, it in enumerate(items):
    nxt = items[i + 1]['at'] if i + 1 < len(items) else HI
    it['n_char'] = nxt - it['at']

# 显式列出被排除的「XX年，更定/定…冠服：」续句（含逗号，主流正则天然匹配不到）
for m in re.finditer(r'(?m)^\u3000+([^\n]{0,30}年[，,][^\n：]{2,26}[：])', t):
    a = m.start(1)
    if LO <= a <= HI:
        dropped.append({'at': a, 'head': m.group(1), 'reason': '续句：标题内含「XX年，」，非独立条目'})

vers = find_versions(t, 622823, 625198)

res = {
    'src': SRC,
    'range': [LO, HI],
    'rule': '段首两全角空格 + 标题(允许顿号) + 冒号；排除 pre14 以「年，」结尾的续句',
    'v1590_n': 26,
    'v1591_n': len(items),
    'dropped': dropped,
    'items': items,
    'mingfu_versions': vers,
}
os.makedirs('data', exist_ok=True)
io.open('data/juan67_seq_1591.json', 'w', encoding='utf-8').write(
    json.dumps(res, ensure_ascii=False, indent=2))

print('v1590_n=26  ->  v1591_n=%d  dropped=%d' % (len(items), len(dropped)))
for it in items:
    print('%7d %-28s %5d' % (it['at'], it['head'], it['n_char']))
print('\n--- dropped ---')
for d in dropped:
    print('%7d %-30s %s  pre=%r' % (d['at'], d['head'], d['reason'], d.get('pre14', '')))
print('\n--- 命妇五版 ---')
tot = 0
for v in vers:
    tot += v['n_char']
    print('%-16s @%d  n=%d' % (v['key'], v['at'], v['n_char']))
print('合计', tot)
