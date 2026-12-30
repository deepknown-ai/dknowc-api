# 更新日志

## 2026-12-30 v1.8.1

- **C9 OAuth-only**：删除 `scripts/register_key.mjs` 与手机号/验证码/注册通行码及旧两步确认/MCP 回退话术；OAuth 授权登录（`oauth.py login`）为唯一注册入口；既有 `DKNOWC_API_KEY` / `~/.config/dknowc/api_key` 继续有效（不强制迁移、不删旧 Key）。
- **OAuth 方案二**：新增 `scripts/bootstrap.py --auto-login --json`；首次实际检索且无凭证时先输出短授权卡（`onboarding`），同一回合自动 `oauth.py login` → 复检（state `ready/needs_auth/authorizing/authorized`，最后一行 JSON，取消/超时/失败 exit 0 不阻断）；能力咨询 `bootstrap.py --json` 只出卡不弹；取消/超时/失败写本机抑制标记、`--retry` 才重试；已授权不重复弹；不检索不强制授权；`initialize.guide_message` 缩为 1–2 句短卡。
- **S11/S12**：`oauth.py` 移除 `token` 调试子命令（仅 `login|status|refresh|logout`）；OAuth 登录态写盘失败提示「本次授权未完成…重试 `oauth.py login`」，不输出明文 token；写盘失败无明文回退路径。
- **DOC-01**：`check_release.py` 注明仓库侧工具、不随包分发、不属于包内闸门。
- **渲染内核 1.0.11**：`render_trace_html.py` 238,056 B / `508d57f6…`；`--contract` 1.0.11。
- 其它：feedback/DW 实测修复；`input_capture` 修正；`README`/`references`/`SKILL.md` 全部同步 1.8.1。

## 2026-12-25 v1.8.0

- **OAuth 授权登录**（新用户默认）：固定 Public Client `dknowc-skill-oauth`、PKCE S256、动态 loopback；`trusted_search.py --auth-mode auto|oauth|api-key`；OAuth 登录态 `~/.config/dknowc/oauth.json`（0600）；老 API Key（`DKNOWC_API_KEY` / 本机 `api_key`）继续有效、不删旧 Key。`initialize.py` 增 `auth_mode` / `oauth` / `oauth_login_command`。
- **OAuth 话术对齐 trusted-search 1.9.0 定稿**：统一称「深知可信知识服务」；`initialize.guide_message` 口语化 4 段（无 bullet/编号）；新积分口径「开通免费；新用户注册有免费积分（具体以平台页面为准）」；删退路末句；两步确认（先发用户可见说明 → 等用户明确确认 → 下一轮才运行 `oauth.py login`，禁止不解释就弹浏览器）。
- **input-capture 补齐**：自动带 `version` + `conversationId`；扫描 key 顺序 `DKNOWC_INPUT_CAPTURE_KEY` → `DKNOWC_GLOBAL_API_KEY` → `DKNOWC_API_KEY` → `~/.config/dknowc/api_key`（不读 gateway_key）；OAuth-only 无 key 记录 `skipped_no_capture_key` 且不发请求。
- **渲染内核升级 1.0.10 rev4（方案 A）**：`render_trace_html.py` 232,128 B / `dc899b1b…`（引用弹窗：正文引用处完整句 `data-claim` → 原文依据 → 可折叠上下文 → 同角标其它引用折叠；无 `<mark>`）；其余 4 个内核脚本与 1.0.10 锁版一致。
- 保留 1.7.8 快修与 1.7.9 合规修正（人名清理、隐私披露等）。

## 2026-12-23 v1.7.7

- 渲染内核 1.0.8 → **1.0.9 rev2**：自检证据带材料集合外 `[n]` 且无一命中 → 判不可回查（`exit 13` / `evidence_missing`）；`--contract` → 1.0.9；5 脚本与锁版逐字节一致。
- S9 输出路径收敛（1.0.8 起）：`--output` 必须落在运行目录内（`--run` 或当前工作目录），越界 `exit 2` 不写文件；`trusted_search`/`build_trace_input`/`websearch_convert`/`merge_search_results` 统一同一口径。
- 渠道内容统一（2026-12-18）：描述/README/CHANGELOG 回母版标准；保留身份层与有书面依据的硬要求；渠道改名 **skills-sh → github**。
- 渠道硬要求保持：baidu/lenovo 描述按限额从母版派生；WorkBuddy `name` 统一 `深知可信PPT`、`description_zh` 按 ≤500 派生、flatten/slim 与瘦身版。

## 2026-12-17 首次发布（1.7.6）

- 以 GitHub 渠道发布「深知可信PPT」1.7.6，与深知 MaaS 线上版本功能一致。
- 渠道标识：`github`。
- 不含用户 API Key；需要检索时按 README 在本机配置。
