# 深知 MaaS 接口总目录（all.md）

> 面向 Agent 的接口发现入口。本文件列出本版快速开始提供的 27 个业务接口：每个接口一句话能力、请求方式与地址、链式依赖与实测注意点。
> 新接口上线时在本文件登记；单接口详细规格以其专属文档为准。本仓库 md 与线上开发文档站（platform.dknowc.cn/static/api-docs/）为同一套接口的两个视图，同步维护；接口增减先改本文件，再同步单接口文档与线上文档站。分组与线上文档站一致（智能问答与安全 / 知识检索 / 反思与深度搜索 / 内容生成 / 政策分析研究 / 规范性文件（法律、政策、标准） / 政务事项），与用户端「快速开始」页接口速览同源。
>
> - **BASE 域名**：`https://open.dknowc.cn`，除下载接口和文件上传外使用 POST + JSON；规范性文件解析使用 multipart/form-data；凭据支持两种请求头（原20接口2026-11-03实测；新增5接口按专属文档使用api-key）：`api-key: sk-xxx`（推荐，与线上文档一致）或 `Authorization: Bearer sk-xxx`；005 下载的 GET 请求同理，鉴权与 Key 获取见 [auth/apikey.md](../auth/apikey.md)
> - **计费**：以控制台当前牌价与实际响应为准
> - **私有知识库检索**（private 类型）：仅线下开通账户可用，未公开；需要时联系商务开通

## 一、智能问答与安全

| 接口 | 一句话能力 | 方式 / 地址 | 文档 |
|---|---|---|---|
| 可信统一接口 | 一次调用完成内容安全审查 + 可信检索 + 可信问答（3 种模式按需组合） | POST `/chat/trusted/unification` | [trusted-unification.md](trusted-unification.md) |
| 智能体安全接口 | 面向智能体的文本安全风险分类护栏，为对话与工具调用做前置风险拦截 | POST `/v1/guard` | [agent-security.md](agent-security.md) |

## 二、知识检索

| 接口 | 一句话能力 | 方式 / 地址 | 文档 |
|---|---|---|---|
| 深知可信搜索 | 输入问题直接返回经分级核验的可信来源材料，适合有据可查的回答 | POST `/open-api/maas/dependable/v2/search` | [dependable-search.md](dependable-search.md) |
| 原子搜索 | 不做模型加工的原始知识召回，适合自己组装提示词（政策/政府网站/办事/问答 4 类型） | POST `/open-api/maas/knowledge-recall/v1/atomic` | [atomic-search.md](atomic-search.md) |
| 深度搜索 | 复杂问题自动拆解子问题分别检索再汇总，适合研究型提问 | POST `/api/services/deep-query/v3` | [deep-search.md](deep-search.md) |


## 三、反思与深度搜索

| 接口 | 一句话能力 | 方式 / 地址 | 文档 |
|---|---|---|---|
| 反思搜索 | 多轮「检索—覆盖分析—缺失分析—补充检索」循环，收敛到与问题相关的政策条款与段落，一次性返回 | POST `/open-api/maas/reflect-search/v1/search` | [reflect-search.md](reflect-search.md) |
| 反思搜索（流式） | 同上的流式版本，边检索边以 SSE 推送过程与结果 | POST `/open-api/maas/reflect-search/v1/search/stream`（SSE） | [reflect-search-stream.md](reflect-search-stream.md) |
| 深度搜索 V2 | 规划 + 检索 + 反思 + 按需补检，一次返回整理后的结果；跨查询重复文章提取到 common_articles | POST `/open-api/maas/deep-search/v1/search-pretty-result` | [deep-search-v2.md](deep-search-v2.md) |
| 深度搜索 V2（流式） | 同上的流式版本，过程与结果分段以 SSE 推送 | POST `/open-api/maas/deep-search/v1/search-stream`（SSE） | [deep-search-v2-stream.md](deep-search-v2-stream.md) |

## 四、内容生成

| 接口 | 一句话能力 | 方式 / 地址 | 文档 |
|---|---|---|---|
| 公文大纲 | 给定主题，返回匹配范文的公文大纲（含各章写作要点） | POST `/llm-api/proxy-builtin/official-doc-outline/v1` | [official-doc-outline.md](official-doc-outline.md) |

## 五、规范性文件（法律、政策、标准）（链式：筛选 → 查详情 → 下载）

| 接口 | 一句话能力 | 方式 / 地址 | 依赖 | 文档 |
|---|---|---|---|---|
| 规范性文件条件筛选 | 按地域/标题/字号/发文机关筛出政策文件清单 | POST `/open-api/maas/policy-data/v1/policies/filter` | — | [policy-filter.md](policy-filter.md) |
| 规范性文件正文与附件 | 取指定政策或历史版本的正文下载凭证与附件列表 | POST `/open-api/maas/policy-data/v1/policy-contents/get` | 筛选返回 encryptedFileId 或版本查询返回 encryptedVersionId，二选一 | [policy-contents-get.md](policy-contents-get.md) |
| 规范性文件历史版本 | 查一份政策的历史修订版本序列 | POST `/open-api/maas/policy-data/v1/policy-versions/query` | 需筛选返回的 encryptedFileId | [policy-versions-query.md](policy-versions-query.md) |
| 规范性文件关联关系 | 查一份文件关联/依据/被依据的其他文件 | POST `/open-api/maas/policy-data/v1/policy-relations/query` | 需筛选返回的 encryptedFileId | [policy-relations-query.md](policy-relations-query.md) |
| 政策提取文本下载 | 用短时效凭证下载政策的结构化提取文本 | GET `/open-api/maas/policy-data/v1/policy-contents/download`（URL 必须原样取 002 返回的 downloadUrl，勿自行拼接） | 需 002 的 downloadToken | [policy-contents-download.md](policy-contents-download.md) |
| 规范性文件查询关联政务事项 | 按真实文件ID、版本ID或文件名称定位DT政策，唯一候选时返回关联政务事项，多候选时返回文件候选供消歧。 | POST `/open-api/maas/portal/v1/knowledge/policy/related/items` | 真实ID或名称，独立入口 | [portal-policy-related-items.md](portal-policy-related-items.md) |

## 六、政策分析研究

| 接口 | 一句话能力 | 方式 / 地址 | 文档 |
|---|---|---|---|
| 规范性文件解析 | 上传政策文件提取标题、正文与解析状态；fileUrl 通道当前存在已知不可用问题 | POST `/llm-api/proxy-form/policy-consistency-fileparse/zhiyuan`（multipart/form-data） | [policy-file-parse.md](policy-file-parse.md) |
| 一致性分析 | 对本体文件与上、下位文件做段落级匹配，返回匹配结论。 | POST `/llm-api/proxy-post/policy-consistency-analyze/zhiyuan` | [policy-consistency-analyze.md](policy-consistency-analyze.md) |
| 关联规范性文件查询 | 按文件标题查询知识库中的上位、下位文件与关系树。 | POST `/llm-api/proxy-post/policy-consistency-queryRelated/zhiyuan` | [policy-related-query.md](policy-related-query.md) |
| 规范性文件查重 | 在指定知识库地域或定向政策间做文件召回与段落级查重。 | POST `/llm-api/proxy-post/policy-duplication-check/zhiyuan` | [policy-duplication-check.md](policy-duplication-check.md) |
| 文章相关性评分 | 深知决策服务评估单篇文章与用户问题的相关性，返回 0 至 1 的评分。评分越高越相关，0 与 1 均为有效值… | POST `/open-api/maas/deep-decision/v1/article-relevance` | [article-relevance.md](article-relevance.md) |

## 七、政务事项（链式：搜索拿 ref → 查详情）

| 接口 | 一句话能力 | 方式 / 地址 | 依赖 | 文档 |
|---|---|---|---|---|
| 政务事项搜索 | 按事项名称/地域搜办事指南事项，返回 articleId | POST `/open-api/maas/gov-affairs/v1/affairs/query` | — | [affairs-query.md](affairs-query.md) |
| 事项主信息 | 取事项标题、办理地域、实施单位、事项性质等身份属性；栏目正文另查详情 | POST `/open-api/maas/gov-affairs/v1/affairs/metadata` | 需搜索返回的 articleId（ref） | [affairs-metadata.md](affairs-metadata.md) |
| 事项详情 | 取事项完整办理信息 | POST `/open-api/maas/gov-affairs/v1/affairs/detail` | 需搜索返回的 articleId（ref） | [affairs-detail.md](affairs-detail.md) |
| 事项栏目清单 | 取已有栏目及正文存在性，columnName 可用于详情 section | POST `/open-api/maas/gov-affairs/v1/affairs/sections` | 需搜索返回的 articleId（ref） | [affairs-sections.md](affairs-sections.md) |
| 事项预置摘要 | 取官方维护的事项摘要（可能为空，属正常） | POST `/open-api/maas/gov-affairs/v1/affairs/summary` | 需搜索返回的 articleId（ref） | [affairs-summary.md](affairs-summary.md) |
| 政务事项查询关联规范性文件 | 按真实事项ID或事项名称定位政务事项，唯一候选时返回关联DT政策，多候选时返回事项候选供消歧；关联文件超过30个不同文件整次失败。 | POST `/open-api/maas/portal/v1/knowledge/govaffairs/related/policies` | 真实ID或名称，独立入口 | [portal-govaffairs-related-policies.md](portal-govaffairs-related-policies.md) |

## 实测注意（原20接口来自81次全参数实测；新增5接口见11月16日单接口文档）

1. **按单接口判定成功**：政策/政务通常为 `ret=1`、`code=200`；可信搜索与原子搜索还须检查 `ret=0` 且 `content.code=200`；深度搜索为 `code=0`，公文大纲还须检查 `data.success`。以单接口文档的完整成功条件为准，不用统一判据，也不只看 HTTP 200。
2. **searchType 同名不同枚举**：政策链（001-005）只认 `policy/govSite`；可信搜索 V2（REST）的 `searchType` 是数组、可传 1~多种（policy/affair/govSite/qa/private）；MCP 工具 trusted_search 的 `search_type` 是单值——REST 与 MCP 两套参数名不同，勿混用。
3. **下载凭证短时效**：005 的 downloadUrl 为短时效地址（实测有效期内可重复下载），过期后重新走 002 获取新地址；下载的 GET 请求同样携带 `api-key` 请求头。
4. **链式依赖**：文件正文可使用筛选返回的 encryptedFileId，或使用版本查询返回的 encryptedVersionId，两者互斥、二选一；版本与关系查询复用条件筛选返回的 encryptedFileId；文本下载原样使用正文返回的 content.contentFile.downloadUrl。政务详情类接口使用事项搜索返回的 articleId（ref），不自行构造定位凭证。

5. **新增搜索材料统计**：反思搜索合并各 searches[].result 与 common_articles；深搜V2只统计 data.检索文章，不重复叠加分组。
6. **流式业务终态**：先看 Content-Type 区分 JSON 错误与 SSE；按各接口 type=done 及有效 data 判定完成。反思done可无code，深搜done样本含code=0；传输结束不等于业务成功。traceId不是幂等键，重复反思traceId返回409。
7. **新增搜索计量**：成功1000积分/次，成功空结果同样1000；500积分档未启用。账户免计费另计，实际以有效配置及账单为准；当前SSE计量不代表完整业务终态识别。

8. **新增文件与决策接口**：文件类四接口使用账户级 API Key 直接调用；文章相关性同样直接调用。各接口成功码和响应层级不同，解析需看ret与parseStatus，查重还须看content.ret；解析空白正文SUCCESS仍按20积分、分析/查重零匹配仍按50积分，具体规则见单接口文档及当前有效账单。

9. **文件与事项双向关联**：按各自关联结果字段区分成功有结果10积分、成功无结果1积分，平台识别的失败/未决0积分；一次请求只计一个档位。使用账户级GLOBAL Key。候选消歧后的再次查询和重试分别计费。

## 成功判定速查表

各接口族成功码不同，**不要用统一判据，也不只看 HTTP 200**。按下表逐族判定：

| 接口族 | 涉及接口 | 成功判据 | 易错点 |
|---|---|---|---|
| 规范性文件（法律、政策、标准） | 规范性文件条件筛选 / 正文与附件 / 历次版本 / 关联关系 / 文本下载 | `ret=1` 且 `code=200` | 空结果是 `ret=1` + `policyCount=0`，属成功；`ret=-1` 才是失败 |
| 政务事项 | 事项搜索 / 主信息 / 详情 / 栏目清单 / 预置摘要 | `ret=1` 且 `code=200` | 查无此事项返回 `ret=1` + `content=null`，不是失败；`content=null` 不等于有数据 |
| 知识检索 | 可信搜索 V2 / 原子搜索 | `ret=0` 且 `content.code=200` | **本族 `ret=0` 才是成功**，与规范性文件族的 `ret=1` 相反 |
| 深度搜索 V3 | `/api/services/deep-query/v3` | `code=0` | 子分支失败时外层仍可能为 0，须另查 `searchStatus[]` |
| 反思搜索 / 深搜 V2 | 同步与流式 | 同步 `code=0`；流式以 `type=done` 且有有效 `data` 为准 | `[DONE]`/连接关闭/HTTP 200 都不算成功；`traceId` 不是幂等键 |
| 公文大纲 | `/llm-api/proxy-builtin/official-doc-outline/v1` | `data.success=true` | 「未检索到可用范文」是正常业务返回，不是失败 |
| 政策分析研究 | 规范性文件解析 / 一致性分析 / 关联文件 / 查重 | `ret=0`；查重还须看 `content.ret` | 零匹配仍计费，不代表失败 |
| 智能体安全 | `/v1/guard` | HTTP 200 且 `status` 有分类值 | `SAFE` 是正常结果，不是异常 |
| 政策/事项互查 | 两个 portal 接口 | 见各自单接口文档 | 多候选消歧与重试分别计费 |

## 跨族调用差异

同一平台内，不同接口族在参数命名与校验策略上并不一致，跨族迁移代码时注意：

| 维度 | 规范性文件（法律、政策、标准）族 | 政务事项族 | 知识检索族 |
|---|---|---|---|
| 分页参数 | `limit`（1~300），无 pagination、响应无 total | `page` / `pageSize`（1~100） | 无分页参数 |
| 未知参数 | **直接报错**「不支持该字段」，并列出允许字段 | **静默忽略**，按默认值返回 | 多数忽略 |
| 地域参数 | `filters.regions.values`（嵌套对象，须行政区划全称，简称会返回 0 条） | `filters.regions.values`（同左） | `service_area`（扁平数组，简称与全称均可） |
| 成功码 | `ret=1` | `ret=1` | `ret=0` |
| 定位凭证字段名 | `encryptedFileId` | `articleId`（传入时字段名叫 `ref`） | 无 |
| 主入参名 | `query` | `query` | `query`（反思/深搜/原子/可信搜索 V2 均为 `query`；可信统一与智能体安全用 `input`） |

## 追踪 ID 对照

各族响应里的追踪字段名不一样，日志关联时按下表取；**响应头一律是 `X-Trace-Id`（链路）+ `X-Maas-Event-Id`（事件）**，旧写法 `X-Request-Id` / `X-Request-ID` 实际不存在。

| 族 | 响应体字段 | 响应头 |
|---|---|---|
| 规范性文件（法律、政策、标准）族 / 政务事项族 / 两个门户关联接口 | `requestId` | `X-Trace-Id` + `X-Maas-Event-Id` |
| 反思搜索 / 深度搜索（同步与流式）/ 可信搜索 V2 | `traceId`（流式在 `data.traceId`） | 同上 |
| 智能体安全 / 文章相关性 | `request_id` | 同上 |

## 文件定位 ID / 字段对照

文件定位链上不同接口用的是**不同字段名与不同 ID 体系**，ID 不能互传。跨接口前先查这张表：

| 接口 | 定位字段（入参） | ID 类型 | 能否跨接口用 |
|---|---|---|---|
| 001 规范性文件条件筛选 | 无（按 `filters` 检索） | — | 产出 `content.policies[].encryptedFileId`（加密文件凭证，如 `0072195356`） |
| 002 正文与附件 | `encryptedFileId` / `encryptedVersionId` / `encryptedAttachmentId` | 加密凭证 | 001 的 `encryptedFileId` 可直接用；版本凭证须来自 003；`encryptedFileId` 与 `encryptedVersionId` 互斥 |
| 003 历次版本查询 | `encryptedFileId` / `encryptedVersionId` | 加密凭证 | 001 的 `encryptedFileId` 可直接用 |
| 007 关系查询 | `encryptedFileId` / `encryptedVersionId` | 加密凭证 | 同上 |
| 011 关联文件（互查） | `serviceType` + `title`；`fileId` 为预留字段（当前不适用） | 按标题定位（纯文本） | **不接受** 001/002 的 `encryptedFileId`（字段名与语义不同，互传会返回 400 定位错误） |
| 010 一致性分析 / 012 查重 | `targetFile{title,content}` / `upperFiles` / `specifiedFiles` | 纯文本，无 ID | 不适用 |
| 作业清单·两个 portal 关联接口 | `fileId` / `versionId` / `itemId` | **真实正 Long 十进制**（无前导零） | **不能**传加密凭证；传 `0090…` 这类加密形态会返回 400「标识必须为正 Long 十进制字符串」 |

> **两套 ID 体系**：`encrypted*` 是规范性文件（法律、政策、标准）链内部的加密定位凭证；`fileId/versionId/itemId` 是 portal 接口要求的真实 Long ID。两者数值形态不同（前者可能带前导零或字母，后者必须是正 Long），**不能互换、也不要用同一个缓存字段存两种 ID**。
> 错误文案「政策定位信息无效」只给出定位失败，不区分「ID 类型错 / ID 来源错 / 与 searchType 不配套」——遇到时先查本表。

## 鉴权方式

两种请求头均可用，效果等价：`api-key: sk-xxx`（推荐，与文档示例一致）或 `Authorization: Bearer sk-xxx`。

- 凭据为**账户级 GLOBAL Key**，不用应用 Key；
- 005 文本下载的 GET 请求同样需要携带请求头；
- 401 表示 Key 缺失或无效；403 表示 Key 有效但该接口未对该账户授权——**403 不要当成 Key 失效去重新取 Key**；
- 402 表示余额不足，与 Key 有效性无关。

## 不在本目录的范围

- 账户自助类（余额/状态查询）：不对 Agent 开放。
- 产品定价说明（网页版）：见 https://platform.dknowc.cn/static/api-docs/pricing.html ；实际计价以控制台有效配置与账单为准。
