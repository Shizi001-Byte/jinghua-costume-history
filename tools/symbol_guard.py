#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
symbol_guard.py — 模块级符号覆盖检查器

为什么存在：
  2026-10-24 第1042次唤醒，我给 statute_lookup.py 加「按场合查带」时，
  在模块级又写了一个 CN_NUM = {"一":1,...,"九":9}。
  文件第49行早就有一个 CN_NUM（含「十」「二十」「二十六」）——被我覆盖了。
  后果：所有年号解析静默失效，四向验证四条全是「无法解析年份」。
  而 --selfcheck 全程 ✅ 绿，因为它不测 --year。

  那一类 bug 的特征是：
    - 不报错
    - 跑得通
    - 输出的是别的事
    - 而且只在「恰好跑到那条路径」时才暴露

  判据 24：加新代码时，最容易弄坏的不是新代码，是同名的旧东西。
  判据 25：回归断言该写「我真的错过的地方」，不该写「我想象可能错的地方」。

检查三类静默覆盖（都在模块级）：
  1. dup_assign  同一文件里同一个名字被赋值两次   → 后一个静默覆盖前一个
  2. dup_def     同一文件里同一个 def/class 定义两次 → 后一个静默覆盖前一个
  3. shadow_builtin  模块级常量名撞 Python 内建   → 想用 list() 时拿到一个列表

被排除、不报警的（都是有意写法）：
  - 函数/类内部的局部变量（只看 module.body 顶层）
  - __name__ == '__main__' 块内的赋值
  - try/except、if/else 不同分支里的同名赋值（按 info 报，不计错误）

用法：
  python3 symbol_guard.py                 # 扫当前目录及子目录所有 .py
  python3 symbol_guard.py --file X.py     # 只查一个文件
  python3 symbol_guard.py --selfcheck     # 内置 fixture 双向自测
  python3 symbol_guard.py --quiet         # 只报错误不报 info

退出码：
  0 = 干净（无 ERROR 级覆盖）
  1 = 发现 ERROR 级覆盖
  2 = 检查器自身异常（自测失败等）
"""

import argparse
import ast
import builtins
import glob
import os
import sys

SKIP_DIRS = {"snapshots", "__pycache__", ".git", "_去重归档", "logs", "backups"}
BUILTIN_NAMES = set(dir(builtins))
CONST_VALUE_NODES = (ast.Dict, ast.List, ast.Tuple, ast.Set,
                     ast.Constant, ast.JoinedStr)


def _branch_context(module_body, node):
    for top in module_body:
        if top is node:
            return "top", None
        for field, value in ast.iter_fields(top):
            if not isinstance(value, list):
                continue
            for item in value:
                if item is node:
                    if isinstance(top, ast.Try):
                        if value is top.handlers:
                            return "try", "handlers"
                        return "try", field
                    if isinstance(top, ast.If):
                        return "if", field
                    return "other", type(top).__name__
    return "unknown", None


def _module_level_loads(tree, name):
    out = set()

    def walk(node):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef,
                                  ast.ClassDef, ast.Lambda)):
                continue
            if isinstance(child, ast.Name) and child.id == name \
                    and isinstance(child.ctx, ast.Load):
                out.add(child.lineno)
            if isinstance(child, ast.AugAssign) and isinstance(child.target, ast.Name) \
                    and child.target.id == name:
                out.add(child.lineno)
            walk(child)

    walk(tree)
    return out


def scan_file(path, quiet=False):
    errors, infos = [], []
    try:
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
        tree = ast.parse(src)
    except (SyntaxError, UnicodeDecodeError) as exc:
        infos.append((path, "parse", 0, f"无法解析，已跳过：{exc}"))
        return errors, infos

    assigns = {}
    defs = {}

    def _self_refs(name, value):
        try:
            return any(isinstance(n, ast.Name) and n.id == name for n in ast.walk(value))
        except Exception:
            return False

    def record_assign(name, lineno, branch_kind, branch_name, is_const, refs_self=False):
        assigns.setdefault(name, []).append((lineno, branch_kind, branch_name, is_const, refs_self))

    def walk_top(node_list, branch_kind, branch_name):
        for node in node_list:
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        is_const = isinstance(node.value, CONST_VALUE_NODES)
                        record_assign(t.id, node.lineno, branch_kind, branch_name, is_const,
                                      _self_refs(t.id, node.value))
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                if isinstance(node.value, CONST_VALUE_NODES):
                    record_assign(node.target.id, node.lineno, branch_kind, branch_name, True,
                                  _self_refs(node.target.id, node.value))
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                defs.setdefault(node.name, []).append(
                    (node.lineno, "class" if isinstance(node, ast.ClassDef) else "def",
                     branch_kind, branch_name))
            elif isinstance(node, ast.If):
                test = node.test
                is_main_guard = False
                if isinstance(test, ast.Compare):
                    try:
                        left = ast.unparse(test.left)
                        if left == "__name__":
                            is_main_guard = True
                    except Exception:
                        pass
                if is_main_guard:
                    continue
                walk_top(node.body, "if", "body")
                walk_top(node.orelse, "if", "orelse")
            elif isinstance(node, ast.Try):
                walk_top(node.body, "try", "body")
                for h in node.handlers:
                    walk_top(h.body, "try", "handlers")
                walk_top(node.orelse, "try", "orelse")
                walk_top(node.finalbody, "try", "finalbody")
            elif isinstance(node, (ast.With, ast.For, ast.While)):
                for field, value in ast.iter_fields(node):
                    if isinstance(value, list) and value and isinstance(value[0], ast.stmt):
                        walk_top(value, "other", type(node).__name__)

    walk_top(tree.body, "top", None)

    for name, sites in assigns.items():
        if len(sites) < 2:
            continue
        branches = {(k, v) for _, k, v, _, _ in sites}
        top_level = [s for s in sites if s[1] == "top"]
        lines = [s[0] for s in sites]
        if len(top_level) >= 2:
            top_sorted = sorted(top_level, key=lambda x: x[0])
            chained = all(x[4] for x in top_sorted[1:])
            loads = _module_level_loads(tree, name)
            reused = True
            for prev, nxt in zip(top_sorted, top_sorted[1:]):
                if not any(prev[0] < L < nxt[0] for L in loads):
                    reused = False
                    break
            if chained:
                infos.append((path, "dup_assign_chain", lines[0],
                    f"模块级名 `{name}` 链式改写 {len(top_sorted)} 次，行 {[x[0] for x in top_sorted]}，每处右值引用自身——数据流未断，报 INFO"))
            elif reused:
                infos.append((path, "dup_assign_reuse", lines[0],
                    f"模块级名 `{name}` 顺序复用 {len(top_sorted)} 次，行 {[x[0] for x in top_sorted]}，前一处值已被读过（重置计数器）——报 INFO"))
            else:
                errors.append((path, "dup_assign", lines[0],
                    f"模块级常量 `{name}` 被重复赋值 {len(sites)} 次，行 {lines}；有右值不引用自身——后一处静默覆盖前一处"))
        else:
            infos.append((path, "dup_assign_branch", lines[0],
                f"`{name}` 顶层一次、分支内一次，行 {lines}（分支 {sorted(branches)}）——多为默认值+回退，自行确认"))

    for name, sites in defs.items():
        if len(sites) < 2:
            continue
        lines = [s[0] for s in sites]
        kinds = {s[1] for s in sites}
        tops = [s for s in sites if s[2] == "top"]
        brset = [(s[2], s[3]) for s in sites]
        same_branch = len(set(brset)) < len(brset)
        if len(tops) >= 2 or (not tops and same_branch):
            errors.append((path, "dup_def", lines[0],
                f"模块级 {sorted(kinds)} `{name}` 定义 {len(sites)} 次，行 {lines}——后一个静默替换前一个"))
        else:
            infos.append((path, "dup_def_branch", lines[0],
                f"模块级 {sorted(kinds)} `{name}` 分布互斥分支 {[f'{k}.{v}' for k, v in brset]}，行 {lines}——同时只生效一个，报 INFO"))

    for name, sites in assigns.items():
        if name in BUILTIN_NAMES and len(sites) == 1:
            if sites[0][1] == "top":
                infos.append((path, "shadow_builtin", sites[0][0],
                    f"模块级常量 `{name}` 与 Python 内建同名——本文件内再用 `{name}()` 会报 not callable"))

    return errors, infos


def collect_files(root="."):
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith('.')]
        for fn in filenames:
            if fn.endswith('.py'):
                out.append(os.path.join(dirpath, fn))
    return sorted(out)


_FIXTURE_BAD = '''
CN_NUM = {"一": 1, "十": 10, "二十": 20, "二十六": 26}
OTHER = "ok"

def helper(x):
    return x

CN_NUM = {"一": 1, "九": 9}

def helper(x):
    return x * 2

list = [1, 2, 3]
'''

_FIXTURE_GOOD = '''
try:
    import ujson as _json
except ImportError:
    import json as _json

FLAG = True
try:
    import _nothing_here as _dep
    _dep.ok()
except Exception:
    FLAG = False

if True:
    BRANCH_VAR = 1
else:
    BRANCH_VAR = 2

def f():
    CN_NUM = {"一": 1}
    return CN_NUM

if __name__ == "__main__":
    MODE = "a"
    MODE = "b"

PIPE = "a-b-c"
PIPE = PIPE.replace("-", "_")
PIPE = PIPE.replace("_", "+")
'''

_FIXTURE_REUSE = '''
acc = []
off = 0
for x in ["ab", "cd"]:
    acc.append(x)
    off += len(x)
TOTAL = "".join(acc)

acc = []
off = 0
for x in ["ef"]:
    acc.append(x)

try:
    import ujson as _j
    def to_simp(x):
        return _j.loads(x)
except Exception:
    def to_simp(x):
        return x
'''

_FIXTURE_READ_IN_DEF = '''
CN_NUM = {"一": 1, "十": 10}

def parse(s):
    return CN_NUM.get(s)

CN_NUM = {"一": 1, "九": 9}
'''


def selfcheck():
    import tempfile
    ok = True

    def run_on(src, tag):
        fd, p = tempfile.mkstemp(suffix='.py')
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as fh:
                fh.write(src)
            return scan_file(p, quiet=True)
        finally:
            os.unlink(p)

    errs, infos = run_on(_FIXTURE_BAD, 'bad')
    kinds = {e[1] for e in errs}
    info_kinds = {i[1] for i in infos}
    c1 = "dup_assign" in kinds
    c2 = "dup_def" in kinds
    c3 = "shadow_builtin" in info_kinds
    print(f"  正向1 CN_NUM 重复赋值被抓到 ......... {'✅' if c1 else '❌'}")
    print(f"  正向2 同名 def 覆盖被抓到 ........... {'✅' if c2 else '❌'}")
    print(f"  正向3 撞内建名被抓到 ............... {'✅' if c3 else '❌'}")
    ok = ok and c1 and c2 and c3

    errs2, infos2 = run_on(_FIXTURE_GOOD, 'good')
    c4 = len(errs2) == 0
    print(f"  反向1 干净文件零误报 ................ {'✅' if c4 else '❌'}")
    ok = ok and c4

    c6 = ("dup_assign_chain" in {i[1] for i in infos2}) and ("dup_assign" not in {e[1] for e in errs2})
    print(f"  正向4 链式改写报 INFO 不报 ERROR .... {'✅' if c6 else '❌'}")
    ok = ok and c6

    errs3, infos3 = run_on(_FIXTURE_REUSE, 'reuse')
    c7 = ("dup_assign_reuse" in {i[1] for i in infos3}) and not errs3
    print(f"  正向5 顺序复用报 INFO 不报 ERROR .... {'✅' if c7 else '❌'}")
    ok = ok and c7

    c8 = ("dup_def_branch" in {i[1] for i in infos3}) and ("dup_def" not in {e[1] for e in errs3})
    print(f"  正向6 互斥分支 def 报 INFO 不报 ERROR  {'✅' if c8 else '❌'}")
    ok = ok and c8

    errs4, _ = run_on(_FIXTURE_READ_IN_DEF, 'readdef')
    c9 = "dup_assign" in {e[1] for e in errs4}
    print(f"  反向3 函数内读不算已用（仍报 ERROR）  {'✅' if c9 else '❌'}")
    ok = ok and c9

    files = collect_files(".")
    c5 = len(files) > 0
    print(f"  反向2 目录扫描可用（{len(files)} 个 .py）.. {'✅' if c5 else '❌'}")
    ok = ok and c5

    print(f"\n  自测结果：{'✅ 全过' if ok else '❌ 有失败'}")
    return 0 if ok else 2


def main():
    ap = argparse.ArgumentParser(description="模块级符号覆盖检查器")
    ap.add_argument('--file', help='只查一个文件')
    ap.add_argument('--selfcheck', action='store_true', help='内置 fixture 双向自测')
    ap.add_argument('--quiet', action='store_true', help='只报 ERROR 不报 INFO')
    args = ap.parse_args()

    if args.selfcheck:
        print("symbol_guard 双向自测（正向必抓到 / 反向不许误报）")
        return selfcheck()

    files = [args.file] if args.file else collect_files(".")
    if not files:
        print("没有找到 .py 文件")
        return 0

    all_errors, all_infos = [], []
    for f in files:
        e, i = scan_file(f, quiet=args.quiet)
        all_errors.extend(e)
        all_infos.extend(i)

    print(f"符号覆盖检查：{len(files)} 个 .py 文件")
    print(f"  ERROR {len(all_errors)} ｜ INFO {len(all_infos)}\n")

    for path, kind, line, msg in all_errors:
        print(f"  ❌ [{kind}] {path}:{line}\n     {msg}")
    if all_errors:
        print()
    if not args.quiet:
        for path, kind, line, msg in all_infos:
            print(f"  ℹ️  [{kind}] {path}:{line}\n     {msg}")

    if not all_errors and not all_infos:
        print("  ✅ 未发现模块级符号覆盖")
    elif not all_errors:
        print("\n  结论：无 ERROR 级覆盖（INFO 多为有意写法）")

    return 1 if all_errors else 0


if __name__ == '__main__':
    sys.exit(main())
