# 深知可信工作台 MCP

先按 ../auth/apikey.md 复用本机 GLOBAL Key。端点 https://mcp.dknowc.cn/s6/mcp，传输 Streamable HTTP，请求头 Authorization: Bearer（从DKNOWC_API_KEY安全读取）。普通业务工具不要求选择应用Key。

## 客户端

Claude Code的项目/用户MCP配置示例（模板不含真实Key）：

```json
{"mcpServers":{"dknow-workbench":{"type":"http","url":"https://mcp.dknowc.cn/s6/mcp","headers":{"Authorization":"Bearer ${DKNOWC_API_KEY}"}}}}
```

由客户端启动环境提供DKNOWC_API_KEY；私有配置文件不会自动变成客户端环境变量。不要将API Key原文提交到项目配置。环境变量展开取决于客户端版本，不能把模板字符串原样当成凭据发送。

WorkBuddy / Cherry Studio：选择HTTP/Streamable HTTP，填写上述端点，通过客户端的私有凭证/请求头设置提供Bearer全局Key。其表单并不一定支持Claude的环境变量展开，保存后检查实际连接；不把某客户端配置格式复制到所有客户端。没有安全凭证设置时先查客户端说明，不猜配置。

## 工具与调用合同

本版提供 9 个工具，见下表；其中 create_api_key 是单独要求 OAuth 用户授权的辅助工具，其他为业务工具。`credible_chat` 默认不注册。连接后先 initialize、tools/list 核当前服务 schema；具体环境是否已升级以发现结果为准，文档不代表第三方客户端已验收。

在豆包、WorkBuddy、千问办公的 MCP 市场搜索「深知可信工作台」，按客户端流程完成 OAuth 授权；手动连接沿用上文 Streamable HTTP 配置。各客户端支持的凭证设置不同，不混用 OAuth Token 与 API Key。

**检索与写作（4 个）**

| 工具 | 用途 | 主要参数 |
|---|---|---|
| `trusted_search` | 可信搜索：查政策文件原文、法规条文、行业标准及权威依据（要原文、依据、材料清单、来源） | `query`（必填）、`service_area`、`eff_time`、`search_type`（policy/govSite/affair/qa/private，默认 policy）、`segment_count`（默认 4）、`material_length`（默认 18000）、`format`（model/raw/file） |
| `deep_query` | 深度研究：多地区 / 多政策对比、系统梳理类任务 | `query`（必填）、`areas`、`queryId`（无 format 参数） |
| `doc_outline` | 公文写作大纲与搜索建议：起草报告、总结、计划、方案、汇报材料、讲话稿等正式材料前先出大纲/结构 | `query`（必填） |
| `create_api_key` | 为当前已授权账户创建一把 MaaS API Key（无参数）。**仅在用户明确要求创建新 Key 且客户端已有独立 OAuth 工具授权时调用**；返回密钥后按 `../auth/apikey.md` 落盘，不要在对话中展示。⚠️ 该工具需要**单独的 OAuth 工具授权**（客户端级授权条件），与全局 Key 的业务接入流程相互独立——未完成该授权时此工具不可用，但不影响其他工具 |

**政策数据（2 个）**

| 工具 | 用途 | 主要参数 |
|---|---|---|
| `policy_filter` | 政策筛库：按文号 / 地域 / 日期区间 / 发文机关 / 主题标签筛选政策文件清单与本次返回条数（问"有哪些政策 / 某文号是什么文件 / 还有效吗"） | `title`、`regions`、`document_numbers`（文号精确定位）、`issuing_authorities`、`written/effective/expiration_date_from/to`、`topic_tags`、`include_child_regions`、`search_type`（policy/govSite，默认 policy）、`limit`（默认 10）、`format` |
| `policy_document` | 政策档案阅读：单份文件的元数据、历次版本、上下位关联、正文全文（服务端代理下载）。`encryptedFileId` 来自 `policy_filter` | `file_id`（必填）、`version_id` / `attachment_id`（读历史版本 / 附件，传入时替代 `file_id` 定位）、`with_versions`、`with_relations`、`relations_per_group`、`content`（preview/file，默认 preview） |

**政务办事（2 个）**

| 工具 | 用途 | 主要参数 |
|---|---|---|
| `gov_affair_search` | 办事事项检索：按地域 / 层级 / 部门定位政务办事事项，返回清单与 `articleId` | `title`、`regions`、`levels`、`item_props`、`units`、`item_categories`、`page`、`page_size`（默认 20）、`format` |
| `gov_affair_detail` | 办事指引：单事项的受理条件、申请材料、办理流程、收费标准、摘要附件（`ref` 用 `gov_affair_search` 返回的 `articleId`） | `ref`（必填）、`include`（metadata/sections/detail/summary 组合）、`section`（单取某栏目）、`format` |

**条款级检索（1 个）**

| 工具 | 用途 | 主要参数 |
|---|---|---|
| `atomic_search` | 原子检索：政策级 / 条款级双粒度召回，条款直达（要"某事项的具体条款"时用） | `query`（必填）、`search_type`（默认 policy）、`service_area`、`eff_time`、`validity_filter`（默认 true）、`granularity`（PROVISION 条款级默认 / POLICY 政策级）、`segment_count`（默认 8）、`material_length`（默认 25000）、`sort_mode`（RELEVANCE/TIME）、`format` |


policy_document 的 file_id 为必填入口参数；version_id / attachment_id 由工具在上游请求中替代文件定位，不把 HTTP 002 的互斥参数组合直接照搬为工具参数。具体参数及默认值以连接后的 tools/list schema 为准。

可信搜索示例：

```json
{"name":"trusted_search","arguments":{"query":"北京市养老机构医保政策","service_area":"北京市","search_type":"policy","format":"model"}}
```

query 必填，2–500字符；search_type 默认 policy，可选 policy/govSite/affair/qa/private，单值；service_area 可选单个规范地域，eff_time 可选 YYYY年/YYYY年MM月/YYYY年MM月DD日。segment_count 默认4，material_length 默认18000（1000–200000）。HTTP API 的默认值与计价不因此改变。

format 默认 model，映射英文结构并保留全部文章，仅长正文超过1200字符时加明确截断标记；raw 返回本次成功结果完整 data，保留中文键、未知字段、换行和HTML；file 生成相同未截断 data 的 UTF-8 JSON 下载文件；policy_document 的正文文件以返回的 media_type 和 filename 为准。直接返回上限1MiB，文件及上游读取上限8MiB。空结果与调用失败分别报告；超限、失败或超时不得自动重放收费检索。

旧参数 max_articles/include_details/policy/item/know_base/return_full_content/simplified 及拼写错误会在检索前报 UNSUPPORTED_SEARCH_PARAMETERS。刷新 tools/list 并按新 schema 调整，不能静默忽略旧参数。

## 完整结果文件

trusted_search、policy_filter、gov_affair_search、gov_affair_detail、atomic_search 支持 format:"file"；policy_document 用 content:"file" 获取正文文件。需要完整大结果时，第一次调用即选择对应的文件档位，避免直接返回超限后再次收费检索。trusted_search 返回 `contract_version`、`total_articles`、`result_status` 和 `file` 对象；其他工具的业务元信息按各自响应解释。文件对象 `file` 包含 `download_url`、`download_headers`、`filename`、`media_type`、`encoding`、`size_bytes`、`sha256`，以及文件与下载 token 各自的有效期字段。

立即向 `file.download_url` 发起 HTTPS GET，**原样携带 `file.download_headers` 中的 `X-Access-Token` 请求头**。其值为服务端返回的 `<signature>,<expires>`，不加 Bearer 前缀，不放进 URL。只持有链接不能下载；HEAD 同样需要该请求头。下载端不接收 MaaS OAuth/API Key，也无需另调 create_api_key。

将响应原始字节保存为文件，核对 `file.size_bytes` 与 `file.sha256` 后按返回的 media_type 解析（检索结果为 UTF-8 JSON，政策正文为 UTF-8 文本）；不经模型转写正文。下载失败只重试下载，不重做检索；下载 token 到期后本版没有续签接口，不得自动重放收费检索换新票。

| 有效期 | 返回字段（位于 `file`） | 默认值 |
|---|---|---|
| 文件保留 | `expires_at`、`expires_in_seconds` | 43200 秒（12 小时） |
| 下载 token | `token_expires_at`、`token_expires_in_seconds` | 600 秒（10 分钟），不超过文件保留时间 |

有效期可按环境配置，以本次返回字段为准；文件保留 12 小时不表示 token 也能用 12 小时，应收到结果后立即下载。文件保留期是清理阈值，实际删除取决于清理任务；不承诺到该时刻立刻删除或禁止读取。下载 token 为站点级、可重复使用，不绑定单个文件或用户：有效 token 可读取已知随机 ID 且仍存在的文件。不要公开链接或 token，也不要记录到共享日志；撤销 OAuth 不会提前撤销已签发的下载 token。

| 下载请求 | HTTP 状态 |
|---|---|
| 有效 token 且文件存在，GET / HEAD | 200 |
| 缺少、格式错误或签名错误的 token | 403 |
| 签名有效但 token 已过期 | 410 |
| 有效 token 下文件不存在 | 404 |
| 下载路径格式非法 | 404 |
| 合法文件路径使用 POST 等非 GET / HEAD 方法 | 405 |

成功响应为文件附件，检索结果为 JSON，政策正文为文本，以返回的 media_type 为准；禁用缓存和 Range，重试下载不会再次检索或收费。文件返回失败时，工具会给出 `FILE_CONFIGURATION_ERROR`、`FILE_STORAGE_UNAVAILABLE`、`FILE_STORAGE_FULL` 等错误及 `search_completed`、`retryable=false`。预检拒绝时 `search_completed=false`；检索完成后写文件失败时为 true。两种情况都不得自动重放检索，不把失败当作空结果。

deep_query(query, areas?, queryId?)、doc_outline(query)、create_api_key() 保持原合同，不接受 format。豆包、WorkBuddy、千问的实际文件获取覆盖以相应验收回执为准。

create_api_key **单独要求OAuth用户授权**，不是APP Key，也不是填入GLOBAL Key就能调用。仅在明确要创建新Key且OAuth有效时使用；本次接入默认复用全局Key，不自动调用此工具。

401检查凭证及实际请求头；403核账户权限/工具OAuth条件，不放宽授权。工具缺失先核端点、客户端HTTP支持、重连及服务tools/list，不能把页面基线当实时实测。超时/5xx报告实际错误，不盲重放、不用其它结果冒充。价格认控制台当前牌价，安装/配置不扣积分，实际接口调用依合同结算。
