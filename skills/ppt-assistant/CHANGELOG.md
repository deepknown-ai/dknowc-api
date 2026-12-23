# 更新日志

## 2026-12-23 v1.7.7

- 渲染内核 1.0.8 → **1.0.9 rev2**：自检证据带材料集合外 `[n]` 且无一命中 → 判不可回查（`exit 13` / `evidence_missing`）；`--contract` → 1.0.9；5 脚本与锁版逐字节一致。
- S9 输出路径收敛（1.0.8 起）：`--output` 必须落在运行目录内（`--run` 或当前工作目录），越界 `exit 2` 不写文件；`trusted_search`/`build_trace_input`/`websearch_convert`/`merge_search_results` 统一同一口径。
- 渠道内容统一（2026-12-18）：描述/README/CHANGELOG 回母版标准；保留身份层与有书面依据的硬要求；渠道改名 **skills-sh → github**。
- 渠道硬要求保持：baidu/lenovo 描述按限额从母版派生；WorkBuddy `name` 统一 `深知可信PPT`、`description_zh` 按 ≤500 派生、flatten/slim 与瘦身版。

## 2026-12-17 首次发布（1.7.6）

- 以 GitHub 渠道发布「深知可信PPT」1.7.6，与深知 MaaS 线上版本功能一致。
- 渠道标识：`github`。
- 不含用户 API Key；需要检索时按 README 在本机配置。
