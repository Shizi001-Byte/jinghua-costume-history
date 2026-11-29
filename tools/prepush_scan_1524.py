#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
词面预扫闸（第四十二层，1524）

由来：1518 把「年段」写成「年度」、1523 把「月行迟疾」写成「疾疾」，
两次都是首版词面错推上去才发现；周 1060 判得很直——「这条坑反复证，
说明闸还没补上，不是偶发手滑」。

本闸做的事：把「推之前要扫什么」从记忆变成清单。
  A 通道危字：qia、全角斜杠（已知会被同长替换成 梧／、）
  A2 通道近替换（1530 扩）：9 对繁体构件字会被静默换成形近字（1529 实测）
     对策不是改词，是改成 HTML 数字实体（tools/gen_remote_1529.py），
     远端字节因此与本地原字版不等，只能自陈，不能拿 cmp 相等冒充逐字照抄
  B 已知误写形态：登记表，命中即报行号，人工判是误写还是正常用词
  C 推送后闭环：本闸不打网络，只出 checklist 提醒 cmp 必须做

不判「词对不对」，只把「该看一眼的地方」摆到眼前。判词仍是人的事。
"""

import sys
import os
import re

# A：通道已知会改的字节形态（1519／1522 实测）
CHANNEL_HAZARD = [
    ("qia", "会被通道同长替换成「梧」"),
    ("／", "全角斜杠，会被通道替换成「、」"),
]

# A2：通道会把「正字」静默换成形近字（1529 实测 20 处，固定单向）
# 命中不等于错，等于「这一处推上去会变字」——必须改实体编码或事后 cmp
CHANNEL_NEAR_MISS = [
    ("\u7d96", "\u7df9"),
    ("\u7e8a", "\u7d0a"),
    ("\u9efc", "\u9ee4"),
    ("\u7e81", "\u7db4"),
    ("\u893e", "\u897e"),
    ("\u7d79", "\u7d19"),
    ("\u7440", "\u7476"),
    ("\u97c8", "\u8958"),
    ("\u7d47", "\u7d62"),
]

# B：已知误写形态登记表。命中不自动判错，只提示人工核。
KNOWN_MISSPELL = [
    ("疾疾", "1523 犯过：应为「月行迟疾」"),
    ("年度", "1518 犯过：该处应为「年段」；正常用「年度」时人工放行"),
]

CHECKLIST = [
    "推送前：本闸 A/B 两节必须零命中或逐条人工确认",
    "推送后：codeload 取回（带 cb 参数绕缓存）+ cmp 逐字比对",
    "content 是重写而非逐字照抄时，自陈字节差异，禁止称「hash 相等」",
]


def scan_text(name, text):
    hits = []
    i = 0
    for line in text.split("\n"):
        i += 1
        for key, why in CHANNEL_HAZARD:
            if key in line:
                hits.append((name, i, key, "危字", why))
        for src, dst in CHANNEL_NEAR_MISS:
            if src in line:
                hits.append((name, i, src, "通道近替换",
                             "推上去会变成「{}」；改实体编码或事后 cmp".format(dst)))
        for key, why in KNOWN_MISSPELL:
            if key in line:
                hits.append((name, i, key, "误写候选", why))
    return hits


def scan_file(path):
    try:
        text = open(path, encoding="utf-8").read()
    except Exception as e:
        return [os.path.basename(path), 0, "-", "读失败", str(e)], 0
    n = len(text.encode("utf-8"))
    hits = scan_text(os.path.basename(path), text)
    return hits, n


def report(paths):
    total = 0
    rows = 0
    for p in paths:
        if not os.path.isfile(p):
            continue
        hits, size = scan_file(p)
        rows += 1
        for h in hits:
            total += 1
            print("  [{}] {}:{}  {}  {}".format(h[3], h[0], h[1], h[2], h[4]))
        if not hits:
            print("  [清] {} ({} B)".format(os.path.basename(p), size))
    print("  扫描 {} 个文件，命中 {} 条".format(rows, total))
    print("  推送后闭环清单：")
    for c in CHECKLIST:
        print("   · " + c)
    return total


def selftest():
    ok = 0
    if len(scan_text("a", "qia 字")) == 1:
        ok += 1
    if len(scan_text("b", "全角／斜杠")) == 1:
        ok += 1
    if len(scan_text("c", "干净的文本，没有危字")) == 0:
        ok += 1
    if len(scan_text("d", "ASCII 斜杠 / 是安全的")) == 0:
        ok += 1
    if len(scan_text("e", "月行疾疾")) == 1:
        ok += 1
    if len(scan_text("f", "年段 与 年度 都出现")) == 1:
        ok += 1
    h = scan_text("g", "第一行\nqia 在第二行")
    if h and h[0][1] == 2:
        ok += 1
    if len(scan_text("h", "qia 与 疾疾 同段")) == 2:
        ok += 1
    if len(scan_text("i", "")) == 0:
        ok += 1
    if len(CHECKLIST) == 3:
        ok += 1
    if len(CHANNEL_HAZARD) == 2:
        ok += 1
    if len(KNOWN_MISSPELL) == 2:
        ok += 1
    if len(CHANNEL_NEAR_MISS) == 9:
        ok += 1
    if len(scan_text("j", "裳绣\u9efc黻")) == 1:
        ok += 1
    if len(scan_text("k", "\u7440 与 \u97c8 同段")) == 2:
        ok += 1
    print("【词面预扫闸·第四十二层｜自检】通过 = {} 条".format(ok))
    return ok


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        args = [a for a in sys.argv[1:] if not a.startswith("-")]
        if not args:
            args = ["note_1524.md"]
        report(args)
