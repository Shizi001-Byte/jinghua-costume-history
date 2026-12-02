# -*- coding: utf-8 -*-
"""1592 · 会典命妇条（内/外）对读定位与切目
输入：tmp1581/huidian.txt
输出：data/juan67_mingfu_1592.json
"""
import io, json, re

SRC = 'tmp1581/huidian.txt'
OUT = 'data/juan67_mingfu_1592.json'


def load():
    return io.open(SRC, encoding='utf-8', errors='replace').read()


def find_one(t, kw, lo, hi):
    hits = [m.start() for m in re.finditer(re.escape(kw), t)]
    hits = [h for h in hits if lo <= h <= hi]
    return hits


def cut(t, start, stop_kw):
    """从 start 起，到下一个 stop_kw 之前"""
    j = t.find(stop_kw, start)
    if j < 0:
        j = start + 4000
    return start, j, t[start:j]


def sub_heads(body):
    """列出子目标题（独占一行、无标点、长度<=12）"""
    out = []
    for line in body.split('\n'):
        s = line.strip()
        if not s or len(s) > 12:
            continue
        if any(c in s for c in '。，、：；'):
            continue
        out.append(s)
    return out


def main():
    t = load()
    res = {'src': SRC, 'total_chars': len(t)}

    # 卷60 内命妇冠服（在皇嬪冠服之后、皇太子冠服之前）
    nei = find_one(t, '内命妇冠服', 600000, 612000)
    res['nei_at'] = nei
    if nei:
        a, b, body = cut(t, nei[0], '皇太子冠服')
        res['nei'] = {'start': a, 'end': b, 'n_char': len(body),
                      'sub_heads': sub_heads(body),
                      'text': body.strip()}

    # 卷61 命妇冠服（在仪宾冠服之后、进士巾服之前）——取首次出现（卷61 条头），
    # 注意：全文「命妇冠服」还会在条内再出现一次（二十四年定起首），取 [-1] 会砍掉条头 111 字
    wai = find_one(t, '命妇冠服', 615000, 620000)
    res['wai_at'] = wai
    if wai:
        a, b, body = cut(t, wai[0], '\n进士巾服')
        res['wai'] = {'start': a, 'end': b, 'n_char': len(body),
                      'sub_heads': sub_heads(body),
                      'text': body.strip()}
        # 礼服 / 常服 分目
        for tag in ['礼服', '常服']:
            k = body.find(tag)
            res['wai'][tag + '_at_rel'] = k

    # 关键词在全文的出现数与位置
    for kw in ['兜子', '山松特髻', '特髻', '霞帔二条', '掩纽', '落摺']:
        res.setdefault('kw', {})[kw] = [m.start() for m in re.finditer(re.escape(kw), t)][:20]

    io.open(OUT, 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False, indent=2))
    print('out', OUT, 'nei', res.get('nei', {}).get('n_char'), 'wai', res.get('wai', {}).get('n_char'))
    print('wai_sub_heads', res.get('wai', {}).get('sub_heads'))
    print('nei_sub_heads', res.get('nei', {}).get('sub_heads'))


if __name__ == '__main__':
    main()
