# -*- coding: utf-8 -*-
"""1595 会典「【见X】」交叉引用扫描：会典以体例省略哪些块。
输出 data/jianji_1595.json
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(rel):
    return io.open(os.path.join(ROOT, rel), encoding='utf-8', errors='replace').read()


def scan_ref(txt):
    out = []
    for m in re.finditer('【见([^】]{1,8})】', txt):
        tag = m.group(1)
        out.append({'at': m.start(), 'tag': tag,
                    'ctx': txt[max(0, m.start() - 90):m.start()].replace('\n', '⏎')})
    return out


def main():
    hd = load('tmp1581/huidian.txt')
    ms = load('tmp1581/mingshi.txt')
    refs = scan_ref(hd)
    tally = {}
    for r in refs:
        tally[r['tag']] = tally.get(r['tag'], 0) + 1
    res = {
        'huidian_n_char': len(hd),
        'refs_total': len(refs),
        'tally': tally,
        'refs': refs,
        'open_declare': hd[602100:602160],
        'mingshi_jian_ji': [m.start() for m in re.finditer('见集礼|見集禮', ms)],
        'mingshi_jian_ref_any': len(re.findall('【见[^】]{1,8}】', ms)),
    }
    out = os.path.join(ROOT, 'data', 'jianji_1595.json')
    io.open(out, 'w', encoding='utf-8').write(
        json.dumps(res, ensure_ascii=False, indent=2))
    print('refs_total', res['refs_total'], tally)
    print('明史见集礼', res['mingshi_jian_ji'], '明史【见X】', res['mingshi_jian_ref_any'])
    print('开篇自述：', res['open_declare'].replace('\n', ''))
    print('out', out, os.path.getsize(out))


main()
