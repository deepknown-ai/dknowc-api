# 政务事项属性搜索

> 深知 MaaS 对外接口文档 · 产品侧维护（2026-11-03 自线上开发文档站同步）。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/affairs-query.html)

## 第一章 文档介绍

### 1.1 阅读指南

> 本文档面向需要接入「政务事项属性搜索」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。调用前准备：在深知智能 MaaS 服务系统获取账户级 GLOBAL Key（sk- 开头），无需创建应用。建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

> 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。计量与积分以控制台当前牌价、实际返回状态及账单为准。调用不承诺幂等，失败或超时不要盲目重试。凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

按标题、地域、层级、事项性质、实施单位和服务对象组合检索事项，按页返回文章混淆 ID。

> 接口地址

**接口地址**：`POST https://open.dknowc.cn/open-api/maas/gov-affairs/v1/affairs/query`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | YOUR_API_KEY | String | 必填 | API 访问密钥，从深知智能 MaaS 服务系统获取（账户级 GLOBAL Key） |
| Content-Type | application/json | String | 必填 | 请求体类型 |

### 3.2 最小请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| filters | {"title": "施工许可", "regions": {"values": ["北京市"], "includeAllChildRegions": true}, "itemProps": ["行政许可"]} | object | 是 | 至少包含一个有效业务筛选条件。 |

### 3.3 最小调用示例

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/gov-affairs/v1/affairs/query' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "filters": {
    "title": "施工许可",
    "regions": {
      "values": [
        "北京市"
      ],
      "includeAllChildRegions": true
    },
    "itemProps": [
      "行政许可"
    ]
  }
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/gov-affairs/v1/affairs/query",
    headers={"api-key": "sk-你的KEY"},
    json={
      "filters": {
        "title": "施工许可",
        "regions": {
          "values": [
            "北京市"
          ],
          "includeAllChildRegions": true
        },
        "itemProps": [
          "行政许可"
        ]
      }
    },
    timeout=30,
)
print(resp.json())
```

```json
{
  "ret": 1,
  "code": 200,
  "requestId": "req_...",
  "content": {
    "total": 73,
    "recommendationItems": [
      {
        "articleId": "0048098549",
        "title": "县道建设项目施工许可",
        "unit": "..."
      }
    ]
  }
}
```

示例说明：pageSize>100 或 filters 为空

```json
{
  "ret": -1,
  "code": 400,
  "message": "请求参数无效，请检查后重试。",
  "content": null
}
```

## 第四章 参数说明

### 4.1 请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| filters | {"title": "施工许可", "regions": {"values": ["北京市"], "includeAllChildRegions": true}, "itemProps": ["行政许可"]} | object | 是 | 至少包含一个有效业务筛选条件。 |
| filters.title | 施工许可 | string | 否 | 事项标题，支持完整或部分匹配。 |
| filters.regions | {"values": ["北京市"], "includeAllChildRegions": true} | object | 否 | 按地域自然名称筛选的对象。 |
| filters.regions.values | ["北京市"] | array | 否 | 地域名称数组；传入时不得为空或含空字符串。 |
| filters.regions.includeAllParentRegions | false | boolean | 否 | 是否包含所选地域上级，默认 false。 |
| filters.regions.includeAllChildRegions | true | boolean | 否 | 是否包含所选地域下级，默认 false。 |
| filters.levels | ["市级"] | array | 否 | 行使层级数组，同一数组内多个值取并集。 |
| filters.itemProps | ["行政许可"] | array | 否 | 事项性质数组，同一数组内多个值取并集。 |
| filters.units | ["住房城乡建设"] | array | 否 | 实施单位名称数组，支持完整或部分匹配。 |
| filters.itemCategories | ["企业"] | array | 否 | 服务对象分类或名称数组，支持部分匹配。 |
| page | 1 | integer | 否 | 页码，默认 1。 |
| pageSize | 20 | integer | 否 | 每页数量，默认 20，范围 1～100。 |

### 4.2 参数使用说明

> filters 至少包含一个有效业务筛选条件（空 filters / 缺 filters 均返回 400）；filters.title 支持完整或部分匹配；regions.values 传入时不得为空数组或含空字符串；includeAllChildRegions=true 纳入下级地域事项；levels（行使层级）、itemProps（事项性质）、units（实施单位）、itemCategories（服务对象）同一数组内多值取并集；units / itemCategories 支持部分匹配；分页：page 默认 1，pageSize 默认 20、范围 1~100（超范围返回 400）；total 为条件总条数可用于计算页数。

> levels 仅使用完整枚举名称：区县级、市级、省级。level 表示行使层级，不是地域行政级别，不能由 level 反推可办地域层级。同名事项可由不同受理主体或层级分别维护，应结合 unit、level、region 与 articleId 区分。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| ret | 1 | Integer | 是 | 状态标识 |
| code | 200 | Integer | 是 | 业务状态码（200 成功） |
| requestId | req_20261027175320_w5ctgb655 | String | 是 | 请求追踪 ID |
| content | { … } | Object | 是 | 业务数据体 |
| content.recommendationItems | [ … ] | Array | 是 | 事项条目数组 |
| content.recommendationItems[].articleId | 0048098549 | String | 是 | 事项定位 ID（作为 ref 使用） |
| content.recommendationItems[].title | 县道建设项目施工许可 | String | 是 | 标题 |
| content.recommendationItems[].sourceUrl | http://banshi.beijing.gov.cn/pubtask/tas… | String | 是 | 原始来源网址 |
| content.recommendationItems[].unit | 通州公路分局 | String | 是 | 实施单位 |
| content.recommendationItems[].itemCategory | 企业法人 | String | 是 | 事项分类 |
| content.recommendationItems[].itemProp | 行政许可 | String | 是 | 事项性质 |
| content.recommendationItems[].level | 市级 | String | 是 | 行使层级（区县级 / 市级 / 省级），不是地域行政级别 |
| content.recommendationItems[].region | 副中心（通州） | String | 是 | 地域 |
| content.total | 73 | Integer | 是 | 符合条件的总条数 |
| content.page | 1 | Integer | 是 | 当前页码 |
| content.pageSize | 5 | Integer | 是 | 每页条数 |

注：共 2 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空，类型及是否返回以实际响应为准。

### 5.2 成功返回示例

```json
{
  "ret": 1,
  "code": 200,
  "requestId": "req_...",
  "content": {
    "total": 73,
    "recommendationItems": [
      {
        "articleId": "0048098549",
        "title": "县道建设项目施工许可",
        "unit": "..."
      }
    ]
  }
}
```

## 第六章 调用示例

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/gov-affairs/v1/affairs/query' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "filters": {
    "title": "施工许可",
    "regions": {
      "values": [
        "北京市"
      ],
      "includeAllChildRegions": true
    },
    "itemProps": [
      "行政许可"
    ]
  }
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/gov-affairs/v1/affairs/query",
    headers={"api-key": "sk-你的KEY"},
    json={
      "filters": {
        "title": "施工许可",
        "regions": {
          "values": [
            "北京市"
          ],
          "includeAllChildRegions": true
        },
        "itemProps": [
          "行政许可"
        ]
      }
    },
    timeout=30,
)
print(resp.json())
```

```json
{
  "ret": 1,
  "code": 200,
  "requestId": "req_...",
  "content": {
    "total": 73,
    "recommendationItems": [
      {
        "articleId": "0048098549",
        "title": "县道建设项目施工许可",
        "unit": "..."
      }
    ]
  }
}
```

示例说明：pageSize>100 或 filters 为空

```json
{
  "ret": -1,
  "code": 400,
  "message": "请求参数无效，请检查后重试。",
  "content": null
}
```

## 第七章 错误说明

### 7.1 业务错误

| 场景 | 返回 | 处理建议 |
|---|---|---|
| filters 缺失/为空 | ret=-1, code=400 | 至少提供一个筛选条件 |
| pageSize 超范围 | ret=-1, code=400 | 范围 1~100 |
| 鉴权失败 | HTTP 401 | 检查 api-key |

### 7.2 HTTP 状态码

| 状态码 | 说明 | 处理建议 |
|---|---|---|
| 200 | 状态正常，从结构体读取内容即可（业务成败仍需校验业务码） | — |
| 401 | 身份校验失败，签名验证失败，缺少授权参数 | 检查 api-key 是否正确、是否置于请求头 |
| 403 | 身份校验成功，对请求的接口无权限 | 确认 Key 类型与接口匹配 |
| 429 | 服务器繁忙 / 触发限流 / 余额不足 | 勿重试；实名认证领积分或稍后再试 |
| 500 | 服务异常 | 先确认上次请求结果，持续失败联系平台支持 |
