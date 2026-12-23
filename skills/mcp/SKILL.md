---
name: dknowc-mcp
version: "1.7.0"
description: 深知可信工作台配套技能（GitHub 版）：可信搜索与深度搜索（法律政策标准检索）、公文写作大纲到成稿。检索与写作统一交付单文件三页产出物（正文 / 溯源核验报告 / 知识专库），法定公文另按国标排版交付 Word。用户咨询政策办事条件、查询法规标准原文、多地区政策对比、检索要求有据可查，或要写方案/报告/总结/通知等正式材料并需要权威依据时使用。每条结论可点击材料原文核验，检索结果全程原样落盘。
---

# 深知可信工作台 · GitHub Public 版配套 Skill（v1.7.0）

> **1.6.0 核心变更（2026-12-10，相较 1.5.8）**：①**报告内核升级到「溯源核验报告生成器」1.0.6**——报告生成改为「通用 JSON + 统一入口」两段式：`build_report_input.py` 先把检索/merge 产物转成通用 JSON（`materials` + `answer` + `selfCheck`），`render_trace_html.py` 只认通用 JSON；②**两轨验收**——结构核验（脚本轨）∧ AI 验收（Agent 轨，五项自检须带可回查证据），任一不过即不产出 HTML；③报告品牌/通道/自检标签由 `config/trace_report.config.json` 配置，渲染代码不 fork；④报告产物改落**会话工作区运行目录**（`--run` / `DKNOWC_RUN_DIR`），不再写 skill 安装目录；`deliver_outputs.py` 同步改 `--run` 口径；⑤**来源只认发文机构**——`merge_search_results.py` 只保留「发布或实施机构」（接口实际键名），不再接受「数据源」；`render_trace_doc.py`、`adapt_mcp_result.py` 同步；缺机构如实标「未标注机构」；⑥内核 1.0.6 两条用户可见修复：段落级「匹配等级」徽标（S/I/P/R，识别不了不渲染、不参与判定）、报告头徽标补「N 项待复核」；⑦新增发布闸门 `scripts/check_release.py`（零凭据 + 内部台账编号 + SKILL.md frontmatter/YAML 两条红线）与本文件「初始化」节的契约 v2（MCP 适配）。
> **1.7.0 核心变更（2026-12-23，相较上一版：GitHub 1.5.8）**：①**报告内核 1.0.6 → 1.0.9**：1.0.7 移除段落级「匹配等级」徽标并修引用编号/声明数/证据指纹，1.0.8 输出路径必须落允许根（S9），1.0.9 自检证据带集合外 `[n]` 且无一命中 → exit 13（`unknown_material_id`）；②`chart_embed.py` 许可增强 fork 在 1.0.9 上重放（FORK-20261210-01，仍为唯一内核 fork）；③统一来源口径：补齐百度已上线的「来源只认发布或实施机构」，不再接受「数据源」；④版本 1.7.0（三渠道统一）。
> 1.5.6 核心变更（相较 1.5.4）：①检索请求统一走宿主连接器——可信检索 `format="file"` 主流程（大结果零上下文，raw 回退），本 Skill 不获取、暂存或保存任何业务密钥；②MCP 服务端已下线 `credible_chat`（4 工具），快问快答并入检索直答链。

深知可信工作台 MCP 连接器的配套技能，两条链路、一种交付形态：

- **检索直答链**：咨询 / 查询 / 对比 / 核验类问题 → 检索 → 带角标答案 → 产出物；
- **公文写作链**：写正式材料（方案 / 报告 / 总结 / 公文…）→ 大纲 → 检索 → 素材清单 → 正文 → 产出物（法定公文另加 Word）。

交付形态统一为**单文件三页产出物 HTML**：**正文页**（去索引的干净正文）＋ **溯源核验报告页**（AI 自验收 + 逐条依据）＋ **知识专库页**（全部召回材料，含未引用）。

## ⚠️ 交付契约（最高优先级，渲染脚本保证、此处立规矩）

1. **交付物是一个文件、三页内容**：正文页零角标（干净正式、可直接外发），溯源核验报告页承载全部角标与核验单，知识专库页按检索分组展示全部召回材料（哪条用了、哪条没用，一目了然）。
2. **命名《标题.html》**：由渲染器按问题 / 标题自动生成（无任务后缀、无时间戳），同题重跑自动 `_v2` 另存；不手工改名。
3. **顶栏导出 ▾ 菜单**内置（Markdown / PDF），无需另出干净版文件；`--clean-md-output` 参数已删除，**不得再传**，clean.md 不再产出。
4. **答案文件（--answer-file / 正文文件）的章节标题必须是 Markdown 标题行**（`#`/`##`），否则三页视图无法正确分章。

## ⚠️ 首屏纪律（硬约束，脚本会校验）

1. **检索结果不经模型上下文转写（file 主流程）**：可信检索调 MCP `trusted_search` **必须传 `format="file"`**——工具只返回一个几百字节的 file 对象（含下载地址、sha256、文章数），**立即用宿主文件写入工具落盘**为 `<skill目录>/official-docs/search-results/fileobj_<任务>_<序号>.json`，再由 `download_result_file.py` 免凭据下载完整结果（三重校验后落盘 raw）。file 不可用时回退 `format=raw`：完整返回立即原样落盘 raw（不节选、不转写）。深度搜索（`deep_query` 无 file 档）与大纲等工具：返回后立即落盘 `raw_<任务>_deep.json` / `raw_<工具名>_<序号>.json`。严禁攒在上下文里事后凭记忆补写——下载校验、unwrap 信封门禁与 merge/render 的 raw 校验会拒绝假结果。
2. **检索发起节奏（首轮可并行，补搜必串行）**：检索方案里预先拆好的各路**可在同一轮并行发起**——脚本各自落盘、互不干扰；**补搜（缺口驱动）必须串行**：先看前路结果再定下一路 query，禁止不看结果连发补搜。无论并行还是串行，每路落盘后都要 `json.load` 校验一次，空结果/坏信封及时止损（连续 2 次未命中目标地域立即停该方向）。
3. **路数按任务需要设计**（见「检索通道分级」），不设固定路数；上限 8 路为失控兜底（merge 硬校验）。
4. **两阶段不混做**：落盘 raw → 合并 → 材料池扫描 → 写带角标正文/答案 → 渲染。每步脚本成功才进下一步，报错按报错信息重做该步，不得绕过。
5. **禁止以任何方式拆分／合并／删除／改写材料内容**（原始召回材料是溯源依据，不是可加工素材）。脚本门禁若不过，**停下如实上报**——严禁自写临时脚本、手工重建 merged、或"按主题拆段"等方式绕过；`快照链接/文号/发布日期可信度` 等字段必须**原样透传**，不得丢失。
6. **检索 query 纪律**：query 用业务语言描述要查什么，**不预写标准号、文件名、版本号、指标值等结论性内容**（未检索先出现答案等于预设结论，可信性即失；用户原话点名过的除外）；每路 query 聚焦一个层级、一个目的或一种材料类型。**无需为检索单独征求确认，直接执行**（用户主动要求先看检索方案时，再列出路数与每路方向）。
7. **命令防呆**：命令模板原样替换 `<占位符>` 执行；禁止自写临时 Python/inline 脚本替代。
8. **角标编号契约（两链不同，不得混用）**：
   - **检索直答链**：角标 `[n]` 的 n = 材料在**合并产物**（merged，每篇带 `编号` 字段）里的 1-based 序号——**边写边标、写着就定**，读 `编号` 字段，不按某一路内部清单的相对序号（会静默绑错材料）；禁止写完正文回头反查补标。
   - **公文写作链**：角标 `[n]` 的 n = 材料在**素材清单** `selected` 数组里的位置序号（清单第 1 篇就是 [1]）；装配与校验都按此对齐（见「公文写作链」步骤）。
9. **路径基准（最重要的一条，杜绝"产物找不到→误判未命中"）**：本 skill 全部脚本把命令行里的**相对路径一律解析为"相对 skill 安装目录"**（脚本内置 `SKILL_ROOT`，**与当前 cwd 无关**），产物固定落在 `<skill安装目录>/official-docs/` 内。因此：
   - **不要**在会话工作目录里创建 `official-docs`，**不要**去会话工作目录找产物——产物不在那里；
   - 每次执行后**以脚本 stdout 回显的产物绝对路径为准**（unwrap / merge 等会打印"…（位于 skill 工作区，绝对路径）：/…"），后续步骤一律沿用该绝对路径；
   - **读不到产物时，第一反应是核对路径基准**（是不是误用了会话工作目录的路径），**严禁据此断言"未命中/无结果/知识库未收录"**——脚本成功就会落盘，读不到只可能是路径基准错了；
   - 供参考：<skill安装目录> 即本 SKILL.md 所在目录，下文命令中的 `<skill目录>` 均指它。
10. **中间件命名必须带任务名（多会话并行防互删）**：skill 目录被多个会话共享，检索/转换等中间件一律命名 `raw_<任务>_…`（如 raw_洁净车间_1.json）；**清理只删本任务命名的文件，严禁目录级通配清理**（一个会话交付后清理，会删掉另一个并行会话正在用的中间件）。本任务的中间件读不到且确认路径无误时＝被并行会话清理误伤，**重跑该路检索即可恢复，禁止到用户电脑其他目录全盘搜索**。

## 通道分工（检索统一走宿主连接器，本地脚本只做落盘后处理）

| 能力 | 通道 | 说明 |
|---|---|---|
| 可信检索（含咨询直答 / 单对象 / 多侧面拆路） | **MCP** `trusted_search`（**必须 `format="file"`**；file 不可用回退 `raw`） | 经连接器调用只回几百字节 file 对象 → `download_result_file.py` 免凭据下载校验落盘 → `unwrap_mcp_raw.py --tool search` → merge / 渲染 |
| 深度搜索（多对象对比 / 聚合） | **MCP** `deep_query` | 经连接器调用 → 落盘 → `unwrap_mcp_raw.py --tool deep` → `deep_convert.py` → merge / 渲染 |
| 范文大纲 | **MCP** `doc_outline` | 公文写作流程用 |
| 本地 REST 直连检索 / 取 Key | **不使用** | 授权与检索请求一律经宿主连接器完成：本 Skill 不获取、暂存或保存任何业务密钥，不要求用户提供密钥/密码/验证码 |

**凭据与授权口径（平台要求）**：授权由宿主「深知可信工作台」连接器完成（平台 OAuth）。需要检索时先确认连接器已连接；未连接时引导用户通过宿主的连接入口授权。**不由本 Skill 获取、暂存或保存业务密钥**；检索结果的落盘、解包、合并、渲染由本地脚本完成，但检索请求一律走连接器。

**保真纪律（file 主流程）**：`format="file"` 下大结果不过模型上下文——模型只落盘几百字节 file 对象，完整结果由 `download_result_file.py` 凭短期 token 免凭据下载并过 **sha256 / 字节数 / 文章数** 三重校验（token 只认请求头、10 分钟有效。403/410 = 票据无效或过期：**先按原 download_url + download_headers 重试下载一次**；文件与票据分别到期，MCP 未提供独立续票接口——必须重新调用工具获取新 file 对象时，属于**重新执行检索、可能再次计费**，须先向用户说明再执行，不得悄悄重放；下载层面的网络重试不计费）。回退 `raw` 时：完整返回立即原样落盘，`unwrap_mcp_raw.py` 零改写解包，表格 HTML / 快照 / 文号 / 发文机构等字段逐字节透传，假结果被门禁拒绝。落盘后 `json.load` 校验一次再进后续步骤。

> 服务端依赖：file 主流程需线上 MCP 服务端支持 `format=file`（已上线）；不可用时按上文 raw 回退。

> **1.5.5/1.5.6 变更**：MCP 服务端已下线 `credible_chat`。原"快问快答"场景并入检索直答链——检索链已足够快，不再需要独立的秒级直答通道。

## 初始化（每次任务第一步：环境与连接器检查）

> **路径约定**：下文 `<skill目录>` = 本 SKILL.md 所在目录（skill 安装目录）。**命令请按示例原样带上 `<skill目录>/` 前缀执行**（脚本对相对路径按"相对 `<skill目录>`"解析，但显式绝对路径最防呆）。

```bash
python3 "<skill目录>/scripts/initialize.py"
```

- `ready=true`（Python 与依赖就绪）→ 继续；`ready=false` 按报错处理依赖后再继续；
- 需要检索的任务，先确认宿主的「深知可信工作台」连接器**已完成连接**：
  - **已连接**：直接按「检索调用口径」经连接器检索。**不要求用户提供密钥、密码或验证码，也不由本 Skill 获取、暂存或保存任何业务密钥**；
  - **未连接**：引导用户通过宿主的连接入口完成「深知可信工作台」授权（平台 OAuth）后再继续；不引导外部注册，不接收用户手输的任何凭据。
- 不需要检索的写作任务（简单通知、改写润色、只生成 Word、仅基于用户材料）无需连接器即可正常继续。

> **initialize 契约 v2（MCP 适配，2026-12-10）**：本 Skill **不接触任何业务密钥**（授权由宿主连接器完成），因此 13 键契约中的 `api_key_configured` / `api_key_source` / `api_key_env` / `api_key_hint` / `search_ready` / `search_blocking_issues` / `search_note` / `guide_message` / `maas_platform_url` **九键不适用**——硬套会误导模型向用户索要密钥，违背本 Skill「零凭据」红线。适用部分已实现：`ready` / `blocking_issues` / `python_executable` / `python_docx` / `connector_hint` / `gate_pass`，并遵循：**G-0** 成功执行（exit 0）即向 stderr 打 `[GATE-PASS] initialize: 执行完成`（stdout 保持纯 JSON，标记只表示脚本执行完成、就绪看 JSON）；**G-1** 未知参数/位置参数 → stderr 报错 + exit 2、不输出 JSON；**G-2** 连接器就绪度只作提示（`connector_hint`），不进 `blocking_issues`、不影响 `ready`。

## 检索调用口径（经宿主连接器）

**trusted_search（可信检索，逐路调用）**：调用 MCP `trusted_search`（参数口径见下；**`format` 必须传 `file`**——工具只返回几百字节 file 对象，大结果不过上下文）。返回后**立即落盘 file 对象 → 免凭据下载 → 解包**：

```bash
# ① 调用 MCP trusted_search（query / service_area / search_type / segment_count / format="file" …）
#    → 立即落盘 file 对象（几百字节）：<skill目录>/official-docs/search-results/fileobj_<任务>_1.json
# ② 免凭据下载完整结果（sha256/字节/文章数三重校验；502/网络失败自动重试下载；票据过期重试仍失败则须重新调用工具取新 file 对象——可能重新计费，先告知用户）：
python3 "<skill目录>/scripts/download_result_file.py" "<skill目录>/official-docs/search-results/fileobj_<任务>_1.json" \
    -o "<skill目录>/official-docs/search-results/raw_<任务>_1.json"
# ③ 解包（零改写透传）：
python3 "<skill目录>/scripts/unwrap_mcp_raw.py" "<skill目录>/official-docs/search-results/raw_<任务>_1.json" \
    -o "<skill目录>/official-docs/search-results/norm_<任务>_1.json" --tool search
# 回退（file 不可用时）：① 改传 format="raw"，完整返回立即原样落盘 raw_<任务>_1.json，直接跳 ③
```

- `search_type`：必填文件类型，**单值**——政策/法规/标准依据用 `policy`（默认），数据与案例路用 `govSite`；需要不同来源时**分开调用各自落盘，不要混传**（混传直接报错；`affair/qa/private` 当前库内无数据，不用）；
- `segment_count`：每篇最多返回段落数，默认 4——多带表格、条款等结构化段落时按需调大（如 8）；
- `service_area` **必须显式传**（单地域，国家层面传 中国；query 文本里的地域词不生效）。连续 2 次返回未命中目标地域（返回国家层面材料或空结果）立即停止该方向，不得第三次重试；
- `eff_time`：仅当用户问题明确对应办理/生效时间时传，**只传一个值**（`YYYY年` / `YYYY年MM月` / `YYYY年MM月DD日`），不传范围；
- 动态渠道与时效控制：`trusted_search` **不支持** `search_channel` / `filter_para` 参数——联网补充检索与精细召回控制请改用 `atomic_search`（见「扩展工具」）；`atomic_search` 的 `validity_filter` 控制时效过滤，**不能**用作弱相关段落过滤；
- `material_length`：默认 18000（服务端有下限校验，过小显式报错）；**范文召回**需要全文时按需调大（仍传 `format="file"`，见「范文召回」节）；
- V2 说明：文号在文章级「发文字号」字段（摘要行会直接展示，空值只写文件全称、不得从段落提取）；段落级「匹配等级」仅作检索参考，1.0.7 起报告不再渲染该徽标、不参与判定/排序（政策原文多为 P 级，机械按等级优先会偏向解读而非原文）；
- query 聚焦一个层级、一个目的或一种材料类型，不堆年份地域；落盘后 `json.load` 校验一次（并行发起时全部落盘后统一校验，异常路单独重试或补搜）。

**deep_query（深度搜索）**：调用 MCP `deep_query`（`query`=问题原文、`areas`=可选地域数组如 `["北京市","上海市"]`），返回后同样**立即落盘完整返回**，再解包 + 转换（深搜 v3 形态须先转成与可信搜索同构的通用形态，merge 只吃通用形态）：

```bash
python3 "<skill目录>/scripts/unwrap_mcp_raw.py" "<skill目录>/official-docs/search-results/raw_<任务>_deep.json" \
    -o "<skill目录>/official-docs/search-results/unwrapped_<任务>_deep.json" --tool deep
python3 "<skill目录>/scripts/deep_convert.py" "<skill目录>/official-docs/search-results/unwrapped_<任务>_deep.json" \
    -o "<skill目录>/official-docs/search-results/deep_converted_<任务>.json"
```

deep_convert 摊平子查询与公共文章、注入搜索分组与 `检索通道: 深知深度搜索`；字段（含段落内 `<table>`）原样透传。

**不传 `--area`**（服务端按 query 里的地域概念自动拆子查询分组返回；传多地域会额外分片、增加上游出错概率）。query 只做最小清洗（去"帮我查一下"类措辞），保留完整语义，不按素材类型拆路。**默认超时 600 秒**（深搜链路上限 10 分钟；不要因等待时间长提前判失败）。

## 扩展工具（服务端共 9 个工具）

服务端在原有 4 个工具（trusted_search / deep_query / doc_outline / create_api_key）基础上新增 5 个工具，按任务类型补充调用；原检索直答链与写作链主流程不变。

| 工具 | 何时使用 | 关键参数 |
|---|---|---|
| `policy_filter` | 按文号/地域/机关/日期/主题筛选政策清单与计数（"有哪些政策""某文号是什么文件""还有效吗"） | title、regions、document_numbers、issuing_authorities、日期区间、topic_tags、search_type（policy/govSite）、limit、format |
| `policy_document` | 拿到 encryptedFileId 后读单文件：元数据、历次版本、上下位关联、正文全文（服务端代理下载） | file_id、version_id（传入时替代 file_id 定位）、content（preview/file）、with_versions、with_relations |
| `gov_affair_search` | 按地域/层级/部门定位政务办事事项 | title、regions、levels、page、page_size、format |
| `gov_affair_detail` | 单事项办事指引：先取栏目菜单，再单取栏目详情（受理条件/材料/流程/收费/摘要附件） | ref（articleId）、include（metadata/sections/detail/summary）、section、format |
| `atomic_search` | 条款级精确召回（"某事项的具体条款"），政策级/条款级双粒度 | query、service_area、granularity（PROVISION/POLICY）、sort_mode、format |

**协作链**：
1. 政策档案链：`policy_filter` 筛出清单/文号定位 → `policy_document` 取元数据+版本+关联+正文（正文全量传 `content="file"` 走文件通道）。
2. 办事指引链：`gov_affair_search` 定位（articleId）→ `gov_affair_detail` 先取 sections 栏目菜单，再按栏目单取 detail。
3. 条款直达：`atomic_search` 条款级（granularity=PROVISION）；条款级无命中时按返回 usage_hint 换 POLICY 重查。

**大结果纪律不变**：新增工具 `format="file"` 的 file 对象与 trusted_search 同构（同样经 `download_result_file.py` 下载 + sha256/字节校验）；但**下载后的数据结构各不相同**——`policy_filter` 是政策清单（policies/policyCount）、`gov_affair_search/detail` 是事项结构（recommendationItems/栏目）、`policy_document` 是档案+正文（full_text）、`atomic_search` 才是检索结构（检索文章）。**`unwrap_mcp_raw.py` 只认检索链结构（检索文章/searches），不能套用**；新增工具的文件直接在脚本中按各自结构解析。`policy_document` 的正文全量档位由 `content="file"` 控制。返回结果仍需立即落盘，不得在上下文中转写。

## 检索通道分级（复杂度分级——确定通道的唯一依据）

**先数对象：这个问题里有几个对象／地域要放在一起比？**

| 情况 | 通道 |
|---|---|
| 只有 1 个对象/地域：单事项/单点事实/单政策解读/单地域枚举（"北京有哪些租房补贴"——"有哪些"是枚举不是体系梳理） | 连接器 `trusted_search`，**1 路**；需覆盖多个侧面/材料类型时按侧面拆路（2–6 路），各路只是关注方向不同 |
| ≥2 个对象/地域要对比、跨地域跨层级聚合、用户明确"深度搜索/全面/系统地/完整方案" | 连接器 `deep_query` **单路** |
| 拿不准 | **先走可信搜索**（快、省额度），证据不足再升级 deep 并向用户说明 |

- **路数按需**：以"覆盖用户问题的必要维度"为准——单点事实 1 路；多侧面体系梳理（如洁净车间涉及设计/施工/检测/运维多类标准）拆 3–6 路；上限 8 路仅为防失控。
- deep 结果含快照/段落标题/发布日期可信度但**缺独立文号字段**——政策依据型必用 `trusted_search` 补搜文号；数据/案例按缺口补。
- **补搜（缺口驱动、自主执行）**：答案关键事实（政策依据、核心数据、办理条件、时效）无直接支撑、"待核验"项出现时，把该项转成带精确限定（时间/地域/文件类型）的 query 补搜，目标原文级；边界内（同地域同体系）自动执行不逐次打断，以事实闭环为目标；越界（换地域/换通道）或补不到才停下向用户说明。
- **追问（ReAct）**：缺少地域、主体、时间、事项类型等会改变结论的关键变量时先问 3–6 个最关键问题；缺失只影响精度不影响方向时先搜索并标"初步判断"。
- **深度搜索邀约**：仅当走可信搜索通道且用户未要求深度时，回复末尾询问是否升级深度搜索（提示耗时数分钟）；已走 deep 的不再邀约。

## 任务路由（先判链路，再判交付开关）

**第一层·链路判定**：

| 用户要什么 | 链路 |
|---|---|
| 问政策/条件/标准/数据；查原文；多地对比；核验说法 | **检索直答链** |
| 写材料：方案/报告/总结/调研/汇报/公文（通知、函、请示…） | **公文写作链** |
| 既问又写（"查清楚后给我写个报告"） | 公文写作链（写作链内含检索） |

**第二层·交付两开关（公文写作链）**：

- **开关 A（Word）**：文种命中 **15 种法定公文** → 走 `format_document.py` 出 Word。判定：决议/决定/命令(令)/公报/公告/通告/意见/通知/通报/报告/请示/批复/议案/函/纪要；**复函/提醒函视同公文**；说明/申请/方案/总结等**不算**。完整判定表见 `reference/task_router.md`。
- **开关 B（三页产出物 HTML）**：任务**执行过搜索** → 必出。
- 两者**可同时成立**（如按通知文种检索后成稿：Word + 三页 HTML 都交付）；非公文且搜过 → 三页 HTML，交付后询问是否另出 Word。

## 链路一 · 检索直答执行链（命令依序执行）

```bash
# ⓪ 初始化：python3 "<skill目录>/scripts/initialize.py"（运行环境检查，见「初始化」节；无任何密钥检测）

# ① 每路检索：经宿主连接器调 MCP trusted_search（format=file）→ 立即落盘
#    fileobj_<任务>_N.json（几百字节）→ 下载校验 → 解包为 norm：
python3 "<skill目录>/scripts/download_result_file.py" "<skill目录>/official-docs/search-results/fileobj_<任务>_1.json" \
    -o "<skill目录>/official-docs/search-results/raw_<任务>_1.json"
python3 "<skill目录>/scripts/unwrap_mcp_raw.py" "<skill目录>/official-docs/search-results/raw_<任务>_1.json" \
    -o "<skill目录>/official-docs/search-results/norm_<任务>_1.json" --tool search
#    方案内各路可并行发起；补搜必须串行（后路 query 依赖前路发现）。
#    每路落盘后 json.load 校验一次（unwrap 门禁同时校验信封与检索文章存在）
#    深度：调 MCP deep_query → 落盘 raw_<任务>_deep.json → unwrap --tool deep → deep_convert

# ② 合并（多路才需要；上限 8 路；吃 ① 的 norm 解包产物（信封形态）；
#    仅"篇数塌缩"判异常拒绝）
python3 "<skill目录>/scripts/merge_search_results.py" --input "<skill目录>/official-docs/search-results/norm_<任务>_1.json" \
    --input "<skill目录>/official-docs/search-results/norm_<任务>_2.json" \
    --search-key "<路1分组标签>" --search-key "<路2分组标签>" \
    -o "<skill目录>/official-docs/search-results/merged_<任务>.json"
#    ⚠️ 合并后【材料池清单】必扫描（stdout 自动打印：机构/文号/标题+涉及金额）：
#    与用户情形相关、但问题字面未问到的主题纳入答案候选——已召回未消费与没查到同罪。
#    单路检索可跳过 merge，渲染时直接传该路 raw JSON。

# ③（复杂分析类可选）研究资料 <skill目录>/official-docs/input/research_notes_<任务>.md：
#    核心事实总表 + 数据口径表（见「研究资料」节）；写作链研究型文种则必做

# ④ 写最终答案 <skill目录>/official-docs/input/answer_<任务>.md（纪律见下节），
#    角标用合并产物每篇的"编号"字段；章节标题必须写成 Markdown 标题行

# ⑤ 自检五项存 <skill目录>/official-docs/input/selfcheck_<任务>.json（必做，见「自检」节）

# ⑥ 通用 JSON 转换（统一入口 build_report_input.py：merge 产物 → 通用 JSON。
#    接口/字段形态差异只在这一层消化，渲染内核不动；--question 传用户原话，
#    报告页首"原问题"行与后续命名都靠它，不得用成稿标题冒充）
python3 "<skill目录>/scripts/build_report_input.py" "<skill目录>/official-docs/search-results/merged_<任务>.json" \
    --adapter merged \
    --answer-file "<skill目录>/official-docs/input/answer_<任务>.md" \
    --self-check-file "<skill目录>/official-docs/input/selfcheck_<任务>.json" \
    --question "用户问题原文" \
    --run "<本次运行目录>" --output "input_<任务>.json"

# ⑦ 渲染（两轨验收：结构核验 ∧ AI 验收，任一不过 exit 1、不产出 HTML；
#    --run 必须是会话工作区目录（如 ./outputs/run_<任务>），不得指向 skill 安装目录；
#    --output 传简短标题名（8-20 字，重跑同名覆盖）；有研究资料传 --research-notes-file；
#    判定要画图则整理 viz_data_<任务>.json 并传 --charts-json——图表并入本报告，仍只交付 1 个 HTML）
python3 "<skill目录>/scripts/render_trace_html.py" "<本次运行目录>/input_<任务>.json" \
    --run "<本次运行目录>" --output "《标题》.html" \
    --config "<skill目录>/config/trace_report.config.json" \
    --research-notes-file "<skill目录>/official-docs/input/research_notes_<任务>.md" \
    --charts-json "<skill目录>/official-docs/search-results/viz_data_<任务>.json"
# 产物落 <本次运行目录>/《标题.html》（三页产出物）
```

**reportData 口径（两轨验收）**：报告合格 = 结构核验（脚本轨：角标绑回来源、正文依据有可展开摘录、自检格式合法且"通过"带可回查证据）∧ AI 验收（Agent 轨：五项自检 `verdict/basis/evidence`，证据须含 `[n]`/`第X条`/文号/日期等可回查要素）。声明"通过"但无可回查证据 = 结构违约，同样拦在交付前。**发现问题修输入后重跑，不把不合格报告交给用户。**

检索通道标注自动完成：可信检索各路经 unwrap 解包后每篇带 `检索通道: 深知可信搜索`、深搜经 deep_convert 带 `深知深度搜索`，merge 保留并拼接——知识专库分组与来源行据此拆分，无需手工维护。

## 链路二 · 公文写作执行链（检索 → 素材清单 → 研究资料 → 正文 → 校验 → 三页 → Word）

```bash
# ⓪ 初始化：python3 "<skill目录>/scripts/initialize.py"

# ① 范文大纲（MCP doc_outline）：传完整写作需求（保留文种/主题/地域/用途/重点，
#    不压缩成标题）；可用 → 展示"建议大纲+搜索方向"等用户确认；
#    不可用/超时 → 跳过，不自行编大纲；返回立即用 Write 落盘到
#    "<skill目录>/official-docs/search-results/raw_<任务>_doc_outline_1.json"（勿写会话工作目录）

# ② 按节检索：大纲各节 search_suggestions 与任务维度整理成检索路数（按「检索通道
#    分级」定路数与通道；query 纪律见首屏第 6 条），直接走链路一的 ①②
#    （raw → merge，产物 merged_<任务>.json），扫描材料池清单

# ③ 素材四分类 + 素材清单先行：
#    全部召回材料按 政策依据型/数据支撑型/参考案例型/表述参考型 分类，
#    拟引用的落盘素材清单 <skill目录>/official-docs/input/materials_<任务>.json
#    （顶层 {"task","doc_type","selected":[…]}——selected 必须挂顶层键；
#    selected 顺序即角标序号：第 1 篇=[1]，后续增删只能追加在尾部）
python3 "<skill目录>/scripts/build_trace_json.py" --sample   # 打印素材清单示例结构
#    展示素材清单（分类+篇目+拟支撑章节）等用户确认后才动笔

# ④ 研究资料（研究型/综合长篇文种必做，见「研究资料」节）：
#    初版 <skill目录>/official-docs/input/研究资料_<任务>.md（核心事实总表+数据口径表，
#    口径表缺口驱动补搜）→ 用户确认清单后定稿（角标与素材清单对齐）→ 动笔

# ⑤ 正文 <skill目录>/official-docs/input/draft_<任务>.md：基于研究资料定稿写作（纪律见
#    「公文写作规则」节），边写边标 [n]（n=素材清单位置序号）；
#    引用标准写全"标准号+名称"；禁止占位残留

# ⑥ 装配溯源 JSON（只装配不反查；materials 按角标号升序重排防错位）
python3 "<skill目录>/scripts/build_trace_json.py" "<skill目录>/official-docs/input/materials_<任务>.json" \
    "<skill目录>/official-docs/input/draft_<任务>.md" "<skill目录>/official-docs/search-results/merged_<任务>.json" \
    --title "<文章标题>" --question "<用户原话>" \
    -o "<skill目录>/official-docs/input/trace_<任务>.json"

# ⑦ 填写 self_check 五项（编辑 trace_<任务>.json 的 self_check，值写字符串
#    "通过：<说明>" / "未通过：<说明>"）：事实有据/结构完整/无占位残留/无AI味/格式合规

# ⑧ 强制校验（含研究资料 gate：研究型文种缺研究资料文件直接拦）；
#    ok=true 才继续，报错按 errors 修正后重跑本步
python3 "<skill目录>/scripts/check_materials.py" "<skill目录>/official-docs/input/trace_<任务>.json" \
    "<skill目录>/official-docs/search-results/merged_<任务>.json"

# ⑨ 渲染三页产出物（默认落"溯源核验报告"页；正文页双文头自动生成）
python3 "<skill目录>/scripts/source_note_html.py" "<skill目录>/official-docs/input/trace_<任务>.json" \
    -o "<skill目录>/official-docs/output/<标题>.html"

# ⑩ 开关 A 命中（15 法定公文）才做：Word（多行正文必须走文件，禁止 --text）
python3 "<skill目录>/scripts/format_document.py" "<skill目录>/official-docs/input/draft_<任务>.md"
# 产物落 <skill目录>/official-docs/output/docx/

# ⑪ 交付（见「交付」节）：三页 HTML [+ Word]
```

## 检索直答 · 答案纪律

- **结论性意见**：直接回答用户该怎么做/是什么，禁止只罗列材料清单。
- **角标挂载**（防形式绑定）：角标必须挂在**直接载有该条款原文**的材料上——以"点开角标看到的摘录能否印证这句话"为准；多材料综合的结论逐条拆开分别挂；找不到直接依据先补搜，仍无才降级标"待核验"或删除，不得将就挂载。
- **关键数字不得搪塞**：用户要的具体数字（金额/比例/期限/标准号）首轮只返回框架内容时，必须定向补搜（query 加"管理办法/实施细则/申报通知"或区县名）后回答；仍查不到才写"以最新细则为准"并附已查到的最接近口径与出处。
- **同指标口径冲突**：同一指标多个取值时按材料发布日期取最新官方口径，并如实反映（"自 X 年起调整为 Y"）；无法裁决才标注分歧请用户确认。
- **数字管辖域**：比例/标准/清单类数字写明适用统筹区/层级（"上海口径""国家目录"）；跨地域场景核对另一地对应口径分别表述。
- **同文条款完整性**：引用某文件数字后回看该文件在池中的段落，同文与用户情形相关的其他条款一并考察。
- **选材优先发文版**：同一政策有新闻稿版与发文版时优先发文版（带文号、带快照、权威门户）；所选材料无文号而 policyFiles 同文件变体带文号时换用变体；不确定同一文件不得猜挂文号（宁缺勿错）。
- **召回材料是"有出处的参考依据"**：接口返回的材料经知识库入库筛选，可作为带出处的依据使用，不得以"不是政策原文/来源不够权威"弃用；弱相关的正当处理是不展开、不作核心依据，池覆盖中如实可见。引用前按事实纪律核对来源、日期、效力（是否废止/被替代）、地域与适用范围；**非官方来源（联网补充检索）、材料冲突或尚未核实的事项，应如实说明**，不得包装成已确证结论。
- 不要自述检索路数/次数（报告头部统计自动生成，口径同源）。

## 公文写作规则（全任务强制）

- **事实纪律（fact_discipline）**：事实陈述章用克制规则（只写材料能支撑的，数字带角标）；建议/部署章用转化规则（把事实转化为动作）；详见 `reference/fact_discipline.md`。
- **篇幅锚点（研究型/综合长篇文种）**：正文 3500–5000 字、每章 ≥3 段、二级要点 ≥120 字、建议每条"依据（角标）＋动作＋抓手"≥100 字。写完对照检查，不足先回研究资料补料，不注水。
- **素材使用公式**：工作部署段落按"依据（角标）＋动作＋抓手"组织，详见 `reference/material_usage_guidance.md`。
- **格式**：中文全角引号（""''）；表格克制（数据密集才上表，表必有源）；文种结构对照 `reference/std_*`（34 个文种标准文件，如 `std_24_procurement`、`std_99_expressions`）。
- **可信度措辞**：经可信检索召回并写入正文的依据，默认按"有出处的参考依据"表述并挂角标，不逐条自贬式声明；但**非官方来源、材料冲突、适用范围不明或尚未核实的事项必须如实说明**（如"以上为联网补充来源，请以主管部门最新发布为准"）——这是事实披露，不是削弱可信度；核对工作（来源/日期/效力/地域）在引用前完成，不在正文反复出现"建议核对"字样。
- **不得聊天发货**：正式写作任务不得把正文初稿作为聊天消息发出，直接生成产物（三页产出物 HTML / Word）。
- **语言质检（可选辅助）**：`python3 "<skill目录>/scripts/prose_lint.py" "<skill目录>/official-docs/input/draft_<任务>.md" --format` 辅助确认无 AI 味，命中项结合上下文判断处理，不作机械清洗。
- **研究资料是正文深度的来源**：研究型文种禁止跳过研究资料直接写散文段（校验会拦）。

## 研究资料（两阶段，研究型/综合长篇文种）

适用文种：**调研报告/研究报告/政策研究/产业研究/工作总结/汇报材料**（check_materials 的 gate 按此拦截）。

- **初版（素材分类自检时）**：`official-docs/input/研究资料_<任务>.md`——核心事实总表（事实+出处+角标）＋数据口径表（指标/口径/时点/来源）；口径表的缺口就是补搜清单，驱动定向补搜到口径闭环。
- **定稿（用户确认素材清单后、动笔前）**：角标与素材清单对齐；正文基于定稿写作，正文里的每个数字都能在研究资料里找到行。
- 生成要点详见 `reference/research_notes.md`；直答链复杂分析题也建议做（渲染时传 `--research-notes-file`，AI 自验收过程条会体现整理规模）。

## 范文召回（可选，须用户同意）

写材料需要参考范文时：调 MCP `trusted_search`（**`format=file`，按需调大 `material_length` 取全文**）→ 落盘 file 对象 → `download_result_file.py` 下载 `raw_<任务>_full_<序号>.json` → `python3 "<skill目录>/scripts/unwrap_mcp_raw.py" … -o norm_<任务>_full_<序号>.json --tool search` 解包 → `python3 "<skill目录>/scripts/extract_reference.py" "<skill目录>/official-docs/search-results/norm_<任务>_full_<序号>.json" --list` 列候选 → `--title "<目标标题>" --task <任务>` 提取单篇到 `<skill目录>/official-docs/input/参考范文_<任务>.md`。**取全文前须经用户同意**；范文只作结构与表述参考，禁止照抄内容。

## 可视化（一体化：图表并入产出物，只交付 1 个 HTML）

**没有第二条图表交付路径**：不论用户明确要图还是自行判断要图，都走 `render_trace_html.py --charts-json` 同一条路（图表插进它展示的数据所在的那一章），**禁止手写 Python 拼 SVG/HTML、禁止手工把图插进报告**（手搓图 0 来源链接、无法回归验证）。

**何时画图（判据明确，不靠关键词猜）**：

- **路径 A｜用户明确要图 → 必须画**（图表/柱状图/折线图/饼图/可视化/画个图…，含交付后的追加需求）。可用图型只有三类：并列对比→柱状、趋势变化→折线、构成占比→环形/饼；用户点名不支持的图型（雷达/热力/流程/地图）用最接近的支持图型替代**并在回复中说明**，替代失真就改用文字+表格；**不做地图类**（无合规行政区划几何数据）。
- **路径 B｜用户没提图，自行判断 → 四条全满足才画**（任一不满足就不画，改文字+表格）：①可比结构（同组可量化指标落在 ≥2 对象/时点/构成项）；②数值可绑（每个数值已核验、能逐点绑定 `sources`）；③图示更优（趋势/对比/占比三类之一，图形确实比表格更易读）；④结论是数据性的（不是纯定性梳理、法规罗列、流程问答）。
- **"对比/梳理/分析/系统"是分析动作不是画图指令**——用户没出现图形词就不自动作图。判定结果如实记录在回复里；没画而用户本意要图，按路径 A 补画，不辩解。

**数据与呈现**：图表数据 JSON 写 `official-docs/search-results/viz_data_<任务>.json`（键：`metadata.title/section`——section 是章节锚点，建议每次都写，图插进该章正文之后；`items+metrics` 对象×指标→柱状；`trend` 折线；`compare` 分组柱；`share` 构成占比——同一张图系列必须同单位同口径）。**每个数据点必须携带 `sources`**（图内点击回原文靠它）；**禁止把模型估算或未核验数字画进图**。单份报告图表模块最多 2 个；核心数值初始静态直接可读（数值标签标在图上）。ECharts 由包内 `resources/echarts.custom.min.js` 内联（离线可开）；资源缺失或数据不足（<2 数据点/系列）整章不渲染、报告其余部分照常产出，不留空白图不阻断交付。

## 自检（两条链各五项，必做）

**检索直答链** `official-docs/input/selfcheck_<任务>.json`——**只允许五个键**（`fact_basis/binding/consistency/freshness/no_gap`），**每项写结构化对象**（两轨验收要求）：

```json
{
  "fact_basis": {"verdict": "pass", "basis": "逐条核对适用对象与条件条款", "evidence": ["[1] 人社部发〔2026〕12号：第三条认定条件", "[2] 实施指引：比例原文"]},
  "binding":   {"verdict": "pass", "basis": "抽查角标逐条回查对应材料", "evidence": ["[1]", "[2]"]},
  "consistency": {"verdict": "pass", "basis": "报告答案与回复答案一致", "evidence": ["[1]"]},
  "freshness": {"verdict": "pass", "basis": "材料为当年发布", "evidence": ["[1] 2026-03-01"]},
  "no_gap":    {"verdict": "pass", "basis": "无未核验断言", "evidence": ["[2]"]}
}
```

- `verdict`：`pass` / `fail` / `pending`——`fail` 否决报告；`pending` 只计待复核、不否决；
- `evidence` 必须含**可回查要素**（任一即可）：`[n]` 材料编号、`第X条`、`§`、`〔20xx〕X号` 文号、日期/年份、文件名、`GB` 标准号；
- 声明 `pass` 但证据是空话（无可回查要素）→ 按结构违约拦截并点名缺项——**裸写"通过"过不了门禁**；
- 旧字符串写法 `"通过：<说明>"` 兼容，但同样要有可回查要素。

1. **fact_basis 事实有据**：关键结论有材料支撑，逐条核对角标摘录能印证对应结论（含**同文条款完整性**——引用文件数字后确认同文相关条款无遗漏）；
2. **binding 角标绑定**：每个角标都能对应到来源文章；
3. **consistency 答案一致**：报告答案与回复答案一致；
4. **freshness 时效确认**：材料日期已核对；
5. **no_gap 无未核验断言**：不确定处已标"待核验"，且**每个"待核验"项都已先做过一轮定向补搜**（补到的进正文）；补搜后仍无依据的写明缺口性质与最接近口径，不得只写"建议自行咨询"。

**公文写作链** `trace_<任务>.json` 的 `self_check`——五项（`事实有据/结构完整/无占位残留/无AI味/格式合规`），值写字符串 `"通过：<说明>"` / `"未通过：<说明>"`（渲染层按"未记录"处理空值）。

自检发现未闭环项先补搜闭环，越界或补不到才停下与用户确认，不得带缺口直接生成报告。

## 交付（宿主工作区）

```bash
# 检索链报告在会话 run 目录内生成，交付源也只认该 run 目录（--run 必填；也可用环境变量 DKNOWC_RUN_DIR）
python3 "<skill目录>/scripts/deliver_outputs.py" --run "<本次运行目录>" "<本次运行目录>/<标题>.html" [Word路径...]
# ⚠️ 用 skill 安装目录绝对路径原样运行，命令前不得 cd 到任何目录（cd 会丢宿主会话工作目录、交付落错会话）
# 成功与否看返回 JSON 的 files[]——逐项检查 copied / delivered / error：全部 copied=true 才算交付成功，向用户展示各项 delivered 路径
# （skipped=identical=目标已有同一份；renamed=true=同名不同内容已另存）；任一 error 按其信息处理后重跑
# need_dest=true（含 --dest 误指 skill 安装目录）时补 --dest <本次任务的宿主工作区> 重跑，此前不得把 skill 内部路径当交付路径发给用户
# 公文链产物仍落 skill 工作区 official-docs/output（产品脚本硬约束），交付结果以 legacy_source=true 显式标注——兼容例外，不隐藏
# 非法定公文文种的写作任务，交付后询问是否另出 Word（见「任务路由」开关 A）
```

**宿主交付工具（按宿主能力）**：不同宿主呈现方式不同——WorkBuddy 写进工作区（`<工作区>/outputs/`，本脚本已归一该目录）即自动进「产物」页签；豆包等需调宿主 `present_files(<产物绝对路径列表>)` 呈现文件卡片；无可用呈现工具时如实说明「文件已落工作区，请在宿主文件区查看」，不得声称已交付卡片。

**交付物只有这一份产出物 HTML**（法定公文再另加 Word）——**不得另行导出/另存/复制答案或正文文件**放进交付目录（正文的 Markdown / PDF 由用户在 HTML 顶栏「导出 ▾」自助导出，无需替用户另存）。

## 失败与降级

- **找不到产物文件**（最常见误判）：检索直答链产物**在 `--run` 指定的会话 run 目录内**（`<本次运行目录>/《标题》.html`），公文链产物在 `<skill目录>/official-docs/output/`；先核对路径基准、再看脚本 stdout 回显的绝对路径，**不得据此断言"检索未命中/知识库未收录"**。
- 检索失败（工具报错 / 授权异常 / 额度用尽）：该路串行重试 1 次；仍失败如实告知（哪一路、什么错）等待确认，**禁止改用 Web 搜索或凭模型知识冒充检索结果**；某路 0 篇且对象已列明时用 `trusted_search` 补搜该对象再合并。授权类报错按「初始化」节引导用户检查连接器连接；额度用尽如实转述报错并指引用户在平台侧处理（不承诺任何固定额度或赠送）。
- 脚本门禁报错（无信封/raw 缺失/轮数超限/塌缩/角标未绑定/答案无角标/check_materials errors）：按报错指引重做，结构化校验无法绕过；研究资料 gate 报错 = 先补研究资料再回来，不是删掉 gate。
- `doc_outline` 不可用/超时：跳过大纲，按检索方案直接推进，不自行编大纲。
- 检索确无结果：如实说明；不得空材料生成报告，不得以模型估算数字画图。

## 产物规范（official-docs 布局）

| 类别 | 位置 | 保留 |
|---|---|---|
| 交付物 | `<本次运行目录>/`（检索链《标题.html》三页产出物，见链路一⑥⑦）、`official-docs/output/`（公文链三页产出物）、`official-docs/output/docx/`（Word） | 保留 |
| 输入件 | `official-docs/input/`（素材清单/研究资料/答案/正文/自检/溯源 JSON/参考范文） | 交付后立即清理 |
| 检索中间件 | `official-docs/search-results/`（raw/merged/图表数据） | 交付后立即清理 |

清理（按本次任务清单逐一清理，不用跨任务通配符）：

- 任务执行中**记录本次实际创建的每个中间件完整路径**（raw/merged/图表数据、素材清单、研究资料、答案、正文、自检、溯源 JSON、参考范文）；
- **确认交付成功后**（files[] 全部 copied=true），按该清单逐条执行，一条一个完整路径：

```bash
rm -f "<skill目录>/official-docs/search-results/raw_<任务>_1.json" "<skill目录>/official-docs/search-results/merged_<任务>.json" \
      "<skill目录>/official-docs/input/materials_<任务>.json" "<skill目录>/official-docs/input/draft_<任务>.md"   # …按实际清单逐条列出
```

- **禁止**使用不带任务限定符的跨任务通配符（如 `draft_*.json`、`trace_*.json`、`materials_*.json`）——official-docs 是共享目录，其他并行任务的输入件会被误删；也不得清理非本次任务创建的文件。

## 环境说明

> **报告内核与自证（2026-12-23）**：本包内置「溯源核验报告生成器」**1.0.9**（`compat.since` 仍 1.0.5；1.0.7 起移除段落级匹配等级、修引用编号/声明数/证据指纹，1.0.8 起输出路径必须落允许根，1.0.9 收紧自检证据越界）。自证命令：`python3 "<skill目录>/scripts/render_trace_html.py" --contract` → `kernel_version` 应为 `1.0.9`，`scripts_sha256` 5 项；其中 4 项与上游逐字节一致，**`chart_embed.py` 为渠道许可增强 fork（随 HTML 内联 ECharts/zrender 许可，上游无此段）**——这是本渠道相对上游的**唯一**脚本差异，其余产品差异一律走 `config/trace_report.config.json`。

脚本仅依赖 Python 3 标准库 + python-docx（Word 生成用）；检索经宿主连接器完成，本地脚本不做业务鉴权、不管理任何业务密钥。产出物 HTML 完全离线可开（无外部依赖，图表经 ECharts 内联，许可材料见 `resources/echarts-LICENSE.txt` 等）。所有脚本用 skill 安装目录绝对路径调用；公文链脚本强制 `official-docs/{input,output,search-results}` 目录布局。
