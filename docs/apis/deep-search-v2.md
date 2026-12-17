# 深度搜索 V2

> 深知 MaaS 对外接口文档 · 产品侧维护（2026-11-09 自线上开发生成站同步）。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md)

## 第一章 文档介绍

### 1.1 阅读指南

> 本文档面向需要接入「深度搜索 V2」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。调用前准备：在深知智能 MaaS 服务系统获取账户级 GLOBAL Key（sk- 开头），无需创建应用。建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

> 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。按次计量：已判定失败的调用不计量；同步接口不涉及流式计量；本接口未承诺幂等，重复调用可能重复计量，失败后不要盲目重试。凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

深度搜索 V2：执行规划、检索、反思、按需补检或查证、合并流程，返回检索材料，不生成最终答案。本接口等待整个搜索执行结束后一次性返回整理后的 JSON：同一可靠文章若出现在至少两个不同查询分组，会被提取到 common_articles 并从各 result 移除；统计最终材料应读取 data.检索文章，不能与 searches、common_articles 再相加。

> 接口地址

**接口地址**：`POST https://open.dknowc.cn/open-api/maas/deep-search/v1/search-pretty-result`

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
curl --connect-timeout 10 --max-time 660 -X POST 'https://open.dknowc.cn/open-api/maas/deep-search/v1/search-pretty-result' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "query": "深圳市公共租赁住房申请需要满足哪些基本条件？"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/deep-search/v1/search-pretty-result",
    headers={"api-key": "sk-你的KEY"},
    json={
      "query": "深圳市公共租赁住房申请需要满足哪些基本条件？"
    },
    timeout=(10, 660),
)
resp.raise_for_status()
print(resp.json())
```

```jsonc
{"code":0,"message":"success","data":{"traceId":"auto-56e691599f394827","用户问题":"深圳市公共租赁住房申请需要满足哪些基本条件？","文章数量":42,"检索文章":[{"文章标题":"关于《城市更新项目规划与设计导则》团体标准征求意见的通知","源网址":"http://www.caiec.org.cn/...","办理地域":"中国","发布日期":"2025年12月30日","段落":[{"id":1,"标题":"城市住房保障体系规划","内容":"..."}]}],"searches":[{"query":"...","areas":[],"result":[...]}],"common_articles":[...],"effectiveScope":{"searchType":["policy"]},"warnings":["[V2输出] 3 项附加资料缺少唯一无冲突的关联依据，已跳过"],"policyFiles":[...],"recommendationItems":[],"knowledgeBase":[]}}  // 实测 2026-11-09：42 篇 / 6 组子检索 / 82s
```

```jsonc
{"code":0,"message":"success","data":{"traceId":"auto-...","用户问题":"qwzxvbnm 无意义字符组合测试空结果","文章数量":0,"检索文章":[],"searches":[{"query":"...","result":[]}],"common_articles":[],"effectiveScope":{},"warnings":[],"policyFiles":[],"recommendationItems":[],"knowledgeBase":[]}}  // 实测：code=0 + 0 篇 = 成功空结果
```

```json
{"code":42201,"message":"请求参数或 V2 配置不合法","data":{"errors":[{"loc":["body"],"msg":"webSearch 不支持 searchSourceUrl 限定；请指定支持的渠道或 searchChannel=[]"}]}}
```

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

> 统计最终材料必须读 data.检索文章，不能与 searches、common_articles 再相加——公共文章已包含在「检索文章」中；code=0 且「检索文章」为空数组属于成功的空结果，不是错误；warnings 非空表示降级成功（如部分附加资料无法唯一关联），需一并展示；searchChannel 传空数组 [] 会关闭动态渠道取数，effectiveScope.branches 中对应 web_search 记录 skipped=true；searchSourceUrl 与 webSearch 组合会被前置拒绝（code 42201），需要限定来源时请指定支持的渠道或 searchChannel=[]；单次调用通常 10–90 秒（实测 9–82 秒），建议客户端超时设置 ≥ 660 秒。

> 整理结果接口不返回 references 字段；最终材料以 data.检索文章 及 common_articles 等实际结果字段为准。returnMd5 控制材料指纹，不根据 references 的有无判断是否检索到材料。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| code | 0 | Integer | 是 | 业务状态码（0 成功） |
| message | success | String | 是 | 响应说明 |
| data | { … } | Object | 是 | 业务数据体 |
| data.traceId | auto-ed8eb374af9b4af2 | String | 是 | 链路追踪 ID |
| data.用户问题 | 深圳市公共租赁住房申请需要满足哪些基本条件？ | String | 是 | 本次使用的检索文本 |
| data.文章数量 | 17 | Integer | 是 | 最终返回的文章数量 |
| data.检索文章 | [ … ] | Array | 是 | 文章数组（经模型/过滤处理后的最终结果） |
| data.检索文章[].文章Id | 62130595f588c84709ed506d41cdc934 | String | 是 | 文章加密稳定 ID |
| data.检索文章[].文章类型 | policy | String | 是 | policy/affair/govSite/qa/private |
| data.检索文章[].文件标签 | [ … ] | Array | 是 | DT 多级标签 |
| data.检索文章[].文章标题 | 深圳市民政局关于延长《深圳市社会福利机构成年孤儿安置办法》有效期的通知 | String | 是 | 文章标题 |
| data.检索文章[].发布或实施机构 | 深圳市民政局## | String | 是 | 发布/实施机关（多个机关以 ## 分隔） |
| data.检索文章[].数据源 | 深圳市规范性文件库 | String | 是 | 数据源名称 |
| data.检索文章[].办理地域 | 广东省深圳市 | String | 是 | 本次检索采用的地域 |
| data.检索文章[].发布日期 | 2024年01月15日 | String | 是 | 发布日期 |
| data.检索文章[].发布日期可信度 | 高 | String | 是 | 高/较高/中/低 |
| data.检索文章[].源网址 | http://www.sz.gov.cn/zfgb/2024/gb1318/co… | String | 是 | 原文链接 |
| data.检索文章[].知识专库链接 | https://yun.dknowc.cn/wlcb/ShenZhi-polic… | String | 是 | 知识专库链接（knowBase=true 时返回） |
| data.检索文章[].artMd5 | b114b7ecfa1bba5dc10a3f031dbbc62b | String | 是 | 文章内容指纹（returnMd5=true 时返回） |
| data.检索文章[].发文字号 | 深民规〔2019〕1号 | String | 是 | 发文字号 |
| data.检索文章[].生效日期 | 2024-01-15 | String | 是 | 生效日期 |
| data.检索文章[].失效日期 | 2027-01-14 | String | 是 | 失效日期 |
| data.检索文章[].段落 | [ … ] | Array | 是 | 段落数组 |
| data.检索文章[].段落[].id | 1 | Integer | 是 | 段落序号 |
| data.检索文章[].段落[].标题 | 第八条 申请公共租赁住房 | String | 是 | 段落标题 |
| data.检索文章[].段落[].内容 | 第八条 市、区社会福利机构应协助社会化安置的成年孤儿向市、区住房建设部门申请公共… | String | 是 | 段落正文 |
| data.检索文章[].段落[].contentSource | MAIN_TEXT | String | 是 | MAIN_TEXT 正文 / ATTACHMENT 附件 |
| data.检索文章[].段落[].parMd5 | 7678e01cb1e6e2b62fdc1bd50e19fd1c | String | 是 | 段落内容指纹 |
| data.检索文章[].数据权威性 | 权威 | String | 是 | 权威/非权威标注（dataAuthority=true 时返回） |
| data.searches | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searches[].query | 深圳市公共租赁住房申请基本条件 | String | 是 | 子检索使用的检索文本 |
| data.searches[].areas | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searches[].result | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searches[].result[].文章Id | d7413fa7f0329736d4597f89ba48f465 | String | 是 | 文章加密稳定 ID |
| data.searches[].result[].文章类型 | policy | String | 是 | policy/affair/govSite/qa/private |
| data.searches[].result[].文件标签 | [ … ] | Array | 是 | DT 多级标签 |
| data.searches[].result[].文章标题 | 深圳市保障性住房条例 | String | 是 | 文章标题 |
| data.searches[].result[].发布或实施机构 | 深圳市人民代表大会常务委员会## | String | 是 | 发布/实施机关（多个机关以 ## 分隔） |
| data.searches[].result[].数据源 | 人大网-国家法律法规数据库 | String | 是 | 数据源名称 |
| data.searches[].result[].办理地域 | 广东省深圳市 | String | 是 | 本次检索采用的地域 |
| data.searches[].result[].发布日期 | 2020年06月23日 | String | 是 | 发布日期 |
| data.searches[].result[].发布日期可信度 | 高 | String | 是 | 高/较高/中/低 |
| data.searches[].result[].源网址 | https://flk.npc.gov.cn/./detail2.html?Zm… | String | 是 | 原文链接 |
| data.searches[].result[].知识专库链接 | https://yun.dknowc.cn/wlcb/ShenZhi-polic… | String | 是 | 知识专库链接（knowBase=true 时返回） |
| data.searches[].result[].artMd5 | 4cee48b4cafd8b37b5e9506078156d5b | String | 是 | 文章内容指纹（returnMd5=true 时返回） |
| data.searches[].result[].发文字号 | 深法制〔2008〕243号 | String | 是 | 发文字号（部分文件可能为空） |
| data.searches[].result[].生效日期 | 2020-06-23 | String | 是 | 生效日期 |
| data.searches[].result[].段落 | [ … ] | Array | 是 | 段落数组 |
| data.searches[].result[].段落[].id | 1 | Integer | 是 | 段落序号 |
| data.searches[].result[].段落[].标题 | 第五章 申请条件 > 第二十一条 申请租赁保障性住房条件 > （一） 户籍条件 | String | 是 | 段落标题 |
| data.searches[].result[].段落[].内容 | （一）家庭申请的，家庭成员中至少一人具有本市户籍；单身居民申请的，应当具有本市户… | String | 是 | 段落正文 |
| data.searches[].result[].段落[].contentSource | MAIN_TEXT | String | 是 | MAIN_TEXT 正文 / ATTACHMENT 附件 |
| data.searches[].result[].段落[].parMd5 | 1f89028ac2d8e165ea8ce26955af7920 | String | 是 | 段落内容指纹 |
| data.searches[].result[].段落[].匹配等级 | 包含匹配（I） | String | 是 | S 匹配/I 包含匹配/P 部分匹配/R 相关（012 特有） |
| data.searches[].result[].数据权威性 | 权威 | String | 是 | 权威/非权威标注（dataAuthority=true 时返回） |
| data.knowledgeBase | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.effectiveScope | { … } | Object | 是 | 嵌套对象，见子字段 |
| data.effectiveScope.searchType | [ … ] | Array | 是 | 材料类型（policy/govSite） |
| data.effectiveScope.downstreamDefaults | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.effectiveScope.filterPara | engine: step > 0 | String | 是 | 是否按段落过滤（P/R 级） |
| data.effectiveScope.branches | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.effectiveScope.branches[].node | search | String | 是 | 检索分支节点 |
| data.effectiveScope.branches[].query | 深圳市公共租赁住房申请基本条件 | String | 是 | 子检索使用的检索文本 |
| data.effectiveScope.branches[].skipped | False | Boolean | 是 | 该分支是否跳过 |
| data.effectiveScope.branches[].searchType | [ … ] | Array | 是 | 材料类型（policy/govSite） |
| data.effectiveScope.branches[].service_area | [ … ] | Array | 是 | 办理地域 |
| data.stopReason | sufficient | String | 是 | 检索停止原因 |
| data.warnings | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searchStatus | [ … ] | Array | 是 | 各分支检索过程状态 |
| data.searchStatus[].node | search | String | 是 | 检索分支节点 |
| data.searchStatus[].query | 深圳市公共租赁住房申请基本条件 | String | 是 | 子检索使用的检索文本 |
| data.searchStatus[].areas | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searchStatus[].branch | search | String | 是 | 所属分支 |
| data.searchStatus[].round | 1 | Integer | 是 | 检索轮次 |
| data.searchStatus[].status | ok | String | 是 | 过程状态 |
| data.searchStatus[].article_count | 10 | Integer | 是 | 该分支文章数 |
| data.searchStatus[].reliable_article_count | 10 | Integer | 是 | 其中可信文章数 |
| data.common_articles | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.common_articles[].文章Id | 62130595f588c84709ed506d41cdc934 | String | 是 | 文章加密稳定 ID |
| data.common_articles[].文章类型 | policy | String | 是 | policy/affair/govSite/qa/private |
| data.common_articles[].文件标签 | [ … ] | Array | 是 | DT 多级标签 |
| data.common_articles[].文章标题 | 深圳市民政局关于延长《深圳市社会福利机构成年孤儿安置办法》有效期的通知 | String | 是 | 文章标题 |
| data.common_articles[].发布或实施机构 | 深圳市民政局## | String | 是 | 发布/实施机关 |
| data.common_articles[].数据源 | 深圳市规范性文件库 | String | 是 | 数据源名称 |
| data.common_articles[].办理地域 | 广东省深圳市 | String | 是 | 本次检索采用的地域 |
| data.common_articles[].发布日期 | 2024年01月15日 | String | 是 | 发布日期 |
| data.common_articles[].发布日期可信度 | 高 | String | 是 | 高/较高/中/低 |
| data.common_articles[].源网址 | http://www.sz.gov.cn/zfgb/2024/gb1318/co… | String | 是 | 原文链接 |
| data.common_articles[].知识专库链接 | https://yun.dknowc.cn/wlcb/ShenZhi-polic… | String | 是 | 知识专库链接（knowBase=true 时返回） |
| data.common_articles[].artMd5 | b114b7ecfa1bba5dc10a3f031dbbc62b | String | 是 | 文章内容指纹（returnMd5=true 时返回） |
| data.common_articles[].发文字号 | 深民规〔2019〕1号 | String | 是 | 发文字号（部分文件可能为空） |
| data.common_articles[].生效日期 | 2024-01-15 | String | 是 | 生效日期 |
| data.common_articles[].失效日期 | 2027-01-14 | String | 是 | 失效日期 |
| data.common_articles[].段落 | [ … ] | Array | 是 | 段落数组 |
| data.common_articles[].段落[].id | 1 | Integer | 是 | 段落序号 |
| data.common_articles[].段落[].标题 | 第八条 申请公共租赁住房 | String | 是 | 段落标题 |
| data.common_articles[].段落[].内容 | 第八条 市、区社会福利机构应协助社会化安置的成年孤儿向市、区住房建设部门申请公共… | String | 是 | 段落正文 |
| data.common_articles[].段落[].contentSource | MAIN_TEXT | String | 是 | MAIN_TEXT 正文 / ATTACHMENT 附件 |
| data.common_articles[].段落[].parMd5 | 7678e01cb1e6e2b62fdc1bd50e19fd1c | String | 是 | 段落内容指纹 |
| data.common_articles[].数据权威性 | 权威 | String | 是 | 权威/非权威标注（dataAuthority=true 时返回） |
| data.咨询日期 | 2026-11-12 | String | 是 | 参考时间 |
| data.办理地域 | 深圳市 | String | 是 | 本次检索采用的地域 |
| data.policyFiles | [ … ] | Array | 是 | 规范性文件清单（policy=true 时返回） |
| data.policyFiles[].title | 深圳市民政局关于延长《深圳市社会福利机构成年孤儿安置办法》有效期的通知 | String | 是 | 标题 |
| data.policyFiles[].sourceUrl | http://www.sz.gov.cn/zfgb/2024/gb1318/co… | String | 是 | 原始来源网址 |
| data.policyFiles[].createDate | 2024年01月15日 | String | 是 | 文件创建日期 |
| data.policyFiles[].createDateReliability | 高 | String | 是 | 创建日期可信度 |
| data.policyFiles[].fullContent | — | — | 条件 | 文件全文（full_content=true 时返回） |
| data.recommendationItems | [ … ] | Array | 是 | 事项条目数组 |
| data.common_articles[].段落[].备注 | 第十一条 申请轮候公共租赁住房的，应当同时符合以下条件： | String | 是 | 备注 |

注：共 1 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空，类型及是否返回以实际响应为准。

### 5.2 成功返回示例

```jsonc
{"code":0,"message":"success","data":{"traceId":"auto-56e691599f394827","用户问题":"深圳市公共租赁住房申请需要满足哪些基本条件？","文章数量":42,"检索文章":[{"文章标题":"关于《城市更新项目规划与设计导则》团体标准征求意见的通知","源网址":"http://www.caiec.org.cn/...","办理地域":"中国","发布日期":"2025年12月30日","段落":[{"id":1,"标题":"城市住房保障体系规划","内容":"..."}]}],"searches":[{"query":"...","areas":[],"result":[...]}],"common_articles":[...],"effectiveScope":{"searchType":["policy"]},"warnings":["[V2输出] 3 项附加资料缺少唯一无冲突的关联依据，已跳过"],"policyFiles":[...],"recommendationItems":[],"knowledgeBase":[]}}  // 实测 2026-11-09：42 篇 / 6 组子检索 / 82s
```

### 5.3 空结果返回示例

```jsonc
{"code":0,"message":"success","data":{"traceId":"auto-...","用户问题":"qwzxvbnm 无意义字符组合测试空结果","文章数量":0,"检索文章":[],"searches":[{"query":"...","result":[]}],"common_articles":[],"effectiveScope":{},"warnings":[],"policyFiles":[],"recommendationItems":[],"knowledgeBase":[]}}  // 实测：code=0 + 0 篇 = 成功空结果
```

## 第六章 调用示例

```bash
curl --connect-timeout 10 --max-time 660 -X POST 'https://open.dknowc.cn/open-api/maas/deep-search/v1/search-pretty-result' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "query": "深圳市公共租赁住房申请需要满足哪些基本条件？"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/deep-search/v1/search-pretty-result",
    headers={"api-key": "sk-你的KEY"},
    json={
      "query": "深圳市公共租赁住房申请需要满足哪些基本条件？"
    },
    timeout=(10, 660),
)
resp.raise_for_status()
print(resp.json())
```

```jsonc
{"code":0,"message":"success","data":{"traceId":"auto-56e691599f394827","用户问题":"深圳市公共租赁住房申请需要满足哪些基本条件？","文章数量":42,"检索文章":[{"文章标题":"关于《城市更新项目规划与设计导则》团体标准征求意见的通知","源网址":"http://www.caiec.org.cn/...","办理地域":"中国","发布日期":"2025年12月30日","段落":[{"id":1,"标题":"城市住房保障体系规划","内容":"..."}]}],"searches":[{"query":"...","areas":[],"result":[...]}],"common_articles":[...],"effectiveScope":{"searchType":["policy"]},"warnings":["[V2输出] 3 项附加资料缺少唯一无冲突的关联依据，已跳过"],"policyFiles":[...],"recommendationItems":[],"knowledgeBase":[]}}  // 实测 2026-11-09：42 篇 / 6 组子检索 / 82s
```

```jsonc
{"code":0,"message":"success","data":{"traceId":"auto-...","用户问题":"qwzxvbnm 无意义字符组合测试空结果","文章数量":0,"检索文章":[],"searches":[{"query":"...","result":[]}],"common_articles":[],"effectiveScope":{},"warnings":[],"policyFiles":[],"recommendationItems":[],"knowledgeBase":[]}}  // 实测：code=0 + 0 篇 = 成功空结果
```

```json
{"code":42201,"message":"请求参数或 V2 配置不合法","data":{"errors":[{"loc":["body"],"msg":"webSearch 不支持 searchSourceUrl 限定；请指定支持的渠道或 searchChannel=[]"}]}}
```

## 第七章 错误说明

### 7.1 业务错误

| 场景 | 返回 | 处理建议 |
|---|---|---|
| serviceId 不存在 | code 40401（HTTP 200 信封） | 省略 serviceId 或确认服务已启用 |
| searchSourceUrl 与 webSearch 同传 | code 42201 | 指定支持的渠道或 searchChannel=[] |
| 参数/范围组合非法 | code 42201 | 按 data.errors 的 loc 与 msg 修正 |
| 上游超时 | HTTP 504 / upstream_timeout | 结果未知，保留 traceId 核查，不自动重试 |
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

本批四个端点成功调用目录价为1000积分/次，成功空结果同样按1000积分计量；500积分空结果档未启用。账户免计费策略另计，实际收费以调用时有效配置和账单为准。本接口为同步接口，无流式计量；流式端点的计量规则见对应流式文档。不要自动重试超时、未知结果或已完成请求。
