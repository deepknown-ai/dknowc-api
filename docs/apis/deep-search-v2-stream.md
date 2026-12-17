# 深度搜索 V2（流式）

> 深知 MaaS 对外接口文档 · 产品侧维护（2026-11-09 自线上开发生成站同步）。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md)

## 第一章 文档介绍

### 1.1 阅读指南

> 本文档面向需要接入「深度搜索 V2（流式）」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。调用前准备：在深知智能 MaaS 服务系统获取账户级 GLOBAL Key（sk- 开头），无需创建应用。建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

> 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。按次计量：已判定失败的调用不计量；流式计量边界见平台计量说明；本接口未承诺幂等，重复调用可能重复计量，失败后不要盲目重试。凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

深度搜索 V2 的 SSE 版本：以 data: 事件推送阶段进度（查询/检索/分析/查证/检索完成），done 事件携带完整最终结果。SSE 推送的是阶段进度，不是答案 token；只有 type=done、code=0 且 data 有效才表示成功。

> 接口地址

**接口地址**：`POST https://open.dknowc.cn/open-api/maas/deep-search/v1/search-stream`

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
curl -N --connect-timeout 10 --max-time 660 -X POST 'https://open.dknowc.cn/open-api/maas/deep-search/v1/search-stream' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "query": "北京市住房公积金租房提取需要什么条件？"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/deep-search/v1/search-stream",
    headers={"api-key": "sk-你的KEY"},
    json={
      "query": "北京市住房公积金租房提取需要什么条件？"
    },
    stream=True,
    timeout=(10, 660),
)
resp.raise_for_status()
resp.encoding = "utf-8"
# SSE 按行读取；业务成功还需核对本文规定的 done 终态。
for line in resp.iter_lines(decode_unicode=True):
    if line:
        print(line)
```

```jsonc
data:{"type":"done","code":0,"message":"success","data":{"traceId":"auto-6c5146b665984ce5","用户问题":"北京市住房公积金租房提取需要什么条件？","文章数量":37,"检索文章":[...],"searches":[...],"common_articles":[],"effectiveScope":{"searchType":["policy"]},"warnings":["[V2输出] 4 项附加资料缺少唯一无冲突的关联依据，已跳过"],"references":[],"policyFiles":[...],"recommendationItems":[],"knowledgeBase":[]}}
```

```jsonc
data:{"type":"done","code":0,"message":"success","data":{"检索文章":[],"searches":[],"common_articles":[]}}
```

```jsonc
event:error
data:{"code":42201,"message":"请求参数校验失败","data":{"errors":[{"type":"missing","loc":["body","query"],"msg":"Field required","input":{}}]}}
```
> 说明：`event:error` 是错误帧（本条为参数校验失败，实测 2026-12-11 15:23:56）；`data` 行可直接 `JSON.parse`，注释不进代码块。

## 第四章 参数说明

### 4.1 请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| query | 北京住房公积金租房提取条件 | string | 是 | 检索问题，1–10000 字符，去除首尾空白后不得为空。深度搜索由模型生成实际子查询，不保证等于 searches[].query。 |
| traceId |  | string | 否 | 调用链标识（1–64 字符，仅 ASCII 字母、数字及下划线、点、冒号、短横线）。省略时服务端自动生成；同一 ID 重复调用返回 409 conflict，不返回旧结果。 |
| serviceId |  | string | 否 | 已启用的服务配置 ID。省略、null 或空串时优先使用管理端默认服务；无默认服务时才选择创建时间最早的启用服务；默认服务被禁用时返回 40301，不自动改选；显式指定后不回退其他服务。该字段不去除首尾空白。 |
| areas |  | array | 否 | 原有地域兜底字段，只补模型生成查询的空地域，不覆盖已有地域。与 service_area 同时提供非空值时必须一致。 |
| searchType | ["policy", "govSite"] | array | 否 | 搜索类型，可多选：policy / affair / govSite / qa / private。省略时使用服务有效类型。 |
| searchChannel | ["webSearch"] | array | 否 | 动态渠道，可选 govSearch / webSearch / wxSearch。显式传空数组 [] 关闭动态分支取数，但不关闭专业库。 |
| answerGroupNames | ["深知全国库"] | array | 否 | 非空子库名称数组；库的存在性、权限及各渠道支持由接入点判断。 |
| menuIds | [111, 112] | array | 否 | 非空目录 ID 数组；数字 ID 须写为字符串。 |
| policyLabels | ["政策/行业标签/金融监管行业"] | array | 否 | 非空完整标签路径数组；多值按 AND 语义。 |
| searchSourceId | 21290 | string | 否 | 非空来源 ID，多个以英文逗号分隔（如 "01,02"），不接受数组替代。 |
| searchSourceUrl | https://www.beijing.gov.cn,https://www.gov.cn | string | 否 | 非空 HTTP(S) URL，多个以英文逗号分隔。与有效动态渠道中的 webSearch 组合时会被前置拒绝（42201）。 |
| service_area | ["北京"] | array | 否 | 仅一个非空地域（如 ["广州市"]）；固定所有实际检索及查证的取数地域，优先于模型生成的地域。 |
| eff_time | ["2024年"] | array | 否 | 仅一个真实有效日期；支持 YYYY / YYYY-MM / YYYY-MM-DD 并保留精度，全部轮次沿用。 |
| queryTopArea | false | boolean | 否 | 是否同时查询上级地域，执行语义由上游实现；未配置时不自行补默认值。 |
| validityFilter | true | boolean | 否 | 上游有效性过滤；显式 false 仍会发送，不表示关闭所有日期加权。 |
| searchGranularity | PROVISION | string | 否 | 检索粒度：POLICY（政策级）/ PROVISION（条款级），控制上游检索粒度，不改变本地去重规则。 |
| segmentCount | 8 | integer | 否 | 正整数；每次上游调用的每篇文章最大段落数，无覆盖时通常为 4。 |
| MaterialLength | 25000 | integer | 否 | 正整数；每次上游调用的材料字符预算，不是跨轮输出总字符数或响应字节限制。 |
| simplified | false | boolean | 否 | 控制上游精炼；省略时保留各分支原有实际默认。 |
| filterPara | true | boolean | 否 | 兼容字段。实际由引擎决定：首轮 false，后续检索及查证 true；effectiveScope 中固定回显 engine: step > 0。 |
| policy | true | boolean | 否 | 严格 boolean。true 返回与最终材料可靠关联的 policyFiles，false 返回空数组。默认 false。 |
| item | true | boolean | 否 | 严格 boolean。true 返回与最终材料可靠关联的 recommendationItems，false 返回空数组。默认 false。 |
| return_full_content | false | boolean | 否 | 严格 boolean。false 会递归移除文章与清单中的 writtenText、全文，段落「内容」保留。 |
| knowBase | false | boolean | 否 | 严格 boolean。true 保留知识专库链接并汇总为顶层 knowledgeBase；false 递归隐藏，顶层返回空数组。默认 false。 |
| returnMd5 | false | boolean | 否 | 严格 boolean。true 保留 artMd5、parMd5；false 递归隐藏指纹。默认 false。 |
| dataAuthority | false | boolean | 否 | 严格 boolean。true 将权威性仅以中文「数据权威性」输出；false 隐藏中英文权威性字段。默认 false。 |

### 4.2 参数使用说明

> 只有 type=done、code=0 且 data 有效才表示成功，progress 事件仅用于展示阶段进度，不是答案 token；帧格式为 data: <一行 JSON>，**普通事件**的事件类型在 data 的 type 字段中（**错误帧例外**：以 SSE `event:error` 帧下发，见第七章）；done.data 与同步接口的 data 结构一致，最终材料同样读 data.检索文章；参数或校验失败（参数、服务、配置）同样以 HTTP 200 + SSE 的 `event:error` 帧返回（`data` 为错误 JSON），HTTP 层恒为 200，须解析 SSE 事件判断成败；流内失败（50110/50001）的帧形态**本轮未实测**（两次尝试均进入正常流）；旧文档写作 `data.type=error`，未验证，按兼容处理；客户端断开后不能假定下游工作已停止，重新发送会重新执行搜索。

> 流式 done 事件仅在 returnMd5=true 时返回 references 指纹数组；默认 false 时 references 为空数组，不能据此判断有无材料，应检查最终结果的 data.检索文章 等字段。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| type | done | String | 是 | 事件类型（done = 最终结果事件） |
| code | 0 | Integer | 是 | 业务状态码（0 成功） |
| message | success | String | 是 | 响应说明 |
| data | { … } | Object | 是 | 业务数据体 |
| data.traceId | auto-f70f1ed3b6004710 | String | 是 | 链路追踪 ID |
| data.用户问题 | 北京市住房公积金租房提取需要什么条件？ | String | 是 | 本次使用的检索文本 |
| data.文章数量 | 30 | Integer | 是 | 最终返回的文章数量 |
| data.检索文章 | [ … ] | Array | 是 | 文章数组（经模型/过滤处理后的最终结果） |
| data.检索文章[].文章Id | c5bcbccab1afe50d78e35d2b57f8aad0 | String | 是 | 文章加密稳定 ID |
| data.检索文章[].文章类型 | policy | String | 是 | policy/affair/govSite/qa/private |
| data.检索文章[].文件标签 | [ … ] | Array | 是 | DT 多级标签 |
| data.检索文章[].文章标题 | 关于进一步扩大提取住房公积金直付房租业务试点范围的通知 | String | 是 | 文章标题 |
| data.检索文章[].发布或实施机构 | 北京住房公积金管理中心（北京市住房资金管理中心） | String | 是 | 发布/实施机关（多个机关以 ## 分隔） |
| data.检索文章[].办理地域 | 北京市 | String | 是 | 本次检索采用的地域 |
| data.检索文章[].发布日期 | 2025年07月15日 | String | 是 | 发布日期 |
| data.检索文章[].发布日期可信度 | 高 | String | 是 | 高/较高/中/低 |
| data.检索文章[].源网址 | https://www.beijing.gov.cn/zhengce/zheng… | String | 是 | 原文链接 |
| data.检索文章[].artMd5 | 532b09df0750dcae40f71dd11798eea4 | String | 是 | 文章内容指纹（returnMd5=true 时返回） |
| data.检索文章[].发文字号 | 京房公积金发〔2025〕31号 | String | 是 | 发文字号 |
| data.检索文章[].生效日期 | 2025-07-15 | String | 是 | 生效日期 |
| data.检索文章[].段落 | [ … ] | Array | 是 | 段落数组 |
| data.检索文章[].段落[].id | 1 | Integer | 是 | 段落序号 |
| data.检索文章[].段落[].标题 | 表格 | String | 是 | 段落标题 |
| data.检索文章[].段落[].内容 | <table> <tbody> <tr> <td>序号</td> … | String | 是 | 段落正文 |
| data.检索文章[].段落[].contentSource | MAIN_TEXT | String | 是 | MAIN_TEXT 正文 / ATTACHMENT 附件 |
| data.检索文章[].段落[].parMd5 | 98e47681caf40ee5107a170cc8ef73bb | String | 是 | 段落内容指纹 |
| data.检索文章[].段落[].匹配等级 | 部分匹配（P） | String | 是 | S 匹配/I 包含匹配/P 部分匹配/R 相关（012 特有） |
| data.searches | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searches[].query | 北京市住房公积金租房提取需要什么条件 | String | 是 | 子检索使用的检索文本 |
| data.searches[].areas | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searches[].result | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searches[].result[].文章Id | c5bcbccab1afe50d78e35d2b57f8aad0 | String | 是 | 文章加密稳定 ID |
| data.searches[].result[].文章类型 | policy | String | 是 | policy/affair/govSite/qa/private |
| data.searches[].result[].文件标签 | [ … ] | Array | 是 | DT 多级标签 |
| data.searches[].result[].文章标题 | 关于进一步扩大提取住房公积金直付房租业务试点范围的通知 | String | 是 | 文章标题 |
| data.searches[].result[].发布或实施机构 | 北京住房公积金管理中心（北京市住房资金管理中心） | String | 是 | 发布/实施机关（多个机关以 ## 分隔） |
| data.searches[].result[].办理地域 | 北京市 | String | 是 | 本次检索采用的地域 |
| data.searches[].result[].发布日期 | 2025年07月15日 | String | 是 | 发布日期 |
| data.searches[].result[].发布日期可信度 | 高 | String | 是 | 高/较高/中/低 |
| data.searches[].result[].源网址 | https://www.beijing.gov.cn/zhengce/zheng… | String | 是 | 原文链接 |
| data.searches[].result[].artMd5 | 532b09df0750dcae40f71dd11798eea4 | String | 是 | 文章内容指纹（returnMd5=true 时返回） |
| data.searches[].result[].发文字号 | 京房公积金发〔2025〕31号 | String | 是 | 发文字号（部分文件可能为空） |
| data.searches[].result[].生效日期 | 2025-07-15 | String | 是 | 生效日期 |
| data.searches[].result[].段落 | [ … ] | Array | 是 | 段落数组 |
| data.searches[].result[].段落[].id | 1 | Integer | 是 | 段落序号 |
| data.searches[].result[].段落[].标题 | 表格 | String | 是 | 段落标题 |
| data.searches[].result[].段落[].内容 | <table> <tbody> <tr> <td>序号</td> … | String | 是 | 段落正文 |
| data.searches[].result[].段落[].contentSource | MAIN_TEXT | String | 是 | MAIN_TEXT 正文 / ATTACHMENT 附件 |
| data.searches[].result[].段落[].parMd5 | 98e47681caf40ee5107a170cc8ef73bb | String | 是 | 段落内容指纹 |
| data.searches[].result[].段落[].匹配等级 | 部分匹配（P） | String | 是 | S 匹配/I 包含匹配/P 部分匹配/R 相关（012 特有） |
| data.effectiveScope | { … } | Object | 是 | 嵌套对象，见子字段 |
| data.effectiveScope.searchType | [ … ] | Array | 是 | 材料类型（policy/govSite） |
| data.effectiveScope.downstreamDefaults | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.effectiveScope.filterPara | engine: step > 0 | String | 是 | 是否按段落过滤（P/R 级） |
| data.effectiveScope.branches | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.effectiveScope.branches[].node | search | String | 是 | 检索分支节点 |
| data.effectiveScope.branches[].query | 北京市住房公积金租房提取需要什么条件 | String | 是 | 子检索使用的检索文本 |
| data.effectiveScope.branches[].skipped | False | Boolean | 是 | 该分支是否跳过 |
| data.effectiveScope.branches[].searchType | [ … ] | Array | 是 | 材料类型（policy/govSite） |
| data.effectiveScope.branches[].service_area | [ … ] | Array | 是 | 办理地域 |
| data.stopReason | sufficient | String | 是 | 检索停止原因 |
| data.warnings | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searchStatus | [ … ] | Array | 是 | 各分支检索过程状态 |
| data.searchStatus[].node | search | String | 是 | 检索分支节点 |
| data.searchStatus[].query | 北京市住房公积金租房提取需要什么条件 | String | 是 | 子检索使用的检索文本 |
| data.searchStatus[].areas | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searchStatus[].branch | search | String | 是 | 所属分支 |
| data.searchStatus[].round | 1 | Integer | 是 | 检索轮次 |
| data.searchStatus[].status | ok | String | 是 | 过程状态 |
| data.searchStatus[].article_count | 15 | Integer | 是 | 该分支文章数 |
| data.searchStatus[].reliable_article_count | 15 | Integer | 是 | 其中可信文章数 |
| data.references | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.咨询日期 | 2026-11-12 | String | 是 | 参考时间 |
| data.办理地域 | 北京市 | String | 是 | 本次检索采用的地域 |
| data.knowledgeBase | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.policyFiles | [ … ] | Array | 是 | 规范性文件清单（policy=true 时返回） |
| data.recommendationItems | [ … ] | Array | 是 | 事项条目数组 |
| data.检索文章[].段落[].备注 |  | String | 是 | 备注 |
| data.searches[].result[].段落[].备注 |  | String | 是 | 备注 |
| data.policyFiles[].title | 关于进一步扩大提取住房公积金直付房租业务试点范围的通知 | String | 是 | 标题 |
| data.policyFiles[].sourceUrl | https://www.beijing.gov.cn/zhengce/zheng… | String | 是 | 原始来源网址 |
| data.policyFiles[].createDate | 2025年07月15日 | String | 是 | — |
| data.policyFiles[].createDateReliability | 高 | String | 是 | — |
| data.policyFiles[].fullContent | — | — | 条件 | — |

注：共 1 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空，类型及是否返回以实际响应为准。

### 5.2 成功返回示例

```jsonc
data:{"type":"done","code":0,"message":"success","data":{"traceId":"auto-6c5146b665984ce5","用户问题":"北京市住房公积金租房提取需要什么条件？","文章数量":37,"检索文章":[...],"searches":[...],"common_articles":[],"effectiveScope":{"searchType":["policy"]},"warnings":["[V2输出] 4 项附加资料缺少唯一无冲突的关联依据，已跳过"],"references":[],"policyFiles":[...],"recommendationItems":[],"knowledgeBase":[]}}
```

### 5.3 空结果返回示例

```jsonc
data:{"type":"done","code":0,"message":"success","data":{"检索文章":[],"searches":[],"common_articles":[]}}
```

## 第六章 调用示例

```bash
curl -N --connect-timeout 10 --max-time 660 -X POST 'https://open.dknowc.cn/open-api/maas/deep-search/v1/search-stream' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "query": "北京市住房公积金租房提取需要什么条件？"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/deep-search/v1/search-stream",
    headers={"api-key": "sk-你的KEY"},
    json={
      "query": "北京市住房公积金租房提取需要什么条件？"
    },
    stream=True,
    timeout=(10, 660),
)
resp.raise_for_status()
resp.encoding = "utf-8"
# SSE 按行读取；业务成功还需核对本文规定的 done 终态。
for line in resp.iter_lines(decode_unicode=True):
    if line:
        print(line)
```

```jsonc
data:{"type":"done","code":0,"message":"success","data":{"traceId":"auto-6c5146b665984ce5","用户问题":"北京市住房公积金租房提取需要什么条件？","文章数量":37,"检索文章":[...],"searches":[...],"common_articles":[],"effectiveScope":{"searchType":["policy"]},"warnings":["[V2输出] 4 项附加资料缺少唯一无冲突的关联依据，已跳过"],"references":[],"policyFiles":[...],"recommendationItems":[],"knowledgeBase":[]}}
```

```jsonc
data:{"type":"done","code":0,"message":"success","data":{"检索文章":[],"searches":[],"common_articles":[]}}
```

```jsonc
event:error
data:{"code":42201,"message":"请求参数校验失败","data":{"errors":[{"type":"missing","loc":["body","query"],"msg":"Field required","input":{}}]}}
```
> 说明：`event:error` 是错误帧（本条为参数校验失败，实测 2026-12-11 15:23:56）；`data` 行可直接 `JSON.parse`，注释不进代码块。

## 第七章 错误说明

### 7.1 业务错误

| 场景 | 返回 | 处理建议 |
|---|---|---|
| 无启用服务 | code 40001 | 联系部署方确认服务配置已启用 |
| 流内执行失败 | 历史文档记录为 SSE event:error（50110 / 50001）**（帧形态本轮未实测）** | 保留 traceId 联系维护方 |
| 只收到 progress 后断流 | 未收到 done 或 error | 结果未知，保留 traceId 核查，不自动重试 |
| 鉴权失败 | HTTP 401 | 检查 api-key 是否置于请求头 |


> **错误形态对照（同步 / 流式 × 深搜 V2 / 反思搜索）**：同一个「参数校验失败」在两条产品线上表达不同，跨线复用代码时按此表判断，不要只用 HTTP 码或只认一种事件名。

| 场景 | 深搜 V2 · 同步 | 反思搜索 · 同步 | 深搜 V2 · 流式 | 反思搜索 · 流式 |
|---|---|---|---|---|
| 参数/校验失败（如空白 `query`） | HTTP 200 + `code 42201`（`data.errors[]` 给 `loc`/`msg`） | HTTP 422 + `request_validation_failed`（`details.location`） | HTTP 200 + 流内 `event:error`（`data:{"code":…,"message":…,"data":…}`） | HTTP 200 + 流内 `event:error`（`data:{"error":{"code":…}}`） |
| 流内执行失败（50110/50001） | —（同步无此形态） | — | **未实测**（本轮只实测到参数校验失败帧；旧示例写作 `data:{"type":"error",…}`，未验证） | **未实测**（同上） |
| 断流（只收到 progress） | — | — | 未收到 `done`/`error`，结果未知 | 同左 |
| 鉴权失败 | HTTP 401 | HTTP 401 | HTTP 401 | HTTP 401 |

> **实测（2026-12-11 15:23:56，缺 `query`）**：深搜 V2 流式 → HTTP 200，帧为 `event:error` + `data:{"code":42201,"message":"请求参数校验失败","data":{"errors":[…]}}`；反思搜索流式 → HTTP 200，帧为 `event:error` + `data:{"error":{"code":"request_validation_failed",…}}`。**两族都用 `event:error` 帧，payload 结构不同**；文档旧写法 `data:{"type":"error",…}` 本轮未实测到（可能是上游旧版或直出形态）。
>
> **判别代码（兼容两种写法）**：收到 `event: error` 行即按错误处理；若没有 `event:` 行、而 `data` 里是 `{"type":"error",…}`，同样按错误处理。取错误码：深搜 V2 用 `data.code`（42201/40401/50110），反思用 `data.error.code`（如 `request_validation_failed`）。客户端必须解析帧，不能靠 HTTP 状态码单独判成败。

### 7.2 HTTP 状态码

| 状态码 | 说明 | 处理建议 |
|---|---|---|
| 200 | 状态正常，从结构体读取内容即可（业务成败仍需校验业务码） | — |
| 401 | 身份校验失败，签名验证失败，缺少授权参数 | 检查 api-key 是否正确、是否置于请求头 |
| 403 | 身份校验成功，对请求的接口无权限 | 确认 Key 类型与接口匹配 |
| 429 | 服务器繁忙 / 触发限流 / 余额不足 | 勿重试；实名认证领积分或稍后再试 |
| 500 | 服务异常 | 先核查上次调用结果，持续失败联系平台支持 |

## 平台计量说明

本批四个端点成功调用目录价为1000积分/次，成功空结果同样按1000积分计量；500积分空结果档未启用。账户免计费策略另计，实际收费以调用时有效配置和账单为准。流式当前按通用传输完成规则计量，尚不能完整识别所有业务终态；客户端仍须按本文业务终态判定成功。不要自动重试超时、未知结果或已完成请求。
