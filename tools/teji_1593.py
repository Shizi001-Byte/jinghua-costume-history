# -*- coding: utf-8 -*-
"""1593：在山松特髻相关词上做全书扫描（明史 + 会典），产出命中表与上下文。"""
import io, json, os

BOOKS = {
    'mingshi': 'tmp1581/mingshi.txt',
    'huidian': 'tmp1581/huidian.txt',
}
KWS = ['山松特髻', '特髻', '假鬓', '花钿', '珠翠庆云冠', '庆云冠', '珠翟', '珠翠']

out = {'books': {}, 'kw': KWS}


def ctx(text, pos, back=60, fwd=120):
    s = max(0, pos - back)
    e = min(len(text), pos + fwd)
    return text[s:e].replace('\n', ' ')


for name, path in BOOKS.items():
    if not os.path.exists(path):
        out['books'][name] = {'err': 'missing'}
        continue
    t = io.open(path, encoding='utf-8', errors='ignore').read()
    rec = {'n_char': len(t), 'hits': {}}
    for kw in KWS:
        ps = []
        i = t.find(kw)
        while i != -1:
            ps.append(i)
            i = t.find(kw, i + 1)
        rec['hits'][kw] = {'n': len(ps), 'at': ps, 'ctx': [ctx(t, p) for p in ps]}
    out['books'][name] = rec

io.open('data/teji_1593.json', 'w', encoding='utf-8').write(
    json.dumps(out, ensure_ascii=False, indent=2))

for name in BOOKS:
    r = out['books'].get(name, {})
    if 'err' in r:
        print(name, r['err'])
        continue
    print('==', name, r['n_char'], '字')
    for kw in KWS:
        h = r['hits'][kw]
        print('  %-8s %3d  %s' % (kw, h['n'], h['at'][:14]))
