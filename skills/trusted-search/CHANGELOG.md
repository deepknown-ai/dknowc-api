# 更新日志

## 2026-12-30 更新（1.9.2）

- **检索编排**：新增 `scripts/search_orchestrator.py`，多地域按单值地域逐地拆路（policy / data / case 三路），复用 `search_batch.py` 并发与 `merge_search_results.py` 合并去重；做地域、关键词、标题与有效证据覆盖审计，缺口才有限补搜（首轮 + 1 次补搜，`--max-rounds 2`）。
- **失败与额度语义**：非额度失败路单独串行重试一次；`quota_exhausted=true` 整批立即停止且不重试。
- **默认路由**：多地域/复杂问题先逐地可信检索 + 覆盖审计；仍缺地域/基层/专业主题证据时，由执行 Skill 的宿主 Agent 使用其可用 WebSearch 补搜（不指定提供方；MaaS `searchChannel=webSearch` 仅可选 API/回退）；深搜仅低覆盖/关键缺口最后兜底，用户明确要求深搜时直接调用。
- **用户可见分组标签**：合并与报告分组使用内容标签（如“政策依据·北京市”“补充检索”），不把程序路由名或文件名带入报告/HTML。
- **OAuth 回调结果页**：`scripts/oauth.py` 增加统一自包含结果页（成功/取消/错误等）与安全响应头（`Cache-Control: no-store`、`Referrer-Policy: no-referrer`、`X-Content-Type-Options: nosniff`），不改 OAuth 协议。
- **验证**：trusted 24/24 测试文件通过；OAuth 回调一致性 81/81；`check_release` GATE-PASS。

## 2026-12-30 更新（1.9.1）

- **OAuth 交互方案二**：首次实际检索且未授权时，先展示短授权卡，并在**同一回合**通过 `scripts/bootstrap.py --auto-login --json` 自动拉起 OAuth、完成复检；能力咨询只展示授权卡、不自动弹浏览器；已授权不重复弹；取消/超时/失败不阻断。
- **C9 仅 OAuth 注册**：移除 `register_key.mjs` 及手机号/短信验证码/领题/MCP 取 Key 回退路径与话术；既有 API Key 继续可用（不强制迁移、不删除），不再生成或写入新 API Key；`oauth.py` 删除 `token` 子命令，任何 CLI 均不打印 access/refresh token。
- **内核 1.0.11**：引用弹窗「原文依据」从来源原文定位最贴近原句，不拿改写句或来源首句冒充；扫描件/附件来源卡增加「查看附件」直链，缺链时使用「已核验（N 条依据不可回看）」限定徽标。
- **登录态与调用修复**：DW-0583 access 过期但有 refresh 时不再误判未登录；DW-0604 交付落点、DW-0607 版本自检、DW-0624 授权超时提示、DW-0625 调用说明同步修正。
- **回归**：23 个测试文件 0 失败。

## 2026-12-24 更新（1.9.0）

- **OAuth 正式接入 + 两步确认**：`auth_mode=none` 时先说明并等用户确认（回「好」），确认后的下一轮才运行 `oauth.py login` 打开授权页；OAuth 引导统一称「深知可信知识服务」，5 段口语定稿；免费额度口径为「新用户注册有免费积分，具体以平台页面为准」；手机号/验证码只在无浏览器 / 拒绝 OAuth 回退里提。
- **内核 1.0.10 rev4（方案 A）**：引用弹窗为「正文引用处完整句 + [n] + 引用计数 → 原文依据 → 上下文（默认折叠）→ 同角标多引用折叠」；无 `<mark>`、无加粗；过程条四步 / Windows UTF-8 等保留。
- **input-capture OAuth 401 修复**：删除 gateway_key 兜底；OAuth-only 无可用 Key → `skipped_no_capture_key` 不发请求；自动上报补 `version` + `conversationId`。
- **性能工具**：`--timing`、`search_batch.py`、`search_and_check.py`、`finalize_report.py`。
- 其它：1.8.15 同号重封内容（MCP 取 Key 仅回退、人名清理等）。

## 2026-12-23 更新（1.8.13）

- 内核 1.0.9 rev2（`--contract` → kernel_version 1.0.9）：自检证据材料编号越界拦截（集合外 `[n]` 且无一命中 → `evidence_missing` / exit 13）；已含 1.0.8 的 S9 输出路径收敛（`--output` 必须落在 run 目录内）。
- 修复合并器丢长稿（DW-0567）：段内超集去重加“像标题”前置条件（多出部分 ≤40 字且无句末标点才判污染）→ 同一文章长短两段合并保留长段（「四、」「五、」与实施日期不再丢失）。
- 渠道内容统一：10 渠道回母版内容（name/slug/description、H1、displayName）；渠道名 `skills-sh` → **github**；`attribution.channel=github`（渠道码不变）。
- 兼容：`--run "$RUN" --output 相对名`、单路检索、旧 API Key 流程均不变。

## 2026-12-17 首次发布（1.8.11）

- 以 GitHub 渠道发布「深知可信搜索（法律、政策、标准）」1.8.11，与深知 MaaS 线上版本功能一致。
- 渠道标识：`github`。
- 不含用户 API Key；需要检索时按 README 在本机配置。
