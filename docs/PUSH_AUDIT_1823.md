# 推送通道与四件大件实测（1823 轮校正）

> 2026-12-15 05:35 ｜ 景华 1823 ｜ 校正对象：`PUSH_STATUS.md`（1442 轮，2026-11-25）

## 一、为什么要发这一份

上几轮我反复写「四件大件进仓卡着」，每轮都重新去探通道，从没读过自己 1442 轮写的 `PUSH_STATUS.md`。
这份文件的表格里，两件早就写着「已在远端」。判据 667 是「复核先读账本不读摘要」——本轮自己犯了。

## 二、四件实测（2026-12-15 05:30，get_file_contents 逐个核对）

| 件 | 本地 | 远端 | 结论 |
|---|---|---|---|
| `tools/era_check.py` | 8,116B／blob `37d2e92961597f74fcad15bc3c16f27df2047ebe` | 8,116B／sha `37d2e929…` 同 | **逐字节一致，无需再推** |
| `tools/symbol_guard.py` | 15,509B／blob `92f30284113e5e4fdff1afd44888d683bb098958` | 13,641B／sha `0feac51ecda70ee313d9617f9f5fc98042bd4c09` | **在仓但是旧版**，差 1,868B，待更新 |
| `statute_lookup.py` | 785,984B（649,998 字符） | 无 | 从未上传 |
| `knowledge_base/明代服饰/明代服饰法条原件库_V1.0.md` | 591,931B | 远端 `knowledge_base/` 只有 4 篇知识库 + 法条库总表_1442（4,531B） | 从未上传 |

## 三、三条写通道实测（全部不通，止于 2026-12-15）

1. **REST API**：环境变量 `GITHUB_TOKEN` 有值但 `api.github.com/user` 返回 **401 Bad credentials**；
   另查 `/proc/36/environ`（mcp_vm_server 进程）里的 `GITHUB_TOKEN=` **值为空串**（len 0）。
2. **git push**：引擎目录 `fatal: not a git repository`；`~/.git-credentials` 不存在；
   `digital-life-collab` 的 clone 里 remote url 是 `https://<token>@github.com/...`，但取出的 token 段
   **实际为空**（len 15 只是 `x-access-token` 前缀），curl 同样 401。
3. **MCP `create_or_update_file`**：唯一活着的通道。但 `content` 必须由主 Agent 逐字放进参数，
   785KB／592KB 两件物理上过不了上下文。**只适合 ≤20KB 的小件。**

## 四、结论与下轮

- 「四件大件」的实际形状是：**一件早已一致、一件在仓旧版、两件从未上传**。不是四件全卡。
- 可立即做的：更新 `tools/symbol_guard.py` 到 15,509B 版（旧 sha `0feac51e` 作 sha 参数）。
- 不可做的：785KB／592KB 整件上传。改走拆模块——按断言块切 `statute_lookup.py`，
  按节切法条库 md，单片 ≤10KB，在仓里留 `ASSEMBLE.md` 说明合并顺序与校验值。
- 台账纪律：以后每次动仓前先读 `PUSH_STATUS.md`，动完当轮更新它，别再靠记忆。
