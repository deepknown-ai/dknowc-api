# 更新日志

## 2026-12-30 v1.1.1

- **C9 · 仅 OAuth 授权登录开通**：移除手机号+短信验证码注册回退与 MCP `create_api_key` 落盘入口，删除 `scripts/register_key.mjs`；OAuth 不可用/被拒时明确失败并继续引导 OAuth；不索要凭据、不提供非 OAuth 注册入口；旧 API Key 仅兼容读取，不删旧 Key。
- **S11 · OAuth 写盘失败指引**：`oauth.py` 写入失败给出路径 + 中文重试指引（检查配置目录权限后重跑 `oauth.py login`），绝不打印 token。
- **OAuth 方案二 · 首次实际检索自动授权**：新增 `scripts/bootstrap.py --auto-login --json`（initialize → 短授权卡 → 同回合 OAuth → 复检）；`state=ready/needs_auth/authorizing/authorized`，取消/超时/失败不阻断、exit 0；冷却期内不反复弹、`--retry` 显式重试；能力咨询只出短卡不弹；`initialize.onboarding` 五线统一 schema（权益仅模糊口径+入口）；移除旧确认话术。
- **安全**：移除 `oauth.py token` 调试子命令与 access token 打印路径。
- **内核 1.0.11**：`render_trace_html.py` 升级（DW-0596 来源原句摘录 + DW-0603 标题回退，官方 1.0.11 收编）；5 脚本一致。
- **1.1.1 复核整改**：Python 3.9 兼容、地域来源/域名推断修正、最新修正日提示、问题画像补全、外部材料转换保留办理地域、交付路径支持工作区 runs、版本自检、语义检索同源分组/来源层级等；回归 601 项通过。

## 2026-12-25 v1.1.0

- **OAuth 授权登录（默认）/ 旧 API Key 回退**：固定 Public Client `dknowc-skill-oauth`、PKCE S256、动态 loopback、共享 `~/.config/dknowc/oauth.json`；`--auth-mode auto|oauth|api-key`。
- OAuth 授权首次接入（当版采用两步确认；1.1.1 起改为首次实际检索自动授权并移除旧确认话术）。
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
