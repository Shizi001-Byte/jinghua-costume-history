# -*- coding: utf-8 -*-
"""1600b：职掌四档复核 + 明史V5 有无月桂/抹金银 + 会典材质层与花种层。"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = io.open(os.path.join(ROOT, 'tmp1581', 'huidian.txt'), encoding='utf-8', errors='ignore').read()
M = io.open(os.path.join(ROOT, 'tmp1581', 'mingshi.txt'), encoding='utf-8', errors='ignore').read()
Z = io.open(os.path.join(ROOT, 'tmp1596', 'zhizhang.txt'), encoding='utf-8', errors='ignore').read()

print('=== 职掌 4 处珠翟 ===')
for p in (36695, 36776, 36882, 36994):
    print(p, Z[p - 40:p + 200].replace('\n', ' '))
    print()

print('=== 明史 V5 @624770 全文 428 字 ===')
print(M[624770:625198].replace('\n', ' '))
print()

print('=== 明史「月桂」「抹金银」=== ')
for w in ('月桂', '抹金银', '牡丹'):
    hits = [m for m in range(len(M)) if M.startswith(w, m)]
    print(w, len(hits), hits[:14])

print()
print('=== 会典 二十六年定 珠翟段 起点前文 ===')
print(H[618300:618500].replace('\n', ' '))
