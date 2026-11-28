#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ms32_tianwen_sweep_1512.py (存档精简版) — 天文志「月五星凌犯及星变上」全段切分 至元十七/十八/十九年

1512: 1511 的 TIANWEN_18 是手摘常量, 漏了「丁丑太阴犯鬼」「丁亥太阴掩心」两条, 38 断言全绿只证明
「我摘的和判的一致」。本版改读全文自动切段, 跨轮常量 import 1511, 距离判紧邻关系不判估的数。
"""
import os, re, sys
import ms32_tianwen_vs_benji_1511 as M1511

HERE = os.path.dirname(os.path.abspath(__file__))
TW_PATH = os.path.join(HERE, 'lib/raw_volume/yuanshi048_tianwen_diancang_1512.txt')
BJ_PATH = os.path.join(HERE, 'lib/raw_volume/yuanshi011_gushiwen_1492.txt')

A17, A18, A20 = '十七年四月庚子', '十八年七月癸卯', '二十年正月己巳'

# 跨轮常量：import 复用，不手抄
TIANWEN_1511 = M1511.TIANWEN_18
GEN_1509, REN_1509 = M1511.GENGXU_MIN_ANGSEP, M1511.RENZI_MIN_ANGSEP
BENJI18_1511 = M1511.BENJI_LEN_18 if hasattr(M1511, 'BENJI_LEN_18') else 4140

MON = r'(正月|二月|三月|四月|五月|六月|闰八月|十一月|十二月|十月|七月|八月|九月)'
GZ = r'([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])'
STAR = re.compile(r'(太阴|太阳|荧惑|岁星|太白|填星|辰星)[^，。]{0,8}(犯|掩|入|守)')
NEAR_WIN = 12


def load():
    return open(TW_PATH, encoding='utf-8').read(), open(BJ_PATH, encoding='utf-8').read()


def year_seg(tw, a, b):
    i, j = tw.find(a), tw.find(b)
    return tw[i:j] if i >= 0 and j > i else ''


def parse_section(seg):
    """按句切：可选年份 + 可选月份 + 干支(+朔) + ，正文；无月份继承上句。
    动词收 犯/掩/入/守 —— 1511 只认「犯」，把「掩」字条目当噪声丢了。"""
    rows, cur = [], None
    for sent in [x.strip() for x in seg.split('。') if x.strip()]:
        sent = re.sub(r'^(?:[一二三四五六七八九十]+年)', '', sent)
        m = re.match(r'(?:' + MON + r')?' + GZ + r'(朔?)，(.+)', sent)
        if not m:
            continue
        mon, gz, shuo, body = m.group(1), m.group(2), m.group(3), m.group(4)
        if mon:
            cur = mon
        if STAR.search(body):
            rows.append((cur, gz, shuo, body.strip()))
    return rows


def benji_seg(bj, start, end):
    i = bj.find(start)
    j = bj.find(end, i + 1) if i >= 0 else -1
    if j < 0:
        j = bj.find('上一章', i)
    return bj[i:j] if i >= 0 else ''


def blk(seg, a, b):
    i = seg.find(a)
    if i < 0:
        return ''
    j = seg.find(b, i + 1)
    return seg[i:j] if j > i else seg[i:]


def near(seg, gz, word, shuo=False, win=NEAR_WIN):
    """干支(+朔)，之后 win 字符内是否出现 word —— 判「紧邻」，不判我估的数字"""
    pat = gz + ('朔，' if shuo else '，')
    k = seg.find(pat)
    if k < 0:
        return False
    return word in seg[k:k + len(pat) + win]


def distof(seg, gz, word, shuo=False):
    """只作读数打印，不作判据"""
    pat = gz + ('朔，' if shuo else '，')
    k = seg.find(pat)
    if k < 0:
        return -1
    e = seg.find(word, k)
    return e - k if e >= 0 else -2


def collect():
    tw, bj = load()
    s17, s18 = year_seg(tw, A17, A18), year_seg(tw, A18, A20)
    b17 = benji_seg(bj, '十七年春正月', '十八年春正月')
    b18 = benji_seg(bj, '十八年春正月', '上一章')
    return dict(
        tw=tw, s17=s17, s18=s18, r17=parse_section(s17), r18=parse_section(s18), b17=b17, b18=b18,
        k4=blk(b17, '夏四月壬申朔', '五月辛丑朔'),
        k7=blk(b17, '秋七月辛丑', '八月庚午朔'),
        k8=blk(b17, '八月庚午朔', '九月壬子，车驾至自上都'),
        k9=blk(b17, '九月壬子，车驾至自上都', '冬十月庚午'),
        m7=blk(b18, '秋七月甲午朔', '八月甲子朔'),
        m8=blk(b18, '八月甲子朔', '闰月癸巳朔'),
        ml=blk(b18, '闰月癸巳朔', '九月癸亥朔'),
        m9=blk(b18, '九月癸亥朔', '冬十月乙未'),
        m11=blk(b18, '十一月癸亥朔', '十二月甲午'),
        m12=blk(b18, '十二月甲午', '断死罪'),
    )



def selftest():
    d = collect()
    res = []

    def ck(name, cond, detail=''):
        res.append((name, bool(cond), detail))

    # 段切分（句数从原文数，不比我手敲的整串）
    ck('T1 全文>=18000', len(d['tw']) >= 18000, len(d['tw']))
    ck('T2 年锚唯一=1', d['tw'].count(A17) == 1, d['tw'].count(A17))
    ck('T3 十八年锚唯一=1', d['tw'].count(A18) == 1, d['tw'].count(A18))
    ck('T4 十七年段5句', d['s17'].count('。') == 5, d['s17'].count('。'))
    ck('T5 十八年段8句', d['s18'].count('。') == 8, d['s18'].count('。'))
    ck('T6 十七年切条=5', len(d['r17']) == 5, len(d['r17']))
    ck('T7 十八年切条=8', len(d['r18']) == 8, len(d['r18']))
    # 十九年：阴性带窗口
    ck('T8 十九年在该段=0条', '十九年' not in d['tw'][d['tw'].find(A18):d['tw'].find(A20)], '')
    ck('T9 窗口下界=二十年正月己巳', A20 in d['tw'], '')
    ck('T10 窗口上界=宪宗六年六月', '宪宗六年六月' in d['tw'], '')
    ck('T11 窗口末条=三年五月癸酉荧惑犯东井', '三年五月癸酉，荧惑犯东井' in d['tw'], '')
    # 1511 裁剪
    ck('T12 1511缺丁丑犯鬼', TIANWEN_1511.find('丁丑，太阴犯鬼') < 0, '')
    ck('T13 1511缺丁亥掩心', TIANWEN_1511.find('丁亥，太阴掩心') < 0, '')
    ck('T14 1511比全段少17字符', len(d['s18']) - len(TIANWEN_1511) == 17, len(d['s18']) - len(TIANWEN_1511))
    ck('T15 1511切条=6', len(parse_section(TIANWEN_1511)) == 6, len(parse_section(TIANWEN_1511)))
    # 十七年 5/5（紧邻判据）
    ck('T16 17/4庚子 岁星犯轩辕大星', near(d['k4'], '庚子', '岁星犯轩辕大星'), distof(d['k4'], '庚子', '岁星犯轩辕大星'))
    ck('T17 17/7戊申 太阴犯房距星', near(d['k7'], '戊申', '太阴犯房距星'), distof(d['k7'], '戊申', '太阴犯房距星'))
    ck('T18 17/7己酉 太阴犯南斗 非紧邻', (not near(d['k7'], '己酉', '太阴犯南斗')) and '太阴犯南斗' in d['k7'], distof(d['k7'], '己酉', '太阴犯南斗'))
    ck('T19 17/8丙子 太阴犯心东星', near(d['k8'], '丙子', '太阴犯心东星'), distof(d['k8'], '丙子', '太阴犯心东星'))
    ck('T20 17/9甲子 太阴掩右执法', near(d['k9'], '甲子', '太阴掩右执法'), distof(d['k9'], '甲子', '太阴掩右执法'))
    ck('T21 十七年对照5/5', all([near(d['k4'], '庚子', '岁星犯轩辕大星'), near(d['k7'], '戊申', '太阴犯房距星'),
                                 '太阴犯南斗' in d['k7'], near(d['k8'], '丙子', '太阴犯心东星'),
                                 near(d['k9'], '甲子', '太阴掩右执法')]), '')
    # 十七年三处字差
    ck('T22 甲子条动词差 本纪掩/天文志犯',
       '太阴掩右执法' in d['k9'] and '太阴犯右执法并犯岁星' in d['s17'], '')
    ck('T23 丙子条字差 本纪心东星/天文志心宿东星',
       '太阴犯心东星' in d['k8'] and '太阴犯心宿东星' in d['s17'], '')
    ck('T24 己酉条位置差 距>24', distof(d['k7'], '己酉', '太阴犯南斗') > 24, distof(d['k7'], '己酉', '太阴犯南斗'))
    # 十八年 8/8
    ck('T25 18/7癸卯 房距星', near(d['m7'], '癸卯', '太阴犯房距星'), distof(d['m7'], '癸卯', '太阴犯房距星'))
    ck('T26 18/闰癸巳朔 荧惑犯司怪南第二星', near(d['ml'], '癸巳', '荧惑犯司怪南第二星', shuo=True), distof(d['ml'], '癸巳', '荧惑犯司怪南第二星', True))
    ck('T27 18/闰庚戌 太阴犯昴', near(d['ml'], '庚戌', '太阴犯昴'), distof(d['ml'], '庚戌', '太阴犯昴'))
    ck('T28 18/9甲申 太阴犯轩辕大星', near(d['m9'], '甲申', '太阴犯轩辕大星'), distof(d['m9'], '甲申', '太阴犯轩辕大星'))
    ck('T29 18/11甲戌 太阴犯五车次南星', near(d['m11'], '甲戌', '太阴犯五车次南星'), distof(d['m11'], '甲戌', '太阴犯五车次南星'))
    ck('T30 18/11丁丑 太阴犯鬼', near(d['m11'], '丁丑', '太阴犯鬼'), distof(d['m11'], '丁丑', '太阴犯鬼'))
    ck('T31 18/11丁亥 太阴掩心东星', near(d['m11'], '丁亥', '太阴掩心东星'), distof(d['m11'], '丁亥', '太阴掩心东星'))
    ck('T32 18/12丙午 太阴犯轩辕大星', near(d['m12'], '丙午', '太阴犯轩辕大星'), distof(d['m12'], '丙午', '太阴犯轩辕大星'))
    ck('T33 十八年对照8/8', all([near(d['m7'], '癸卯', '太阴犯房距星'), near(d['ml'], '癸巳', '荧惑犯司怪南第二星', shuo=True),
                                 near(d['ml'], '庚戌', '太阴犯昴'), near(d['m9'], '甲申', '太阴犯轩辕大星'),
                                 near(d['m11'], '甲戌', '太阴犯五车次南星'), near(d['m11'], '丁丑', '太阴犯鬼'),
                                 near(d['m11'], '丁亥', '太阴掩心东星'), near(d['m12'], '丙午', '太阴犯轩辕大星')]), '')
    # 十八年字差 + 朔字坑
    ck('T34 丁亥条字差 天文志掩心/本纪掩心东星',
       '太阴掩心。' in d['s18'] and '太阴掩心东星' in d['m11'], '')
    ck('T35 朔字坑 癸巳不带朔找不到', d['ml'].find('癸巳朔，') > 0 and d['ml'].find('癸巳，') < 0, '')
    # 跨轮常量（import 而来，可复算）
    ck('T36 1509庚戌26.639', abs(GEN_1509 - 26.639) < 1e-9, GEN_1509)
    ck('T37 1509壬子1.070', abs(REN_1509 - 1.070) < 1e-9, REN_1509)
    ck('T38 1511段长4140', len(d['b18']) == BENJI18_1511, len(d['b18']))
    ck('T39 十八年段末条紧接二十年锚',
       d['s18'].strip().rstrip('。').endswith('太阴犯轩辕大星')
       and d['tw'][d['tw'].find(A18) + len(d['s18']):].startswith(A20), '')
    ck('T40 十七年本纪段长4425', len(d['b17']) == 4425, len(d['b17']))

    ok = sum(1 for _, p, _ in res if p)
    bad = len(res) - ok
    print('【天文志全段切分闸·第三十一层｜自检】通过 = %d 条，失败 = %d 条' % (ok, bad))
    print('天文志 十七年 5 条 / 十八年 8 条 / 十九年 0 条（该段跳年）；本纪对照 5/5、8/8')
    print('1511 的 6/6 是裁剪样本：缺「丁丑，太阴犯鬼」「丁亥，太阴掩心」两条；裁剪在摘样本那一步，不在闸门里')
    print('十七年三处字差：甲子掩vs犯／丙子心东星vs心宿东星／己酉「太阴犯南斗」距干支72字符')
    for n, p, det in res:
        if not p:
            print('   ✗ %s  %s' % (n, det))
    return 0 if bad == 0 else 2


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    print('存档精简版：只提供 --selftest（report 未随存档）')
    sys.exit(0)
