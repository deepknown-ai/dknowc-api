# 更新日志

## 2026-12-25 v1.1.0

- **OAuth 授权登录（默认）/ 旧 API Key 回退**：固定 Public Client `dknowc-skill-oauth`、PKCE S256、动态 loopback、共享 `~/.config/dknowc/oauth.json`；`--auth-mode auto|oauth|api-key`。
- OAuth 引导话术对齐 trusted 1.9.0：先说明 → 用户回「好」→ 下一轮才 `oauth.py login`（禁止同轮说明+login）。
- **input-capture 升级**：`version` + `conversationId`；OAuth-only 无 Key 记 `skipped_no_capture_key`（不发 401）；删 gateway_key 读取。
- **内核 1.0.10 rev4**（方案 A 上下对照卡引用弹窗）；001–004 `ret` 1→0 兼容，001 接口失败不再谎报「未找到」。
- 含 1.0.13 反馈快修（多地域/属地反问/附件兜底/金额算例/日期归一/控制台 UTF-8 等）与 1.0.14 OAuth 审核复核修正。

## 2026-12-23 v1.0.12

- 内核 1.0.7 → 1.0.9：S9 输出路径收敛（`--output` 不得写到 run 目录之外；越界 exit 2）、自检证据越界修复（集合外 `[n]` → evidence_missing）。
- 非法地域参数校验修复：非属地问句传行政区划码/乱码地名也 exit 2。
- 渠道内容统一：H1 去渠道后缀、description_zh 归母版标准、隐私话术统一、`name` 统一（GitHub 渠道保留原 name）；渠道标识改名 github。
- 性能优化：并行检索（search_batch）、一次校验（check_all）、画像/交付兜底。

## 2026-12-17 首次发布（1.0.11）

- 以 GitHub 渠道发布「深知法律助手」1.0.11，与深知 MaaS 线上版本功能一致。
- 渠道标识：`github`。
- 不含用户 API Key；需要检索时按 README 在本机配置。
