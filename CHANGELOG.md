# 更新日志

## 2026-12-30 深知公文写作 3.10.3 GitHub Public 版同步

- `skills/official-doc-writer/` 3.10.2 → **3.10.3**：默认可信搜索优先编排（任务拆解、多 query/多地域并发、即时落盘、合并去重排序、内容/章节级覆盖审计、最多 2 轮定向补搜）；宿主可用 WebSearch 补搜先于深度；深度搜索 V2 仅作最后兜底（默认 1–3 条缺口方向，`deep-query/v3` 移除）；新增 `scripts/trusted_orchestrator.py`。
- 审核阻断与返修：额度耗尽整批立即停批（不重试/不补搜/不深搜，退出码 2）；非额度技术失败路预算内单独串行重试一次，重试仍失败/限流后仍失败为不可恢复技术失败（退出码 3）；429/限流文本识别后降 3 并发、再次或初始 ≤3 时逐路串行；**并发硬上限 4**（CLI `--concurrency` 与计划 JSON 均强制钳制，report 记录 requested/actual/cap/clamped）；深搜独立 `--deep-timeout` 默认 600s，深搜/转换沿用同方向 purpose；workdir `resolve()+relative_to()` 严格包含；默认 `report.json`、`--report` 相对 Skill 根；默认 `max_calls=12`；`--search-area`→`--service-area`；OAuth 口径统一为“OAuth 登录态或旧 API Key（OAuth 优先）”；C8 文案/docstring 清理。
- 文档/测试同步：`skills/official-doc-writer/README.md`、`CHANGELOG.md` 更新；根 README 资产映射表版本更新为 3.10.3。

## 2026-12-30 可信搜索 1.9.2 GitHub Public 版同步

- `skills/trusted-search/` 1.9.1 → **1.9.2**：新增检索编排（单值地域拆路、policy/data/case 三路并发、覆盖审计、首轮 + 1 次补搜、非额度失败串行重试一次、quota 整批停）；默认可信优先、宿主 WebSearch 补搜（provider-neutral）、深搜仅低覆盖/关键缺口最后兜底；用户可读分组标签；OAuth 回调结果页与发布检查器 data URI 规则同步。
- `README.md` 资产映射表 trusted-search 版本更新为 1.9.2；`skills/trusted-search/README.md`、`CHANGELOG.md` 同步更新。

## 2026-12-30 可信PPT 1.8.1 GitHub Public 版同步

- `skills/ppt-assistant/` 1.8.0 → **1.8.1**：**C9 OAuth-only**（删除 `register_key.mjs` 与手机号/验证码/注册通行码及旧确认话术，OAuth 为唯一注册入口，旧 API Key 继续可读不删）；**OAuth 方案二**（`scripts/bootstrap.py --auto-login --json` 首次实际检索同回合短授权卡+自动授权+复检；`initialize.onboarding` 五字段短卡；能力咨询只出卡不弹；取消/超时/失败 exit0 不阻断并抑制重复弹、`--retry` 重试）；**S11/S12**（移除 `oauth.py token` 子命令；写盘失败只回重试指引、不输出明文）；**DOC-01**；**渲染内核 1.0.11**（`render_trace_html.py` 238,056 B / `508d57f6…`，contract 1.0.11）。
- `README.md` 资产映射表 ppt-assistant 版本更新为 1.8.1；`skills/ppt-assistant/README.md`、`CHANGELOG.md` 同步更新。

## 2026-12-30 税务助手 1.1.1 GitHub Public 版同步

- `skills/tax-assistant/` 1.1.0 → **1.1.1**：**C9 只用 OAuth 注册/开通**（移除 `register_key.mjs` 与手机号/短信/注册通行码/旧两步确认话术）；**OAuth onboarding 方案二**（`scripts/bootstrap.py --auto-login --json`、统一 `onboarding` 短授权卡、首次实际检索自动授权、取消/超时/失败不阻断、能力咨询不弹、已授权不重复弹）；**移除 `oauth.py token` 子命令**；DOC-01 删除失效 `--no-trim-uncited`；S11 写盘失败指引；内核 **1.0.11**（renderer `508d57f6…`）。包 SHA-256 `6b4b57c08b0e467ffcbc2eea2bfade8b720692569dd7bc1898f37c48f1ce5576`。
- `README.md` 资产映射表 tax-assistant 版本更新为 1.1.1；`skills/tax-assistant/README.md`、`CHANGELOG.md` 同步更新。

本仓记录深知 MaaS 公开接口文档与示例的对外可见变化。接口契约以 [docs/apis/all.md](docs/apis/all.md) 与线上文档站为准，接口增减先更新该目录。

## 2026-12-30 法律助手 1.1.1 GitHub Public 版同步

- `skills/legal-assistant/` 1.1.0 → **1.1.1**：**C9** 仅 OAuth 授权登录开通（移除 `register_key.mjs` 与手机号验证码/MCP 注册入口，旧 API Key 仅兼容读取）；**S11** OAuth 写盘失败中文重试指引（不打印 token）；**OAuth 方案二** 首次实际检索自动授权（`bootstrap.py --auto-login --json`，统一 `onboarding` 短授权卡、同回合授权/复检、冷却/`--retry`、能力咨询只出卡）；移除 `oauth.py token` 子命令；**内核 1.0.11**（DW-0596/0603 收编）；1.1.1 复核整改与回归 601 项通过。
- `README.md` 资产映射表 legal-assistant 版本更新为 1.1.1；`skills/legal-assistant/README.md`、`CHANGELOG.md` 同步更新。

## 2026-12-30 可信搜索 1.9.1 GitHub Public 版同步

- `skills/trusted-search/` 1.9.0 → **1.9.1**：**OAuth 交互方案二**（首次实际检索先展示短授权卡，并在同一回合通过 `scripts/bootstrap.py --auto-login --json` 自动拉起 OAuth、完成复检；能力咨询只展示授权卡、不自动弹浏览器；取消/超时/失败不阻断）；**C9 仅 OAuth 注册**（移除 `register_key.mjs` 与手机号/短信验证码/领题/MCP 取 Key 回退；既有 API Key 继续可用，不生成新 Key；`oauth.py` 删除 `token` 子命令）；**内核 1.0.11**（引用原文依据定位、扫描件/附件回看与限定徽标）；DW-0583 登录态刷新误判、DW-0604 交付落点、DW-0607 版本自检、DW-0624 授权超时提示、DW-0625 调用说明等修复。
- `README.md` 资产映射表 trusted-search 版本更新为 1.9.1；`skills/trusted-search/README.md`、`CHANGELOG.md` 同步更新。

## 2026-12-25 税务助手 1.1.0 GitHub Public 版同步

- `skills/tax-assistant/` 1.0.13 → **1.1.0**：报告内核 **1.0.10 rev4（方案 A）**（引用弹窗：正文引用处完整句 → 原文依据 → 上下文折叠 → 同角标多引用折叠，无 mark）；OAuth 正式接入（PKCE + 动态 loopback、`--auth-mode auto|oauth|api-key`、`oauth.json` 0600、老 API Key 回退不删）；OAuth 话术对齐 trusted 1.9.0（统一「深知可信知识服务」、口语 4 段/两步确认/删末句/新积分口径+注销披露）；input-capture 补齐（version/conversationId 自动、专用 Key 顺序、去 gateway_key、OAuth-only skipped_no_capture_key）；policy-filter/versions/content ret 0/1 兼容；12366 外部网页标题/正文清洗、咨询答复仅参考不可作正文依据；merge 外部不同 URL 不近似误并。
- `README.md` 资产映射表 tax-assistant 版本更新为 1.1.0；`skills/tax-assistant/README.md`、`CHANGELOG.md` 同步更新。

## 2026-12-25 可信PPT 1.8.0 GitHub Public 版同步

- `skills/ppt-assistant/` 1.7.7 → **1.8.0**：**OAuth 授权登录**（新用户默认；PKCE S256 + 动态 loopback；`trusted_search.py --auth-mode auto|oauth|api-key`；`oauth.json` 0600；老 API Key 回退不删）；**OAuth 话术对齐 trusted 1.9.0**（统一称「深知可信知识服务」、口语化、新积分口径、删退路末句、两步确认）；**input-capture 补齐**（`version` + `conversationId` 自动；key 顺序 + 不读 gateway_key；OAuth-only → `skipped_no_capture_key`）；**内核 1.0.10 rev4**（方案 A 引用弹窗，`render_trace_html.py` `dc899b1b…`，5/5 一致）。
- `README.md` 资产映射表 ppt-assistant 版本更新为 1.8.0；`skills/ppt-assistant/README.md`、`CHANGELOG.md` 同步更新。

## 2026-12-24 可信搜索 1.9.0 GitHub Public 版同步

- `skills/trusted-search/` 1.8.13 → **1.9.0**：内核 **1.0.10 rev4（方案 A）**（引用弹窗：正文引用处完整句 → 原文依据 → 上下文折叠 → 同角标多引用折叠，无 mark）；OAuth 正式接入 + 两步确认（先说明→等确认→下一轮 login）；OAuth 引导统一「深知可信知识服务」5 段口语；input-capture OAuth 401 修复（去 gateway_key、OAuth-only skipped、补 version+conversationId）；性能工具 `--timing` / search_batch / search_and_check / finalize_report。
- `README.md` 资产映射表 trusted-search 版本更新为 1.9.0；`skills/trusted-search/README.md`、`CHANGELOG.md` 同步更新。

## 2026-12-23 深知可信工作台 MCP 配套 Skill 1.7.0 GitHub Public 版同步

- `skills/mcp/` 1.5.8 → **1.7.0**：内核 1.0.9（1.0.7 匹配等级移除/指纹、1.0.8 S9 输出路径、1.0.9 自检证据越界 exit 13）；`chart_embed.py` 许可 fork 1.0.9 重放；来源只认发布或实施机构；GitHub 渠道身份（attribution.channel=github）。
- `README.md` 资产映射表 `skills/mcp` 版本更新为 1.7.0。
- `mcp/dknowc-workbench/README.md` 服务版本 1.10.1 为当前 serverInfo（未变），本次不改。

## 2026-12-23 可信PPT 1.7.7 GitHub Public 版同步

- `skills/ppt-assistant/` 1.7.6 → **1.7.7**：渲染内核 1.0.9 rev2（自检证据集合外 `[n]` 拦截）、S9 输出路径收敛（`--output` 不得写到 run 目录之外）、渠道内容统一 + skills-sh→github；WorkBuddy 瘦身版（解压 3,091,588 B 达标）。
- `README.md` 资产映射表 ppt-assistant 版本更新为 1.7.7；`skills/ppt-assistant/README.md`、`CHANGELOG.md` 同步更新。

## 2026-12-23 可信搜索 1.8.13 GitHub Public 版同步

- `skills/trusted-search/` 1.8.11 → **1.8.13**：内核 1.0.9 rev2（自检证据编号越界）、修合并器丢长稿（段内超集判定加“像标题”前置条件）、渠道内容统一 + skills-sh→github。
- `README.md` 资产映射表 trusted-search 版本更新为 1.8.13；`skills/trusted-search/README.md`、`CHANGELOG.md` 同步更新。

## 2026-12-23 税务助手 1.0.13 GitHub Public 版同步

- `skills/tax-assistant/` 1.0.12 → **1.0.13**：内核 1.0.9 rev2、隐私硬拦截、自检证据编号越界拦截、年终奖 bonus、部委前缀/validity 补查、merge 长段保留。
- `README.md` 资产映射表 tax-assistant 版本更新为 1.0.13；`skills/tax-assistant/README.md`、`CHANGELOG.md` 同步更新。

## 2026-12-23 公文写作 3.9.22 GitHub Public 版同步

- `skills/official-doc-writer/` 3.9.20 → **3.9.22**：修 format_check 缺 python-docx 静默假通过（→ `[DEP-FAIL]` + exit 3）；内核 1.0.9（DW-0489 收编：集合外 `[n]` 证据 → exit 13）。
- 渠道硬要求保持：name `dknowc-official-doc-writer`、slug 同上、description 394 字。
- `README.md` 资产映射表 official-doc-writer 版本更新为 3.9.22。

## 2026-12-19 公文写作 3.9.20 GitHub Public 版同步

- `skills/official-doc-writer/` 3.9.19 → **3.9.20**：内核 1.0.8（S9 输出路径收敛）、安装引导修复（升级提示/跳过口径、S1 不可跳过、displayName）、SkillHub 安全审核整改（原文上报告知+可关闭、修承诺矛盾、去 ~/.zshrc 回退）、渠道统一标准（name/description/slug 全渠道一致）。
- `skills/official-doc-writer/scripts/register.mjs` 的 `DEFAULT_CHANNEL` 由 maas 渠道码改为 **github 渠道码 `8C8D411C-6A46-4E99-887D-87D9A1329930`**（张子玄确认，与 github 渠道包一致）；`attribution.channel=github`。
- `README.md` 资产映射表 official-doc-writer 版本更新为 3.9.20；`skills/official-doc-writer/README.md`、`CHANGELOG.md` 同步更新。

## 2026-12-19 税务助手 1.0.12 GitHub Public 版同步

- `skills/tax-assistant/` 1.0.11 → **1.0.12**：内核 1.0.8（S9 输出路径收敛）、政策时效性（validityFilter 双轨 / 版本状态 / 答案四件套）、R-6 同文号去重、证据身份硬化、CH-07 注册引导披露、displayName、DW-0462、S3 人名清理、渠道内容统一。
- `skills/tax-assistant/scripts/register_key.mjs` 的 `DEFAULT_CHANNEL` 按 **github 渠道码**改 `8C8D411C-6A46-4E99-887D-87D9A1329930`（张子玄确认）；`attribution.channel=github`。
- `README.md` 资产映射表 tax-assistant 版本更新为 1.0.12；`skills/tax-assistant/README.md`、`CHANGELOG.md` 同步更新。

## 2026-12-17 能力形态批量灌入完成

- `skills/` 8 个全部灌入：official-doc-writer 3.9.19 / trusted-search 1.8.11 / ppt-assistant 1.7.6 / legal-assistant 1.0.11 / tax-assistant 1.0.11 / life-events-guide 1.0.1 / office-assistant-skill 1.6.7 / mcp 1.5.8。
- `agents/office-assistant/`（1.2.12）、`mcp/dknowc-workbench/`（1.10.1）、`dsh-plugins/dsh/`（2.4.2）灌入。
- 每个 Skill / Agent / MCP / DSH 目录的 README 统一改为产品向模板（一句话 / 能做什么 / 交付物 / 怎么用 / 适用边界 / 技术细节）。
- `attribution.json` 的 `channel` 统一为 `github`；渠道注册码保持原值不变。
- 各 Skill 目录补充 MIT `LICENSE`；剔除 tests、内部 CHANGE_log、official-docs、public/<渠道> 副本与缓存文件。

## 2026-12-17 增补能力形态目录

- 新增 `skills/`：8 个 Agent Skill 目录（目录名 = 去 `dknowc-` 前缀的 slug）；先提交完整样例 `skills/official-doc-writer/`（深知公文写作 3.9.19），其余 7 个为骨架。
- 新增 `agents/office-assistant/`、`mcp/dknowc-workbench/`、`dsh-plugins/dsh/` 骨架（下一批灌入）。
- README 新增「能力形态：Skill / Agent / MCP / DSH 插件」与资产映射表。
- 新增目录的 `.gitignore` 覆盖 `__pycache__/`、`.DS_Store`、`_backup*/`、`public/` 等。

## 2026-12-17 首次发布

- 镜像 MaaS 公开接口文档：**27 个接口（7 组）+ `all.md` 总目录**。
- 收录鉴权说明 `docs/auth/apikey.md`（含本机 Key 检查/保存脚本 `maas-key.mjs`、短信注册脚本 `register_key.mjs`）。
- 收录 MCP 接入文档 `docs/mcp/dknowc-workbench.md`：端点、传输、9 个工具与授权边界。
- 新增 5 个可直接运行的 curl 示例（可信搜索 / 反思搜索 / 规范性文件筛选 / 原子搜索 / 政务事项检索）。
- 采用 MIT License。
