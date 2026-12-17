# 深知 MaaS 接口（dknowc-api）

<p align="center">
  <a href="https://platform.dknowc.cn/"><img src="https://img.shields.io/badge/%E5%AE%98%E7%BD%91-platform.dknowc.cn-0b66ff" alt="官网"></a>
  <a href="https://platform.dknowc.cn/static/api-docs/docs.html"><img src="https://img.shields.io/badge/API%20Docs-%E5%9C%A8%E7%BA%BF%E6%8E%A5%E5%8F%A3%E6%96%87%E6%A1%A3-0f766e" alt="API 文档"></a>
  <a href="docs/mcp/dknowc-workbench.md"><img src="https://img.shields.io/badge/MCP-9%20%E4%B8%AA%E5%B7%A5%E5%85%B7-6f42c1" alt="MCP"></a>
  <img src="https://img.shields.io/badge/License-MIT-yellow" alt="MIT">
</p>

面向 AI Agent 与应用开发者的深知 MaaS 官方接口与能力仓库：**27 个 REST 接口 + 1 个 MCP 服务（9 个工具）+ 8 个 Skill / Agent / DSH 插件**。接口定义、参数与错误语义以本仓文档和线上文档站为准。

## 项目介绍

深知 MaaS 由北京彩智科技（深知智能）提供，面向法律、政策、标准与政务事项等权威知识场景，提供从检索、筛选、原文获取到内容生成的一整套接口。

本仓是这些**已公开接口的文档视图**，用于：

- **AI Agent 接入**：Agent 可读取 `docs/apis/all.md` 发现接口，按需调用；
- **应用集成**：REST API 直接接入网站、App 或后台服务；
- **MCP 客户端**：把 9 个工具接入支持 HTTP MCP 的客户端；
- **研究与验证**：查参数、返回字段、错误码、链式依赖与实测注意点。

本仓**不包含服务端实现**；同时收录 Skill / Agent / MCP / DSH 插件的可交付内容（见「能力形态」）。

## 能力范围（27 个接口 / 7 组）

| 分组 | 接口数 |
|---|---:|
| 智能问答与安全 | 2 |
| 知识检索 | 3 |
| 反思与深度搜索 | 4 |
| 内容生成 | 1 |
| 规范性文件（法律、政策、标准） | 6 |
| 政策分析研究 | 5 |
| 政务事项 | 6 |
| **合计** | **27** |


### 一、智能问答与安全

| 接口 | 能力 | 方式 / 地址 | 文档 |
|---|---|---|---|
| 可信统一接口 | 一次调用完成内容安全审查 + 可信检索 + 可信问答（3 种模式按需组合） | `POST /chat/trusted/unification` | [trusted-unification.md](docs/apis/trusted-unification.md) |
| 智能体安全接口 | 面向智能体的文本安全风险分类护栏，为对话与工具调用做前置风险拦截 | `POST /v1/guard` | [agent-security.md](docs/apis/agent-security.md) |

### 二、知识检索

| 接口 | 能力 | 方式 / 地址 | 文档 |
|---|---|---|---|
| 深知可信搜索 | 输入问题直接返回经分级核验的可信来源材料，适合有据可查的回答 | `POST /open-api/maas/dependable/v2/search` | [dependable-search.md](docs/apis/dependable-search.md) |
| 原子搜索 | 不做模型加工的原始知识召回，适合自己组装提示词（政策/政府网站/办事/问答 4 类型） | `POST /open-api/maas/knowledge-recall/v1/atomic` | [atomic-search.md](docs/apis/atomic-search.md) |
| 深度搜索 | 复杂问题自动拆解子问题分别检索再汇总，适合研究型提问 | `POST /api/services/deep-query/v3` | [deep-search.md](docs/apis/deep-search.md) |

### 三、反思与深度搜索

| 接口 | 能力 | 方式 / 地址 | 文档 |
|---|---|---|---|
| 反思搜索 | 多轮「检索—覆盖分析—缺失分析—补充检索」循环，收敛到与问题相关的政策条款与段落，一次性返回 | `POST /open-api/maas/reflect-search/v1/search` | [reflect-search.md](docs/apis/reflect-search.md) |
| 反思搜索（流式） | 同上的流式版本，边检索边以 SSE 推送过程与结果 | `POST /open-api/maas/reflect-search/v1/search/stream（SSE）` | [reflect-search-stream.md](docs/apis/reflect-search-stream.md) |
| 深度搜索 V2 | 规划 + 检索 + 反思 + 按需补检，一次返回整理后的结果；跨查询重复文章提取到 common_articles | `POST /open-api/maas/deep-search/v1/search-pretty-result` | [deep-search-v2.md](docs/apis/deep-search-v2.md) |
| 深度搜索 V2（流式） | 同上的流式版本，过程与结果分段以 SSE 推送 | `POST /open-api/maas/deep-search/v1/search-stream（SSE）` | [deep-search-v2-stream.md](docs/apis/deep-search-v2-stream.md) |

### 四、内容生成

| 接口 | 能力 | 方式 / 地址 | 文档 |
|---|---|---|---|
| 公文大纲 | 给定主题，返回匹配范文的公文大纲（含各章写作要点） | `POST /llm-api/proxy-builtin/official-doc-outline/v1` | [official-doc-outline.md](docs/apis/official-doc-outline.md) |

### 五、规范性文件（法律、政策、标准）（链式：筛选 → 查详情 → 下载）

| 接口 | 能力 | 方式 / 地址 | 文档 |
|---|---|---|---|
| 规范性文件条件筛选 | 按地域/标题/字号/发文机关筛出政策文件清单 | `POST /open-api/maas/policy-data/v1/policies/filter` | [policy-filter.md](docs/apis/policy-filter.md) |
| 规范性文件正文与附件 | 取指定政策或历史版本的正文下载凭证与附件列表 | `POST /open-api/maas/policy-data/v1/policy-contents/get` | [policy-contents-get.md](docs/apis/policy-contents-get.md) |
| 规范性文件历史版本 | 查一份政策的历史修订版本序列 | `POST /open-api/maas/policy-data/v1/policy-versions/query` | [policy-versions-query.md](docs/apis/policy-versions-query.md) |
| 规范性文件关联关系 | 查一份文件关联/依据/被依据的其他文件 | `POST /open-api/maas/policy-data/v1/policy-relations/query` | [policy-relations-query.md](docs/apis/policy-relations-query.md) |
| 政策提取文本下载 | 用短时效凭证下载政策的结构化提取文本 | `GET /open-api/maas/policy-data/v1/policy-contents/download（URL 必须原样取 002 返回的 downloadUrl，勿自行拼接）` | [policy-contents-download.md](docs/apis/policy-contents-download.md) |
| 规范性文件查询关联政务事项 | 按真实文件ID、版本ID或文件名称定位DT政策，唯一候选时返回关联政务事项，多候选时返回文件候选供消歧。 | `POST /open-api/maas/portal/v1/knowledge/policy/related/items` | [portal-policy-related-items.md](docs/apis/portal-policy-related-items.md) |

### 六、政策分析研究

| 接口 | 能力 | 方式 / 地址 | 文档 |
|---|---|---|---|
| 规范性文件解析 | 上传政策文件提取标题、正文与解析状态；fileUrl 通道当前存在已知不可用问题 | `POST /llm-api/proxy-form/policy-consistency-fileparse/zhiyuan（multipart/form-data）` | [policy-file-parse.md](docs/apis/policy-file-parse.md) |
| 一致性分析 | 对本体文件与上、下位文件做段落级匹配，返回匹配结论。 | `POST /llm-api/proxy-post/policy-consistency-analyze/zhiyuan` | [policy-consistency-analyze.md](docs/apis/policy-consistency-analyze.md) |
| 关联规范性文件查询 | 按文件标题查询知识库中的上位、下位文件与关系树。 | `POST /llm-api/proxy-post/policy-consistency-queryRelated/zhiyuan` | [policy-related-query.md](docs/apis/policy-related-query.md) |
| 规范性文件查重 | 在指定知识库地域或定向政策间做文件召回与段落级查重。 | `POST /llm-api/proxy-post/policy-duplication-check/zhiyuan` | [policy-duplication-check.md](docs/apis/policy-duplication-check.md) |
| 文章相关性评分 | 深知决策服务评估单篇文章与用户问题的相关性，返回 0 至 1 的评分。评分越高越相关，0 与 1 均为有效值… | `POST /open-api/maas/deep-decision/v1/article-relevance` | [article-relevance.md](docs/apis/article-relevance.md) |

### 七、政务事项（链式：搜索拿 ref → 查详情）

| 接口 | 能力 | 方式 / 地址 | 文档 |
|---|---|---|---|
| 政务事项搜索 | 按事项名称/地域搜办事指南事项，返回 articleId | `POST /open-api/maas/gov-affairs/v1/affairs/query` | [affairs-query.md](docs/apis/affairs-query.md) |
| 事项主信息 | 取事项标题、办理地域、实施单位、事项性质等身份属性；栏目正文另查详情 | `POST /open-api/maas/gov-affairs/v1/affairs/metadata` | [affairs-metadata.md](docs/apis/affairs-metadata.md) |
| 事项详情 | 取事项完整办理信息 | `POST /open-api/maas/gov-affairs/v1/affairs/detail` | [affairs-detail.md](docs/apis/affairs-detail.md) |
| 事项栏目清单 | 取已有栏目及正文存在性，columnName 可用于详情 section | `POST /open-api/maas/gov-affairs/v1/affairs/sections` | [affairs-sections.md](docs/apis/affairs-sections.md) |
| 事项预置摘要 | 取官方维护的事项摘要（可能为空，属正常） | `POST /open-api/maas/gov-affairs/v1/affairs/summary` | [affairs-summary.md](docs/apis/affairs-summary.md) |
| 政务事项查询关联规范性文件 | 按真实事项ID或事项名称定位政务事项，唯一候选时返回关联DT政策，多候选时返回事项候选供消歧；关联文件超过30个不同文件整次失败。 | `POST /open-api/maas/portal/v1/knowledge/govaffairs/related/policies` | [portal-govaffairs-related-policies.md](docs/apis/portal-govaffairs-related-policies.md) |


> 完整总目录与链式依赖说明见 [docs/apis/all.md](docs/apis/all.md)。

## 目录结构

| 目录/文件 | 说明 |
|---|---|
| `docs/apis/` | 27 个接口详细文档 + `all.md` 总目录（7 组） |
| `docs/auth/apikey.md` | 全局 Key 获取、本机安全配置与错误处理 |
| `docs/mcp/dknowc-workbench.md` | 深知可信工作台 MCP：端点、传输、鉴权、9 个工具与授权边界 |
| `skills/` | 8 个 Agent Skill（目录名 = 去 `dknowc-` 前缀的 slug；当前含 1 个完整样例） |
| `agents/office-assistant/` | 深知晓办公助手 Agent（下一批） |
| `mcp/dknowc-workbench/` | 深知可信工作台 MCP 资料（与 `docs/mcp/` 的接入文档区分；下一批） |
| `dsh-plugins/dsh/` | dknowc-dsh DSH 插件（下一批） |
| `docs/assets/` | 鉴权辅助脚本：`maas-key.mjs`（检查/保存 Key）、`register_key.mjs`（短信注册） |
| `examples/` | 可直接运行的 curl 示例 |
| `LICENSE` | MIT |

## 快速开始

### 0. 获取 API Key

登录 [MaaS 控制台](https://platform.dknowc.cn/auth/#/login)，在「技能中心 → MCP」保存全局 Key 到本机；或复用已有的 `DKNOWC_API_KEY`。完整步骤、Key 的保存位置与 401/402/403 处理见 [docs/auth/apikey.md](docs/auth/apikey.md)。

```bash
export DKNOWC_API_KEY="sk-..."
```

### 1. REST API（curl）

所有业务接口以 `https://open.dknowc.cn` 为 BASE，除下载/上传外均为 `POST + JSON`；鉴权使用请求头 `api-key`。

```bash
curl --fail-with-body -sS -X POST 'https://open.dknowc.cn/open-api/maas/dependable/v2/search' \
  -H "api-key: ${DKNOWC_API_KEY}" \
  -H 'Content-Type: application/json' \
  -d '{"query":"北京住房公积金租房提取条件","searchType":["policy","govSite"]}'
```

成功判定按各接口文档：除 HTTP 2xx 外，还需检查业务字段（例如可信搜索为 `ret=0` 且 `content.code=200`）。空结果也属成功，失败语义见各接口文档。

<details>
<summary>复制给 Agent</summary>

```text
请阅读 https://github.com/deepknown-ai/dknowc-api/blob/main/docs/apis/all.md ，了解深知 MaaS 的 27 个接口（7 组）与链式依赖，再按我的需求选择接口。复用环境变量 DKNOWC_API_KEY；缺少时引导我到 https://platform.dknowc.cn/auth/#/login 获取并安全保存，不要让我把 Key 贴进对话。调用时以 https://open.dknowc.cn 为 BASE、请求头 api-key，按接口文档核对参数与成功判定。先告诉我你准备调用哪些接口，再执行；不要输出凭据。
```

</details>

### 2. MCP

- 端点：`https://mcp.dknowc.cn/s6/mcp`
- 传输：Streamable HTTP
- 鉴权：`Authorization: Bearer ${DKNOWC_API_KEY}`
- 工具：9 个（可信搜索、深度研究、公文大纲、政策筛选、政策原文、政务事项检索/详情、原子搜索、创建 API Key）

```json
{"mcpServers":{"dknow-workbench":{"type":"http","url":"https://mcp.dknowc.cn/s6/mcp","headers":{"Authorization":"Bearer ${DKNOWC_API_KEY}"}}}}
```

完整客户端说明、工具参数与授权边界见 [docs/mcp/dknowc-workbench.md](docs/mcp/dknowc-workbench.md)。

<details>
<summary>复制给 Agent</summary>

```text
请按 https://github.com/deepknown-ai/dknowc-api/blob/main/docs/mcp/dknowc-workbench.md 帮我接入深知可信工作台 MCP：端点为 https://mcp.dknowc.cn/s6/mcp，Streamable HTTP，Authorization: Bearer ${DKNOWC_API_KEY}。先检查本机是否已有 DKNOWC_API_KEY，缺少时引导我到 https://platform.dknowc.cn/auth/#/login 获取并安全配置；重连后先 initialize、tools/list 核对当前工具，再用一个检索问题验证。不要输出凭据。
```

</details>

## 示例

| 示例 | 说明 |
|---|---|
| [examples/trusted-search.sh](examples/trusted-search.sh) | 可信搜索：政策/政府网站检索 |
| [examples/reflect-search.sh](examples/reflect-search.sh) | 反思搜索：多轮检索与汇总 |
| [examples/policy-filter.sh](examples/policy-filter.sh) | 规范性文件条件筛选 |
| [examples/atomic-search.sh](examples/atomic-search.sh) | 原子搜索：原始知识召回 |
| [examples/affairs-query.sh](examples/affairs-query.sh) | 政务事项检索 |

运行前先 `export DKNOWC_API_KEY="sk-..."`，然后 `bash examples/trusted-search.sh`。


## 能力形态：Skill / Agent / MCP / DSH 插件

除 REST API 文档外，本仓同时收录深知可信智能在 Agent 生态中的可交付形态。一个目录一个资产，目录名使用去掉 `dknowc-` 前缀的 slug。

| 形态 | 目录 | 说明 |
|---|---|---|
| **Skill** | [skills/](skills/) | 8 个 Agent Skill；每个目录自带 `SKILL.md`、`scripts/`、`reference/`、`attribution.json`、`CHANGELOG.md` |
| **Agent** | [agents/office-assistant/](agents/office-assistant/) | 深知晓办公助手 Agent（六 Skill 编排） |
| **MCP 服务** | [mcp/dknowc-workbench/](mcp/dknowc-workbench/) | 深知可信工作台 MCP（9 个工具）资料；接入文档见 [docs/mcp/dknowc-workbench.md](docs/mcp/dknowc-workbench.md) |
| **DSH 插件** | [dsh-plugins/dsh/](dsh-plugins/dsh/) | dknowc-dsh（DeepSeek Harness 插件） |

> 本轮先提交 **1 个完整 Skill 样例**：[skills/official-doc-writer/](skills/official-doc-writer/)（深知公文写作 3.9.19）。其余 7 个 Skill、Agent、MCP、DSH 目录为骨架，下一批灌入。

### 资产映射

| 目录 | 原 slug | 中文名 | 版本 | 状态 |
|---|---|---|---|---|
| `skills/official-doc-writer/` | dknowc-official-doc-writer | 深知公文写作 | 3.9.19 | ✅ 完整样例 |
| `skills/trusted-search-maas/` | dknowc-trusted-search-maas | 深知可信搜索（法律、政策、标准） | 1.8.11 | 下一批 |
| `skills/ppt-assistant-maas/` | dknowc-ppt-assistant-maas | 深知可信PPT | 1.7.6 | 下一批 |
| `skills/legal-assistant-maas/` | dknowc-legal-assistant-maas | 深知法律助手 | 1.0.11 | 下一批 |
| `skills/tax-assistant-maas/` | dknowc-tax-assistant-maas | 深知税务助手 | 1.0.11 | 下一批 |
| `skills/life-events-guide/` | life-events-guide | 人生大事办事指南 | 1.0.1 | 下一批 |
| `skills/office-assistant-skill/` | dknowc-office-assistant-skill | 深知晓办公助手·Skill | 1.6.7 | 下一批 |
| `skills/mcp/` | dknowc-mcp | MCP 接入 Skill | 1.5.8（渠道包，待核对） | 下一批 |
| `agents/office-assistant/` | dknowc-office-assistant | 深知晓办公助手·Agent | 1.2.12 | 下一批 |
| `mcp/dknowc-workbench/` | 深知可信工作台 MCP | MCP 服务（9 个工具） | 1.10.1（服务版本，待核对） | 下一批 |
| `dsh-plugins/dsh/` | dknowc-dsh | 深知晓办公全家桶 DSH 插件 | 2.4.2 | 下一批 |

## 使用边界与计费

- 计量与价格以控制台当前牌价、实际返回状态和账单为准。
- `private` 类型知识库检索仅线下开通账户可用，未公开。
- 接口调用不承诺幂等；失败或超时不要盲目重试，按接口文档判断业务结果。
- 具体权限、频率与时间范围以账户授权和接口文档为准。

## 参与与反馈

- 文档问题、接口建议：本仓 Issues。
- 变更记录：[CHANGELOG.md](CHANGELOG.md)。
- 线上文档站：<https://platform.dknowc.cn/static/api-docs/docs.html>。

## License

[MIT](LICENSE)
