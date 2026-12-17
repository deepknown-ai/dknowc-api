# 深知可信搜索

> 深知 MaaS 对外接口文档 · 产品侧维护（2026-11-03 自线上开发文档站同步，替换 10-13 旧版）。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/trusted-search-v2.html)

## 第一章 文档介绍

### 1.1 阅读指南

> 本文档面向需要接入「深知可信搜索」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。调用前准备：在深知智能 MaaS 服务系统获取账户级 GLOBAL Key（sk- 开头），无需创建应用。建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

> 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。计量与积分以控制台当前牌价、实际返回状态及账单为准。调用不承诺幂等，失败或超时不要盲目重试。凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

面向调用方提供一个或多个文件类型的可信知识方案检索；内部调用原子搜索取得候选，再由知识方案服务模型完成统一语义判断、匹配分级、筛选和知识方案组织。

> 接口地址

**接口地址**：`POST https://open.dknowc.cn/open-api/maas/dependable/v2/search`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | YOUR_API_KEY | String | 必填 | API 访问密钥，从深知智能 MaaS 服务系统获取（账户级 GLOBAL Key） |
| Content-Type | application/json | String | 必填 | 请求体类型 |

### 3.2 最小请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| query | 北京住房公积金租房提取条件 | string | 是 | 用户问题或检索文本。 |
| searchType | ["policy", "govSite"] | array<string> | 是 | 文件类型，可传 1 种或多种；允许 policy、affair、govSite、qa、private。 |

### 3.3 最小调用示例

这个最小示例省略了地域参数，使用接入点的默认地域。例如默认地域为中国时，按全国范围检索。需要限定地域时，见[如何指定检索地域](#43-如何指定检索地域)。

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/dependable/v2/search' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "query": "北京住房公积金租房提取条件",
  "searchType": [
    "policy",
    "govSite"
  ]
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/dependable/v2/search",
    headers={"api-key": "sk-你的KEY"},
    json={
      "query": "北京住房公积金租房提取条件",
      "searchType": [
        "policy",
        "govSite"
      ]
    },
    timeout=30,
)
print(resp.json())
```

```json
{
  "tid": "...",
  "ret": 0,
  "content": {
    "code": 200,
    "data": {
      "用户问题": "...",
      "文章数量": 10,
      "检索文章": [
        {
          "文章标题": "...",
          "段落": [
            {
              "匹配等级": "包含匹配（I）",
              "内容": "..."
            }
          ]
        }
      ]
    }
  }
}
```

## 第四章 参数说明

### 4.1 请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| query | 北京住房公积金租房提取条件 | string | 是 | 用户问题或检索文本。 |
| eff_time | ["2024年"] | array<string> | 否 | 参考时间，最多 1 个值，支持年、年月或年月日；不传时使用系统当前时间。 |
| validityFilter | true | boolean | 否 | 是否执行生效期、失效期、周期版本、废止状态等时效判断。 |
| service_area | ["北京"] | array<string> | 否 | 检索地域，最多 1 个值。语义是**检索视角**而非逐篇属地过滤：传北京时仍可能返回国家级（办理地域为「中国」）的适用文件，需要严格属地筛选时请按 `检索文章[].办理地域` 自行判断。 |
| queryTopArea | true | boolean | 否 | 是否同时查询当前地域的上级地域。默认 true。传 false 时关闭上级地域扩展。 |
| searchType | ["policy", "govSite"] | array<string> | 是 | 文件类型，可传 1 种或多种；允许 policy、affair、govSite、qa、private。 |
| searchChannel | ["webSearch"] | array<string> | 否 | 动态搜索渠道；允许 govSearch、webSearch、wxSearch。 |
| searchSourceUrl | https://www.beijing.gov.cn,https://www.gov.cn | string | 否 | 按数据源网址限定范围，多个网址使用英文逗号分隔。 |
| searchSourceId | 21290 | string | 否 | 按数据源 ID 限定范围，多个 ID 使用英文逗号分隔。 |
| answerGroupNames | ["深知全国库"] | array<string> | 否 | 按子库唯一中文名称限定范围；不传时使用接入点通道对应的默认子库。公开可用名称清单尚未提供；默认调用请省略，指定子库前须通过接入支持取得已开通名称。未承诺有效名称正向或隔离验收通过。 |
| policyLabels | ["政策/行业标签/金融监管行业"] | array<string> | 否 | 按 DT 多级、多类标签限定规范性知识范围。值为标签完整路径字符串数组，例如 ["政策/主题标签/市场监管、安全生产监管/工商", "政策/行业标签/金融监管行业"]；多个标签按且（AND）关系召回，返回的文件文章须同时包含所传标签。 |
| searchGranularity | PROVISION | string | 否 | 检索粒度；POLICY 为政策级，PROVISION 为条款级。 |
| segmentCount | 8 | number | 否 | 每篇文章进入知识方案服务模型的最大段落数，默认 8。 |
| MaterialLength | 25000 | number | 否 | 最终知识方案返回材料的总字符数上限，默认 25000。 |
| filterPara | true | boolean | 否 | true 时剔除模型判定为相关（R 级）的段落，默认 false。 |
| simplified | false | boolean | 否 | 是否按既定规则精炼冗余文章和段落，默认 false。 |
| return_full_content | false | boolean | 否 | 是否返回资料全文，默认 false。 |
| knowBase | false | boolean | 否 | 是否返回知识专库链接。 |
| returnMd5 | false | boolean | 否 | 是否返回文章和段落内容指纹，默认 false。 |
| dataAuthority | false | boolean | 否 | 是否返回数据权威性字段。 |
| policy | true | boolean | 否 | 是否返回 policyFiles，默认 false。 |
| item | true | boolean | 否 | 是否返回 recommendationItems，默认 false。 |

### 4.2 参数使用说明

> 本接口固定调用知识方案服务模型（不可关闭），每个段落返回"匹配等级"：S 匹配 / I 包含匹配 / P 部分匹配 / R 相关；filterPara=true 时 R 级段落不进入返回；searchType 必填且可传多种（与 011 只能传 1 种不同）；simplified 仅做模型之后的冗余精炼，R 级剔除用 filterPara；validityFilter 默认 true（按生效期 / 废止状态剔除候选）——"当前怎么办"类问题保持默认，政策演变类设 false；queryTopArea=true 时同时检索上级地域（如杭州→浙江 / 全国级材料）；searchGranularity：POLICY 政策级（每项 1 片段）/ PROVISION 条款级（多片段，默认）；segmentCount 默认 8；MaterialLength 默认 25000，超限会直接削减文章数。

### 4.3 如何指定检索地域

- **显式指定地域**。问题里的地名是检索文本。需要按北京检索时，传 `service_area: ["北京"]`。北京示例可传简称或全称（「北京」「北京市」均可）。这个接口最多接收一个地域。
- **设置上级范围**。默认包含上级地域。不传 `queryTopArea` 等同于 `true`。要缩小到指定地域，显式传 `false` 关闭上级地域扩展。
- **地域识别失败**。`service_area` 中的地名未被识别时，接口会按接入点的默认地域检索，仍可能返回成功。传 `queryTopArea=false` 只会关闭解析后地域的上级扩展，地域识别失败时仍会回退。
- **逐篇核对办理地域**。全国性文件可能适用于北京。即使未扩展上级地域，也可能返回标为「中国」的材料。响应顶层「办理地域」可能回显请求中的地点名称。仅需要北京市地方文件时，使用每篇文章的「办理地域」，并核对发文机关。地方材料为空时，说明实际结果，再按用户要求决定是否扩大范围。

```json
{
  "query": "北京市灵活就业人员社会保险补贴政策的最新规定和申领条件",
  "searchType": [
    "policy"
  ],
  "service_area": [
    "北京"
  ],
  "queryTopArea": false
}
```

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

> **成功判定**：`ret=0` 不代表成功，必须再看 `content.code`——`content.code=200` 才是成功；`content.code` 非 200（例如参数错误的 `500`）是业务失败，不能当作合法空结果，也不能只按 `ret` 判成功。

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| tid | f03ed75cf3d74c9cada3f2b7f5fa3722 | String | 是 | 链路追踪 ID |
| ret | 0 | Integer | 是 | 状态标识 |
| content | { … } | Object | 是 | 业务数据体 |
| content.code | 200 | Integer | 是 | 业务状态码（200 成功） |
| content.id | 20261027175324rAdrQ6mq0GzUilpn | String | 是 | 响应 ID |
| content.created | 1793094807298 | Integer | 是 | 请求创建时间戳 |
| content.msg | success | String | 是 | 业务信息/错误信息 |
| content.data | { … } | Object | 是 | 业务数据体 |
| content.data.用户问题 | 北京住房公积金租房提取条件 | String | 是 | 本次使用的检索文本 |
| content.data.咨询日期 | 2026-10-27 | String | 是 | 参考时间 |
| content.data.办理地域 | 中国 | String | 是 | 响应的地域摘要，可能回显请求中的地点名称 |
| content.data.文章数量 | 15 | Integer | 是 | 最终返回的文章数量 |
| content.data.检索文章 | [ … ] | Array | 是 | 文章数组（经模型/过滤处理后的最终结果） |
| content.data.检索文章[].文章Id | 85bc9f36e97a763e8c7756e054d544ad | String | 是 | 文章加密稳定 ID |
| content.data.检索文章[].文章类型 | govSite | String | 是 | policy/affair/govSite/qa/private |
| content.data.检索文章[].文章标题 | 新华社｜国务院关于修改《住房公积金管理条例》的决定 | String | 是 | 文章标题 |
| content.data.检索文章[].数据源 | 国家机关事务管理局门户网站 | String | 是 | 数据源名称 |
| content.data.检索文章[].办理地域 | 中国 | String | 是 | 该篇文章标注的办理地域 |
| content.data.检索文章[].发布日期 | 2026年09月20日 | String | 是 | 发布日期 |
| content.data.检索文章[].发布日期可信度 | 较高 | String | 是 | 高/较高/中/低 |
| content.data.检索文章[].源网址 | https://www.ggj.gov.cn/qx/qxgzdt/202608/… | String | 是 | 原文链接 |
| content.data.检索文章[].screenShotPath | https://attach.dknowc.cn/snapshot/A/26/4… | String | 条件 | 原文截图地址；条件必返：部分检索结果无原文截图，取不到时不得视为异常 |
| content.data.检索文章[].生效日期 | 2026-09-20 | String | 是 | 生效日期 |
| content.data.检索文章[].失效日期 | 2033-09-20 | String | 是 | 失效日期 |
| content.data.检索文章[].段落 | [ … ] | Array | 是 | 段落数组 |
| content.data.检索文章[].段落[].id | 1 | Integer | 是 | 段落序号 |
| content.data.检索文章[].段落[].内容 | 七、将第二十四条第一款、第二款修改为：“职工有下列情形之一的，可以提取职工住房公… | String | 是 | 段落正文 |
| content.data.检索文章[].段落[].contentSource | MAIN_TEXT | String | 是 | MAIN_TEXT 正文 / ATTACHMENT 附件 |
| content.data.检索文章[].段落[].匹配等级 | 包含匹配（I） | String | 是 | S 匹配/I 包含匹配/P 部分匹配/R 相关（012 特有） |

注：共 1 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空，类型及是否返回以实际响应为准。

### 5.2 成功返回示例

```json
{
  "tid": "...",
  "ret": 0,
  "content": {
    "code": 200,
    "data": {
      "用户问题": "...",
      "文章数量": 10,
      "检索文章": [
        {
          "文章标题": "...",
          "段落": [
            {
              "匹配等级": "包含匹配（I）",
              "内容": "..."
            }
          ]
        }
      ]
    }
  }
}
```

### 合同补充字段

以下补充字段按版本化接口合同列出；具体出现条件、可空性及业务结构以字段说明为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| content.data.检索文章[].文件标签 | array<string> | 文章级出参，与文章Id、文章类型、文章标题同级；当文章类型为 policy 时返回 DT 文件的分类标签。数组元素为标签完整路径字符串，格式与入参 policyLabels 一致；这是该文件自身的标签列表，不是请求参数回显。 |
| content.data.recommendationItems | array<object> | item=true 时返回政务事项在线办理清单。 |
| content.data.policyFiles | array<object> | policy=true 时返回规范性文件清单。 |

## 第六章 调用示例

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/dependable/v2/search' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "query": "北京住房公积金租房提取条件",
  "searchType": [
    "policy",
    "govSite"
  ]
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/dependable/v2/search",
    headers={"api-key": "sk-你的KEY"},
    json={
      "query": "北京住房公积金租房提取条件",
      "searchType": [
        "policy",
        "govSite"
      ]
    },
    timeout=30,
)
print(resp.json())
```

```json
{
  "tid": "...",
  "ret": 0,
  "content": {
    "code": 200,
    "data": {
      "用户问题": "...",
      "文章数量": 10,
      "检索文章": [
        {
          "文章标题": "...",
          "段落": [
            {
              "匹配等级": "包含匹配（I）",
              "内容": "..."
            }
          ]
        }
      ]
    }
  }
}
```

## 第七章 错误说明

### 7.2 HTTP 状态码

| 状态码 | 说明 | 处理建议 |
|---|---|---|
| 200 | 状态正常，从结构体读取内容即可（业务成败仍需校验业务码） | — |
| 401 | 身份校验失败，签名验证失败，缺少授权参数 | 检查 api-key 是否正确、是否置于请求头 |
| 403 | 身份校验成功，对请求的接口无权限 | 确认 Key 类型与接口匹配 |
| 429 | 服务器繁忙 / 触发限流 / 余额不足 | 勿重试；实名认证领积分或稍后再试 |
| 500 | 服务异常 | 先确认上次请求结果，持续失败联系平台支持 |
