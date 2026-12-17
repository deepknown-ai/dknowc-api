# 反思搜索

> 深知 MaaS 对外接口文档 · 产品侧维护（2026-11-09 自线上开发生成站同步）。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md)

## 第一章 文档介绍

### 1.1 阅读指南

> 本文档面向需要接入「反思搜索」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。调用前准备：在深知智能 MaaS 服务系统获取账户级 GLOBAL Key（sk- 开头），无需创建应用。建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

> 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。按次计量：已判定失败的调用不计量；流式计量边界见平台计量说明；本接口未承诺幂等，重复调用可能重复计量，失败后不要盲目重试。凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

执行多轮「检索—覆盖分析—缺失分析—补充检索」循环，最终保留与问题相关的政策条款与文章段落。单次调用内部可能发生多轮子检索，响应中的 searches 为实际执行过的初始及补充检索分组，应合并各组 result 与 common_articles 得到最终材料，不应只读取第一个分组。

> 接口地址

**接口地址**：`POST https://open.dknowc.cn/open-api/maas/reflect-search/v1/search`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | sk-xxxxxxx*** | String | 必填 | API 访问密钥，从深知智能 MaaS 服务系统获取（账户级 GLOBAL Key） |
| Content-Type | application/json | String | 必填 | 请求体类型 |

### 3.2 最小请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| query | 北京住房公积金租房提取条件 | string | 是 | 检索问题，1–10000 字符，去除首尾空白后不得为空。深度搜索由模型生成实际子查询，不保证等于 searches[].query。 |

### 3.3 最小调用示例

```bash
curl --connect-timeout 10 --max-time 300 -X POST 'https://open.dknowc.cn/open-api/maas/reflect-search/v1/search' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "query": "深圳市公共租赁住房申请需要满足哪些基本条件？"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/reflect-search/v1/search",
    headers={"api-key": "sk-你的KEY"},
    json={
      "query": "深圳市公共租赁住房申请需要满足哪些基本条件？"
    },
    timeout=(10, 300),
)
resp.raise_for_status()
print(resp.json())
```

```jsonc
{"code":0,"message":"success","data":{"traceId":"3196701c504b47268649dcb0b5de0b12","searches":[{"query":"深圳市公共租赁住房申请需要满足哪些基本条件？","areas":[],"result":[{"文章标题":"国务院关于推行常住地提供基本公共服务的实施意见","源网址":"http://www.gov.cn/..."}]}],"common_articles":[{"文章标题":"公共租赁住房申请规定","源网址":"https://..."}],"effectiveScope":{"searchType":["policy"],"service_area":[],"eff_time":["2026-11-09"]},"policyFiles":[{"articleId":"...","title":"...","sourceUrl":"..."}],"recommendationItems":[],"knowledgeBase":[]}}  // 实测 2026-11-09：4 组子检索，10 篇 + 3 篇公共文章
```

```jsonc
{"code":0,"message":"success","data":{"traceId":"...","searches":[{"query":"...","areas":[],"result":[]}],"common_articles":[],"effectiveScope":{"searchType":["policy"]},"policyFiles":[],"recommendationItems":[],"knowledgeBase":[]}}  // 成功空结果：所有 searches[].result 与 common_articles 均为空，属正常无匹配
```

```jsonc
{"error":{"code":"resource_not_found","message":"service configuration not found","details":null,"trace_id":null}}  // HTTP 404：serviceId 不存在
```

## 第四章 参数说明

### 4.1 请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| serviceId |  | string | 否 | 服务配置 ID（1–64 字符）。实测已可不传：省略时使用管理员设置的启用默认服务；未配置默认服务时返回 503，不自动改选；显式传入不存在的服务返回 404 resource_not_found，且不回退其他服务。 |
| query | 北京住房公积金租房提取条件 | string | 是 | 检索问题，1–10000 字符，去除首尾空白后不得为空。深度搜索由模型生成实际子查询，不保证等于 searches[].query。 |
| traceId |  | string | 否 | 调用链标识（1–64 字符，仅 ASCII 字母、数字及下划线、点、冒号、短横线）。省略时服务端自动生成；同一 ID 重复调用返回 409 conflict，不返回旧结果。 |
| batchId |  | string | 否 | 批次标识（1–64 字符），用于归组运行记录，允许重复；仅在流式事件中回传，同步结果不返回。 |
| searchType | ["policy", "govSite"] | array | 否 | 搜索类型，可多选：policy（政策）/ affair（事项）/ govSite（政府网站）/ qa（问答）/ private（私域）。省略时使用服务配置（默认前四项）。 |
| searchChannel | ["webSearch"] | array | 否 | 动态搜索渠道，可多选：govSearch（政务搜索）/ webSearch（互联网）/ wxSearch（微信）。省略时默认三项全选；传空数组 [] 显式关闭全部动态渠道。 |
| answerGroupNames | ["深知全国库"] | array | 否 | 子库名称数组（非空）。省略时使用服务配置，无默认库时不向下游指定。 |
| menuIds | [111, 112] | array | 否 | 目录 ID 数组（非空，数字 ID 须写为字符串）。省略时使用服务配置。 |
| policyLabels | ["政策/行业标签/金融监管行业"] | array | 否 | 政策标签完整路径数组（非空），多个按 AND 处理。省略时使用服务配置。 |
| searchSourceId | 21290 | string | 否 | 来源 ID，多个用英文逗号分隔（如 "01,02"），总长不超过 10000。 |
| searchSourceUrl | https://www.beijing.gov.cn,https://www.gov.cn | string | 否 | 来源 URL，多个用英文逗号分隔，每项须为绝对 HTTP(S) URL 且不含空白。 |
| service_area | ["北京"] | array | 否 | 检索地域，须恰好包含一个非空地域（如 ["深圳市"]）。省略时使用兼容字段 areas；两者均未传时由可信搜索处理默认地域。 |
| eff_time | ["2024年"] | array | 否 | 参考时间，须恰好包含一个；支持 YYYY / YYYY-MM / YYYY-MM-DD 及中文年月日。省略时使用兼容字段 consultation_date，均未传时取运行当天（Asia/Shanghai）。 |
| queryTopArea | false | boolean | 否 | 是否查询上级地域。省略时使用服务配置（默认 true）。 |
| validityFilter | true | boolean | 否 | 是否执行可信搜索的时效判断。省略时使用服务配置（默认 true）。传 false 不代表关闭所有日期相关排序。 |
| searchGranularity | PROVISION | string | 否 | 检索粒度：POLICY（政策级）/ PROVISION（条款级）。省略时使用服务配置（默认 PROVISION）。 |
| segmentCount | 8 | integer | 否 | 单次可信搜索的每篇文章最大段落数（1–100）。省略时使用服务配置（默认 4）；不限制跨轮聚合后的段落总数。 |
| MaterialLength | 25000 | integer | 否 | 单次可信搜索的材料字符限制（1–1000000）。省略时使用服务配置（默认 25000）。注意字段名首字母为大写 M。 |
| simplified | false | boolean | 否 | 是否启用可信搜索的冗余精炼。省略时使用服务配置（默认 true）。 |
| returnMd5 | false | boolean | 否 | 最终结果是否显示指纹字段。省略时按 responseFormat 决定（pretty 隐藏，all 保留）。仅影响展示，不影响内部去重。 |
| dataAuthority | false | boolean | 否 | 是否展示数据权威性（默认 false）。显式 true 时输出中文字段「数据权威性」，不输出英文 dataAuthority。仅影响展示。 |
| return_full_content | false | boolean | 否 | 最终文章是否展示全文（默认 true）。传 false 会递归移除 writtenText 与全文，但保留反思选中的段落正文。 |
| policy | true | boolean | 否 | 是否展示政策文件清单 policyFiles（默认 true）。不控制是否检索文件类型——与 searchType 中的 policy 含义不同。 |
| item | true | boolean | 否 | 是否展示事项办理清单 recommendationItems（默认 true）。不控制是否检索事项类型——与 searchType 中的 affair 含义不同。 |
| knowBase | false | boolean | 否 | 是否展示知识专库链接 knowledgeBase（默认 false；传 false 时返回空数组）。 |
| responseFormat |  | string | 否 | 响应格式 pretty / all（默认 pretty）。pretty 递归移除名称以 detail、detail_map 结尾的内部字段并隐藏指纹。 |
| request_metadata |  | object | 否 | 附加业务元数据（默认空对象），写入运行记录，不出现在成功结果中，也不用于过滤搜索范围。 |

### 4.2 参数使用说明

> serviceId 已改为可选：省略时使用管理员设置的启用默认服务；未配置默认服务时返回 503，不自动改选；实测不传即可成功调用，仅在需要固定某个服务配置时才显式传入；返回结果没有顶层「检索文章」字段——最终材料 = 各 searches[].result 合并 + common_articles；公共文章同样是最终材料，不可遗漏；searches 为实际执行过的初始及补充检索分组，单次调用内部可能多轮子检索，不能只读取第一个分组；traceId 是追踪标识而非幂等键：同值重复调用返回 409 conflict，且不会返回旧结果；先确认原请求结果，确需重新调用时使用新 traceId，可能再次计量；内部多轮检索通常在 20–60 秒完成（实测 39 秒），建议客户端超时设置 ≥ 300 秒；成功即计量（含空结果）。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| code | 0 | Integer | 是 | 业务状态码（0 成功） |
| message | success | String | 是 | 响应说明 |
| data | { … } | Object | 是 | 业务数据体 |
| data.traceId | 3196701c504b47268649dcb0b5de0b12 | String | 是 | 链路追踪 ID |
| data.searches | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searches[].query | 深圳市公共租赁住房申请需要满足哪些基本条件？ | String | 是 | 子检索使用的检索文本 |
| data.searches[].areas | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searches[].result | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searches[].result[].文章标题 | 国务院关于推行常住地提供基本公共服务的实施意见 | String | 是 | 文章标题 |
| data.searches[].result[].源网址 | http://wsjkj.zunyi.gov.cn/zwgk/202606/t2… | String | 是 | 原文链接 |
| data.searches[].result[].数据源 | 河南省周口市沈丘县人民政府门户网站 | String | 是 | 数据源名称 |
| data.searches[].result[].发布日期 | 2026年05月18日 | String | 是 | 发布日期 |
| data.searches[].result[].发布日期可信度 | 高 | String | 是 | 高/较高/中/低 |
| data.searches[].result[].地域 | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searches[].result[].文章Id | 49e02965f21a6e3ca49bf61d56cbfbb9 | String | 是 | 文章加密稳定 ID |
| data.searches[].result[].文章类型 | policy | String | 是 | policy/affair/govSite/qa/private |
| data.searches[].result[].文件标签 | [ … ] | Array | 是 | DT 多级标签 |
| data.searches[].result[].发布或实施机构 | 国务院 | String | 是 | 发布/实施机关（多个机关以 ## 分隔） |
| data.searches[].result[].办理地域 | 中国 | String | 是 | 本次检索采用的地域 |
| data.searches[].result[].screenShotPath | https://attach.dknowc.cn/snapshot/A/da/0… | String | 条件 | 原文截图地址；条件必返：部分检索结果无原文截图，取不到时不得视为异常 |
| data.searches[].result[].文件总字数 | 3697 | Integer | 是 | 正文字符总数 |
| data.searches[].result[].发文字号 | 国发〔2026〕11号 | String | 是 | 发文字号（部分文件可能为空） |
| data.searches[].result[].生效日期 | 2026-05-18 | String | 是 | 生效日期 |
| data.searches[].result[].段落 | [ … ] | Array | 是 | 段落数组 |
| data.searches[].result[].段落[].id | 1 | Integer | 是 | 段落序号 |
| data.searches[].result[].段落[].内容 | （二）扩大公租房保障范围。推动更多城市将稳定就业居住的未落户常住人口家庭纳入… | String | 是 | 段落正文 |
| data.searches[].result[].段落[].标题 | 一、 重点任务 > （二） 扩大公租房保障范围 | String | 是 | 段落标题 |
| data.searches[].result[].段落[].contentSource | MAIN_TEXT | String | 是 | MAIN_TEXT 正文 / ATTACHMENT 附件 |
| data.searches[].result[].段落[].匹配等级 | 部分匹配（P） | String | 是 | S 匹配/I 包含匹配/P 部分匹配/R 相关（012 特有） |
| data.common_articles | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.common_articles[].文章标题 | 住房城乡建设部关于发布行业标准《公共租赁住房运行管理标准》的公告 | String | 是 | 文章标题 |
| data.common_articles[].源网址 | https://www.mohurd.gov.cn/gongkai/zhengc… | String | 是 | 原文链接 |
| data.common_articles[].数据源 | 国家公积金中心（住建部）政策 | String | 是 | 数据源名称 |
| data.common_articles[].发布日期 | 2018年11月01日 | String | 是 | 发布日期 |
| data.common_articles[].发布日期可信度 | 高 | String | 是 | 高/较高/中/低 |
| data.common_articles[].地域 | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.common_articles[].文章Id | a2a07aee5e12d30b5ae10504b4b14499 | String | 是 | 文章加密稳定 ID |
| data.common_articles[].文章类型 | policy | String | 是 | policy/affair/govSite/qa/private |
| data.common_articles[].文件标签 | [ … ] | Array | 是 | DT 多级标签 |
| data.common_articles[].发布或实施机构 | 住房和城乡建设部 | String | 是 | 发布/实施机关 |
| data.common_articles[].办理地域 | 中国 | String | 是 | 本次检索采用的地域 |
| data.common_articles[].文件总字数 | 165 | Integer | 是 | 正文字符总数 |
| data.common_articles[].生效日期 | 2018-11-01 | String | 是 | 生效日期 |
| data.common_articles[].段落 | [ … ] | Array | 是 | 段落数组 |
| data.common_articles[].段落[].id | 1 | Integer | 是 | 段落序号 |
| data.common_articles[].段落[].内容 | 4.2 准入条件 4.2.1 公共租赁住房准入条件宜根据地区住房情况、人口流动、… | String | 是 | 段落正文 |
| data.common_articles[].段落[].contentSource | MAIN_TEXT | String | 是 | MAIN_TEXT 正文 / ATTACHMENT 附件 |
| data.common_articles[].段落[].匹配等级 | 包含匹配（I） | String | 是 | S 匹配/I 包含匹配/P 部分匹配/R 相关（012 特有） |
| data.effectiveScope | { … } | Object | 是 | 嵌套对象，见子字段 |
| data.effectiveScope.searchType | [ … ] | Array | 是 | 材料类型（policy/govSite） |
| data.effectiveScope.searchChannel | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.effectiveScope.answerGroupNames | — | — | 条件 | 本次生效的子库 |
| data.effectiveScope.menuIds | — | — | 条件 | 本次生效的目录 ID |
| data.effectiveScope.policyLabels | — | — | 条件 | 本次生效的政策标签 |
| data.effectiveScope.searchSourceId | — | — | 条件 | 搜索源 ID |
| data.effectiveScope.searchSourceUrl | — | — | 条件 | 搜索源网址 |
| data.effectiveScope.service_area | — | — | 条件 | 办理地域 |
| data.effectiveScope.eff_time | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.effectiveScope.queryTopArea | True | Boolean | 是 | 是否同时检索上级地域 |
| data.effectiveScope.validityFilter | True | Boolean | 是 | 是否按时效过滤 |
| data.effectiveScope.downstreamDefaults | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.policyFiles | [ … ] | Array | 是 | 规范性文件清单（policy=true 时返回） |
| data.policyFiles[].title | 国务院关于推行常住地提供基本公共服务的实施意见 | String | 是 | 标题 |
| data.policyFiles[].sourceUrl | http://wsjkj.zunyi.gov.cn/zwgk/202606/t2… | String | 是 | 原始来源网址 |
| data.policyFiles[].createDate | 2026年05月18日 | String | 是 | 文件创建日期 |
| data.policyFiles[].createDateReliability | 高 | String | 是 | 创建日期可信度 |
| data.policyFiles[].fullContent | — | — | 条件 | 文件全文（full_content=true 时返回） |
| data.recommendationItems | [ … ] | Array | 是 | 事项条目数组 |
| data.knowledgeBase | [ … ] | Array | 是 | 嵌套对象，见子字段 |

注：共 1 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空，类型及是否返回以实际响应为准。

### 5.2 成功返回示例

```jsonc
{"code":0,"message":"success","data":{"traceId":"3196701c504b47268649dcb0b5de0b12","searches":[{"query":"深圳市公共租赁住房申请需要满足哪些基本条件？","areas":[],"result":[{"文章标题":"国务院关于推行常住地提供基本公共服务的实施意见","源网址":"http://www.gov.cn/..."}]}],"common_articles":[{"文章标题":"公共租赁住房申请规定","源网址":"https://..."}],"effectiveScope":{"searchType":["policy"],"service_area":[],"eff_time":["2026-11-09"]},"policyFiles":[{"articleId":"...","title":"...","sourceUrl":"..."}],"recommendationItems":[],"knowledgeBase":[]}}  // 实测 2026-11-09：4 组子检索，10 篇 + 3 篇公共文章
```

### 5.3 空结果返回示例

```jsonc
{"code":0,"message":"success","data":{"traceId":"...","searches":[{"query":"...","areas":[],"result":[]}],"common_articles":[],"effectiveScope":{"searchType":["policy"]},"policyFiles":[],"recommendationItems":[],"knowledgeBase":[]}}  // 成功空结果：所有 searches[].result 与 common_articles 均为空，属正常无匹配
```

## 第六章 调用示例

```bash
curl --connect-timeout 10 --max-time 300 -X POST 'https://open.dknowc.cn/open-api/maas/reflect-search/v1/search' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "query": "深圳市公共租赁住房申请需要满足哪些基本条件？"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/reflect-search/v1/search",
    headers={"api-key": "sk-你的KEY"},
    json={
      "query": "深圳市公共租赁住房申请需要满足哪些基本条件？"
    },
    timeout=(10, 300),
)
resp.raise_for_status()
print(resp.json())
```

```jsonc
{"code":0,"message":"success","data":{"traceId":"3196701c504b47268649dcb0b5de0b12","searches":[{"query":"深圳市公共租赁住房申请需要满足哪些基本条件？","areas":[],"result":[{"文章标题":"国务院关于推行常住地提供基本公共服务的实施意见","源网址":"http://www.gov.cn/..."}]}],"common_articles":[{"文章标题":"公共租赁住房申请规定","源网址":"https://..."}],"effectiveScope":{"searchType":["policy"],"service_area":[],"eff_time":["2026-11-09"]},"policyFiles":[{"articleId":"...","title":"...","sourceUrl":"..."}],"recommendationItems":[],"knowledgeBase":[]}}  // 实测 2026-11-09：4 组子检索，10 篇 + 3 篇公共文章
```

```jsonc
{"code":0,"message":"success","data":{"traceId":"...","searches":[{"query":"...","areas":[],"result":[]}],"common_articles":[],"effectiveScope":{"searchType":["policy"]},"policyFiles":[],"recommendationItems":[],"knowledgeBase":[]}}  // 成功空结果：所有 searches[].result 与 common_articles 均为空，属正常无匹配
```

```jsonc
{"error":{"code":"resource_not_found","message":"service configuration not found","details":null,"trace_id":null}}  // HTTP 404：serviceId 不存在
```

## 第七章 错误说明

### 7.1 业务错误

| 场景 | 返回 | 处理建议 |
|---|---|---|
| serviceId 不存在 | HTTP 404 resource_not_found | 省略 serviceId 使用默认服务，或向部署方确认配置 |
| traceId 重复 | HTTP 409 conflict | 换一个新的 traceId 重发；不会返回旧结果 |
| 参数为空/格式错误 | HTTP 422 request_validation_failed | 按 details.location 修正字段 |
| 鉴权失败 | HTTP 401 | 检查 api-key 是否置于请求头 |

### 7.2 HTTP 状态码

| 状态码 | 说明 | 处理建议 |
|---|---|---|
| 200 | 状态正常，从结构体读取内容即可（业务成败仍需校验业务码） | — |
| 401 | 身份校验失败，签名验证失败，缺少授权参数 | 检查 api-key 是否正确、是否置于请求头 |
| 403 | 身份校验成功，对请求的接口无权限 | 确认 Key 类型与接口匹配 |
| 429 | 服务器繁忙 / 触发限流 / 余额不足 | 勿重试；实名认证领积分或稍后再试 |
| 500 | 服务异常 | 先核查上次调用结果，持续失败联系平台支持 |


---

## 平台计量说明

本批四个端点成功调用目录价为1000积分/次，成功空结果同样按1000积分计量；500积分空结果档未启用。账户免计费策略另计，实际收费以调用时有效配置和账单为准。流式当前按通用传输完成规则计量，尚不能完整识别所有业务终态；客户端仍须按本文业务终态判定成功。不要自动重试超时、未知结果或已完成请求。
