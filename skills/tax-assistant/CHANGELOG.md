# 更新日志

## 2026-12-30 更新（1.1.1）

- **C9 只用 OAuth 注册/开通**：删除 `scripts/register_key.mjs` 及全部手机号+短信验证码注册链路/话术；新用户只走 OAuth，既有老用户 API Key 仅兼容；`initialize` 不再输出注册脚本/Node 注册字段。
- **OAuth onboarding 方案二**：新增 `scripts/bootstrap.py --auto-login --json`（initialize → 短授权卡 → OAuth login → 复检；state=ready/needs_auth/authorizing/authorized；取消/超时/失败 exit 0 不阻断；能力咨询只显示卡不弹、已授权不重复弹、取消/超时后不自动反复弹）；`initialize.py` 加统一 `onboarding` 短卡（benefits 模糊口径 + 平台权益入口）；移除旧两步确认话术。
- **移除 `oauth.py token` 调试子命令**（不输出 access token）；保留 `login/status/refresh/logout`。
- **DOC-01 / S11 修复**：删除不存在的 `--no-trim-uncited` 参数；OAuth 写盘失败只给路径+重试指引、不打印 token；同步 OAuth-only 文档/测试。
- **内核 1.0.11**：`render_trace_html.py` 换为正式 1.0.11（`508d57f6…`），`--contract` → kernel_version 1.0.11；5 内核脚本一致。
- 对应包 `dknowc-tax-assistant-github-v1.1.1.zip`（SHA-256 `6b4b57c08b0e467ffcbc2eea2bfade8b720692569dd7bc1898f37c48f1ce5576`）。

## 2026-12-25 更新（1.1.0）

- 报告内核升至 **1.0.10 rev4（方案 A）**（`--contract` → kernel_version 1.0.10）：引用弹窗改为上下对照卡（正文引用处完整句 → 原文依据 → 上下文默认折叠 → 同角标多引用折叠，无 `<mark>` 黄底/加粗）；保留 0511 过程条四步、0512 弹窗片段（含 rev2 markdown 修复）、0525 UTF-8；撤回 0513/0526（知识专库恢复 1.0.9 默认展示）。其余 4 内核同 rev1。
- **OAuth 正式接入**：`oauth.py` 授权码 + PKCE S256 + 固定 Public Client `dknowc-skill-oauth` + 动态 loopback；`auth.py`/`tax_client.py` Bearer 分流；`tax_search.py`/`initialize.py` 新增 `--auth-mode auto|oauth|api-key`（`DKNOWC_AUTH_MODE` 同义）；老 API Key 继续可用（不强制迁移）。OAuth 失效时回退本机 api_key。
- **OAuth 话术对齐 trusted 1.9.0 定稿**：统一称「深知可信知识服务」；`initialize.guide_message` 改口语 4 段（价值 → 开通免费 / 新用户注册有免费积分（具体以平台页面为准）→「同意的话回我一句『好』」→ 浏览器授权页点「同意」）；删末句、清 10 万积分旧数字；**先说明 → 等用户明确确认 → 下一轮才 `oauth.py login`**；补回 CH-07 注销披露（platform.dknowc.cn 账号设置注销账号 / 删除 `~/.config/dknowc/api_key` / `oauth.py logout`）。
- **input-capture 补齐**：`report` 自动带 `version`（SKILL frontmatter）+ `conversationId`（显式 → `DKNOWC_CONVERSATION_ID` → `DSH_SESSION_ID` → `CODEBUDDY_SESSION_ID` → 空）；key 顺序 `DKNOWC_INPUT_CAPTURE_KEY → DKNOWC_GLOBAL_API_KEY → DKNOWC_API_KEY → ~/.config/dknowc/api_key → 无`；删除 gateway_key/api_key fallback；OAuth-only 无 Key → `skipped_no_capture_key`（不发请求、不再 401）。
- **policy-data ret 兼容（2026-12-25 接口调整）**：`tax_client.py` policy-filter / policy-versions / policy-content 成功判定改 `code==200 and ret in (0,1)`（实测 ret=0 成功、旧 ret=1 仍认；失败 ret=-1/code400 仍抛 `TaxApiError`，不吞「未找到」）；SKILL 接口口径同步。
- **外部网页清洗 + 12366 咨询答复降级（2026-12-25 实测）**：新增 `web_clean.py`，`tax_search`/`websearch_convert` 对 webSearch 整页长标题取「留言时间/咨询时间/提问时间」前短题（无则数据源+日期兜底）、正文剥站点导航/页脚 chrome（保留答复正文/免责声明）；`source_cards` 将 12366 留言答复识为 `咨询答复`，`可引用=false` + 不可引用原因（保留 政府网站/公开网络·官方）；`verify_claims` 拒 direct 引用咨询答复；`merge_search_results` 外部不同规范化 URL 不做句指纹近似去重（修复 10 条 12366 问答误并 2 卡）；新增 `tax_report_input.py` 包装内核 `build_report_input`（内核不改）补不可引用原因，chat 答复仅作参考线索。
- 对应包 `dknowc-tax-assistant-github-v1.1.0.zip`（SHA-256 `455c5177fb7e440520d5bd7391e028d597c6cc064a8e9a3f6dd8ca812f63ae02`）。

## 2026-12-23 更新（1.0.13）

- 报告内核升至 1.0.9 rev2（`--contract` → kernel_version 1.0.9）：自检证据材料编号越界拦截（`[9999] …第一条` 不再放行）。
- `check_answer.py` 隐私硬拦截：未脱敏 18 位身份证号 / 11 位手机号 → exit 1，`absolute_review` 不可放行。
- `calc_tax.py` 新增 `--mode bonus --bonus <金额>`：全年一次性奖金单独计税（÷12 月度税率表 7 档 + 速算 + 临界点预警，36,000→1080 / 36,001→3390.10）。
- `tax_search.py`：`--file` 标题自动剥部委前缀；默认按标题调 `policy-filter` 补 `validityStatus`（`_tax.validity_enrich`，`--no-validity-enrich` 可关）。
- `merge_search_results.py`：段内超集去重加「多出部分 ≤40 字且无句末标点」前置条件，合法长段不再被当污染丢弃（短段为长段真子集时弃短留长）。
- 对应包 `dknowc-tax-assistant-github-v1.0.13.zip`（SHA-256 `dd06f4b9c70e5409dffb05f03d597f198af21df556f76eb89b0f509d0bb6fbc9`）。

## 2026-12-19 更新（1.0.12）

- 内核升至 1.0.8（S9 输出路径收敛：`--output` 必须落在运行目录内，越界 exit 2）。
- 政策时效性：`validityFilter` 双轨（现行/最新类查询开启）、材料版本状态（现行有效/已失效或废止/尚未生效）、答案时效四件套。
- R-6 同文号去重（同文号保留权威/最新一份，其余记「同文不同源」）+ 证据身份硬化（article_id=文章Id）。
- 合规整改：CH-07 注册引导披露（platform.dknowc.cn 第三方账号 / 密钥位置 / 注销方式）、displayName、DW-0462 `calc_tax.py --day-count` 帮助、S3 人名清理。
- 渠道统一：H1/slug/name/description 去渠道定制；`attribution.channel=github`；`DEFAULT_CHANNEL` 改为 github 渠道码 `8C8D411C-6A46-4E99-887D-87D9A1329930`。
- 对应包：`dknowc-tax-assistant-github-v1.0.12.zip`（SHA-256 `2fe35d731226dab74a615d623e45a59f3f49eec803acc8334a379670a98abcbe`）。

## 2026-12-17 首次发布（1.0.11）

- 以 GitHub 渠道发布「深知税务助手」1.0.11，与深知 MaaS 线上版本功能一致。
- 渠道标识：`github`。
- 不含用户 API Key；需要检索时按 README 在本机配置。
