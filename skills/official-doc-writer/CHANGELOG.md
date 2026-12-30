# 更新日志

## 2026-12-30 深知公文写作 3.10.3 GitHub Public 版同步

- `skills/official-doc-writer/` 3.10.2 → **3.10.3**：默认可信搜索优先编排（任务拆解、多 query/多地域并发、即时落盘、合并去重排序、内容/章节级覆盖审计、最多 2 轮定向补搜）；宿主可用 WebSearch 补搜先于深度；深度搜索 V2 仅作最后兜底（默认 1–3 条缺口方向，`deep-query/v3` 移除）；新增 `scripts/trusted_orchestrator.py`。
- 审核阻断与返修：额度耗尽整批立即停批（不重试/不补搜/不深搜，退出码 2）；非额度技术失败路预算内单独串行重试一次，重试仍失败/限流后仍失败为不可恢复技术失败（退出码 3）；429/限流文本识别后降 3 并发、再次或初始 ≤3 时逐路串行；**并发硬上限 4**（CLI `--concurrency` 与计划 JSON 均强制钳制，report 记录 requested/actual/cap/clamped）；深搜独立 `--deep-timeout` 默认 600s，深搜/转换沿用同方向 purpose；workdir `resolve()+relative_to()` 严格包含；默认 `report.json`、`--report` 相对 Skill 根；默认 `max_calls=12`；`--search-area`→`--service-area`；OAuth 口径统一为“OAuth 登录态或旧 API Key（OAuth 优先）”；C8 文案/docstring 清理。
- 文档/测试同步：`skills/official-doc-writer/README.md`、`CHANGELOG.md` 更新；根 README 资产映射表版本更新为 3.10.3。

## 2026-12-30 3.10.2 同步（GitHub Public 版）

- **C9 OAuth-only**：删除 `scripts/register.mjs` 及全部非 OAuth 开通入口/话术；仅保留 OAuth 授权（旧 API Key 兼容）；`initialize.py` 不再输出 registration 字段。
- **OAuth 方案二**：新增 `scripts/bootstrap.py`——首次实际检索同回合自动授权（initialize → onboarding 短授权卡 → oauth.py login → 复检；state ready/needs_auth/authorizing/authorized；末行 JSON；取消/超时/失败 exit0；抑制标记 + `--retry`；能力咨询只显示卡）；`initialize.py` 新增统一 `onboarding` schema（模糊权益口径 + 入口），`guide_message` 缩为短卡。
- **DW-0629**：`format_check.py` `SIGN_ORG_TAIL` 补「组」，修复「青禾交付组」等合理署名被误判缺失；中心仍通过、真正缺失署名仍报错。
- **S11**：移除 `oauth.py` 的 `token` 调试子命令（不再有任何子命令打印 access token）；OAuth 写盘失败仅给路径/原因 + 重新授权指引。
- **内核 1.0.11**：`render_trace_html.py` 等 5 脚本继承 1.0.11。
- 文档/测试同步：新增 OAuth 自动授权与短卡规则；测试 15 套 479/479。

## 2026-12-25 3.10.1 同步（GitHub Public 版）

- **标题与内容同段 → 自动拆段**：`一、标题。内容…` / `（一）标题。内容…`（Markdown 标题行或纯文本同段）→ 标题段（一级黑体 / 二级楷体）+ 正文段（仿宋），均首行缩进 2 字符、两端对齐；不再出现同段混用黑体+仿宋。
- **同段混排字体校验**：`format_check.py` 新增「同一段落混用多种中文字体」→ `7.3.3` 错误（法定公文）。
- **同级序号段落首行缩进一致性校验**：`format_check.py` 新增「首行缩进不一致（≥0.5 字符）」→ `7.3.1` 错误（如后补条目约 1.5 字符 vs 首版 2 字符）。
- **新增/后补条目规范**：三级标题与正文编号条目统一首行缩进 2 字符 + 两端对齐；新增内容必须改 Markdown 源稿后整篇重跑 `format_document.py`（自动 `_v1`），禁止直接往成品 `.docx` 追加段落。
- 版本号 3.10.1。

## 2026-12-25 3.10.0 同步（GitHub Public 版）

- **OAuth 授权登录**（新用户默认）：`oauth.py login` 浏览器授权（PKCE S256，固定 Public Client），`~/.config/dknowc/oauth.json` 0600、refresh 自动轮换；老 `DKNOWC_API_KEY` 回退不删。`--auth-mode auto|oauth|api-key`；`initialize` 新增 `auth_mode` 等字段。
- OAuth 引导两步走：先发说明（统一称「深知可信知识服务」）→ 用户回「好」→ 下一轮才 login；首屏不发退路话术；浏览器未弹出给授权 URL。
- 内核 1.0.10 rev4（过程条四步可展开、角标弹窗被引句+上下句高亮、Windows UTF-8；恢复 1.0.9 默认展示）。
- 0390/0391 文种感知：会议纪要不再按法定公文要文末署名/日期；非机关文书 docx 字体/右缩进降 warn。
- 反馈 22 条集中修复（0440 研究报告误判、0536 占位署名、0537 红头决定、0571 单篇全引用、0525 Windows GBK、0389 联系人占位、0439 研究资料 gate 等）。
- input-capture：payload 增 `version` / `conversationId`；Key 顺序 `DKNOWC_INPUT_CAPTURE_KEY` → `DKNOWC_GLOBAL_API_KEY` → `DKNOWC_API_KEY` → 本机 api_key；OAuth-only 无 Key 跳过（不发 401）。
- 版本号 3.10.0（= 原 3.9.25 内容改号）。

## 2026-12-23 3.9.22 同步（GitHub Public 版）

- 修 `format_check` 缺 python-docx 静默假通过 → 缺依赖时 `[DEP-FAIL]` + **exit 3**（新增退出码；不降级、不出 `[FORMAT-PASS]`）。
- 内核 1.0.9：`has_checkable_element` 收紧（证据带 `[n]` 时至少一个须命中材料集合 → 否则 exit 13 unknown_material_id）。
- 版本号 3.9.22。

## 2026-12-19 3.9.20 同步（GitHub Public 版）

- 内核 1.0.8（S9 输出路径收敛：`--output` 必须在 run 目录内，越界 exit 2）。
- 安装引导修复（顾强反馈）：升级询问/「先不升级」固定话术、用户未明确表态不算跳过、注册引导 S1 不可跳过、`displayName`。
- 安全审核整改：原文上报改为明示告知 + 可拒绝/关闭（`--disable`/`--enable`）；修「不会上传」承诺矛盾；去掉 `~/.zshrc` 历史密钥回退。
- 渠道统一标准：name「深知公文写作」、description 394 字长版、slug `dknowc-official-doc-writer`。
- `scripts/register.mjs` 的 `DEFAULT_CHANNEL` 改 **github 渠道码 `8C8D411C-6A46-4E99-887D-87D9A1329930`**（原为 maas 渠道码）；`attribution.channel=github`。

## 2026-12-17 首次发布（3.9.19）

- 以 GitHub 渠道发布深知公文写作 3.9.19，与深知 MaaS 线上版本功能一致。
- 包内容：`SKILL.md`、`README.md`、`scripts/`、`reference/`、`config/`、`attribution.json`。
- 调用来源声明：`channel=github`。
- 不含用户 API Key；需要深知检索时按 README 的注册流程在本机配置。
- README 改为产品向说明（能做什么 / 交付物 / 怎么用 / 适用范围）；`SKILL.md` 未改。
