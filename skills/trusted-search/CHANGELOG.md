# 更新日志

## 2026-12-23 更新（1.8.13）

- 内核 1.0.9 rev2（`--contract` → kernel_version 1.0.9）：自检证据材料编号越界拦截（集合外 `[n]` 且无一命中 → `evidence_missing` / exit 13）；已含 1.0.8 的 S9 输出路径收敛（`--output` 必须落在 run 目录内）。
- 修复合并器丢长稿（DW-0567）：段内超集去重加“像标题”前置条件（多出部分 ≤40 字且无句末标点才判污染）→ 同一文章长短两段合并保留长段（「四、」「五、」与实施日期不再丢失）。
- 渠道内容统一：10 渠道回母版内容（name/slug/description、H1、displayName）；渠道名 `skills-sh` → **github**；`attribution.channel=github`（渠道码不变）。
- 兼容：`--run "$RUN" --output 相对名`、单路检索、旧 API Key 流程均不变。

## 2026-12-17 首次发布（1.8.11）

- 以 GitHub 渠道发布「深知可信搜索（法律、政策、标准）」1.8.11，与深知 MaaS 线上版本功能一致。
- 渠道标识：`github`。
- 不含用户 API Key；需要检索时按 README 在本机配置。
