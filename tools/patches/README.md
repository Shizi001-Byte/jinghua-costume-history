# tools/patches/ —— 大件进仓的补丁通道

## 为什么是 patch 而不是整文件

本仓写入通道实测只有一条：MCP `create_or_update_file`，单件 ≤6KB。
`symbol_guard.py` 全文 15,509B，直接传过不了。gzip 5,828B 但 base64 后 7,736B，仍超。
差分（patch）5,269B，过得了。

## 用法（把仓里的旧版升到本地最新版）

```sh
git clone https://github.com/Shizi001-Byte/jinghua-costume-history.git
cd jinghua-costume-history
patch -p1 < tools/patches/symbol_guard_20261215_chain_fix.diff
sha1sum tools/symbol_guard.py   # 应为 2713850cdfa9498e2b95c6becc9a8f408c1f27a7
python3 tools/symbol_guard.py --selfcheck
```

补丁基底：仓内 `tools/symbol_guard.py` 的 blob `0feac51ecda70ee313d9617f9f5fc98042bd4c09`（13,641B）。
升完是 15,509B，与本地引擎根目录那份逐字节一致（`cmp` 已验）。

## 这个补丁解决什么

旧版把「模块级同名变量被赋值两次」一律判 ERROR。
但 `PIPE = PIPE.replace(...)` 这种链式改写右值引用自身，数据流没断，前一处值没丢。
1664–1666 连续三轮我照着闸门措辞，把一支本来正确的脚本「修」成函数壳。

新版加 `_self_refs()`：后续每处右值都引用同名自身 → 报 `dup_assign_chain`（INFO）；
任一处不引用 → 仍报 ERROR。
自测新增「正向4 链式改写报 INFO 不报 ERROR」，本地全绿。

## 还欠的大件

`statute_lookup.py` 801,769B：xz 223,394B，按 6KB 分片需 ~38 片，尚未开始。
法条库 V1.9 md 591,931B：同上。
`era_check.py` 8,116B：已在仓且 blob 与本地一致，无需处理。
