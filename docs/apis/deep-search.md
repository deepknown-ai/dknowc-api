# 深度搜索

> 深知 MaaS 对外接口文档 · 产品侧维护（2026-11-03 自线上开发文档站同步）。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/deep-search.html)

## 第一章 文档介绍

### 1.1 阅读指南

> 本文档面向需要接入「深度搜索」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。调用前准备：在深知智能 MaaS 服务系统获取账户级 GLOBAL Key（sk- 开头），无需创建应用。建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

> 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。计量以当前接口合同与控制台牌价为准；接口未承诺幂等，重复调用可能再次计量。超时或错误后不要自动重放。凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

面向复杂问题的一次性深度检索：服务端把问题拆成多个子查询（可按地域拆分）并行检索，返回每个子查询的素材与多查询公共文章，适合需要跨地域、多角度取证的深度场景。

> 接口地址

**接口地址**：`POST https://open.dknowc.cn/api/services/deep-query/v3`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | sk-xxxxxxx*** | String | 必填 | API 访问密钥，从深知智能 MaaS 服务系统获取（账户级 GLOBAL Key） |
| Content-Type | application/json | String | 必填 | 请求体类型 |

### 3.2 最小请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| query | 北京住房公积金提取需要哪些材料 | string | 是 | 用户问题文本；对象、地域等信息直接写入 query |

### 3.3 最小调用示例

```bash
curl -X POST 'https://open.dknowc.cn/api/services/deep-query/v3' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "query": "北京住房公积金提取需要哪些材料"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/api/services/deep-query/v3",
    headers={"api-key": "sk-你的KEY"},
    json={
      "query": "北京住房公积金提取需要哪些材料"
    },
    timeout=300,
)
print(resp.json())
```

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "searches": [
      {
        "query": "北京住房公积金提取需要哪些材料",
        "areas": [
          "北京"
        ],
        "result": [
          {
            "文章标题": "北京市住房公积金提取管理办法",
            "源网址": "https://www.beijing.gov.cn/...",
            "办理地域": "北京市",
            "发布日期": "2024年10月29日",
            "发布日期可信度": "高",
            "段落": [
              {
                "id": 1,
                "标题": "提取情形",
                "内容": "...",
                "备注": ""
              }
            ]
          }
        ]
      }
    ],
    "common_articles": [],
    "traceId": "auto-83106036d0744e0..."
  }
}
```

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "searches": [
      {
        "query": "...",
        "areas": [
          "北京"
        ],
        "result": []
      }
    ],
    "common_articles": [],
    "traceId": "auto-..."
  }
}
```

## 第四章 参数说明

### 4.1 请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| query | 北京住房公积金提取需要哪些材料 | string | 是 | 用户问题文本；对象、地域等信息直接写入 query |
| areas | ["北京"] | array<string> | 否 | 地域范围（数组）；传多个地域时服务端按地域拆分并发子查询；不传时由服务端从 query 自动推断 |
| queryId | demo-query-001 | string | 否 | 调用方自定义请求标识；响应中通过 traceId 追踪 |

### 4.2 参数使用说明

> 本接口为深度检索：服务端会把 query 拆成多个子查询并行执行，单次耗时通常 15–110 秒，客户端超时建议设置 ≥300 秒；areas 必须传数组（如 ["北京","上海"]），传多个地域时服务端按地域拆分并发子查询；不能传逗号拼接的字符串（会返回参数校验错误）；不传 areas 时，服务端会从 query 中自动推断地域（如“北京市…公积金”→ areas=["北京市"]）；返回结构中 searches[] 为各子查询的结果，common_articles 为多查询公共文章，需合并去重后使用；traceId 用于问题追踪；子查询可能返回空结果（属正常现象），应基于非空子查询与公共文章汇总；上游不可用可能返回 HTTP 502（UPSTREAM_CONNECTION_ERROR）。报告实际错误，不自动重放或切换其他收费接口。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| code | 0 | Integer | 是 | 业务状态码（0 成功）；HTTP 状态为 200 |
| message | success | String | 是 | 成功或错误说明 |
| data | { … } | Object | 是 | 业务数据体 |
| data.searches | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searches[].query | 北京住房公积金提取需要哪些材料 | String | 是 | 子检索使用的检索文本 |
| data.searches[].areas | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searches[].result | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.searches[].result[].文章标题 | 关于优化中央国家机关住房公积金政策的通知 | String | 是 | 文章标题 |
| data.searches[].result[].源网址 | http://www.fangchan.com/policy/33/2026-0… | String | 是 | 原文链接 |
| data.searches[].result[].screenShotPath | https://attach.dknowc.cn/snapshot/A/74/3… | String | 是 | 原文截图地址 |
| data.searches[].result[].办理地域 | 中国 | String | 是 | 本次检索采用的地域 |
| data.searches[].result[].发布日期 | 2026年08月08日 | String | 是 | 发布日期 |
| data.searches[].result[].发布日期可信度 | 高 | String | 是 | 高/较高/中/低 |
| data.searches[].result[].段落 | [ … ] | Array | 是 | 段落数组 |
| data.searches[].result[].段落[].id | 1 | Integer | 是 | 段落序号 |
| data.searches[].result[].段落[].标题 | 五、 增加住房公积金提取情形 | String | 是 | 段落标题 |
| data.searches[].result[].段落[].内容 | 五、增加住房公积金提取情形 居民家庭可凭具备建筑装修装饰工程专业承包资质… | String | 是 | 段落正文 |
| data.searches[].result[].段落[].备注 |  | String | 是 | 备注 |
| data.common_articles | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.common_articles[].文章标题 | 购买北京市行政区域内住房申请提取住房公积金 | String | 是 | 文章标题 |
| data.common_articles[].源网址 | http://banshi.beijing.gov.cn/pubtask/tas… | String | 是 | 原文链接 |
| data.common_articles[].发布或实施机构 | 北京住房公积金管理中心（北京市住房资金管理中心） | String | 是 | 发布/实施机关 |
| data.common_articles[].发布日期 | 2025年10月30日 | String | 是 | 发布日期 |
| data.common_articles[].发布日期可信度 | 高 | String | 是 | 高/较高/中/低 |
| data.common_articles[].段落 | [ … ] | Array | 是 | 段落数组 |
| data.common_articles[].段落[].id | 1 | Integer | 是 | 段落序号 |
| data.common_articles[].段落[].标题 | 办理材料1 | String | 是 | 段落标题 |
| data.common_articles[].段落[].内容 | 申请人中华人民共和国居民身份证 材料形式： 需要提供正本原件1份（正本原件仅供查… | String | 是 | 段落正文 |
| data.traceId | auto-83106036d0744e00 | String | 是 | 链路追踪 ID |

注：共 3 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空，类型及是否返回以实际响应为准。

### 5.2 成功返回示例

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "searches": [
      {
        "query": "北京住房公积金提取需要哪些材料",
        "areas": [
          "北京"
        ],
        "result": [
          {
            "文章标题": "北京市住房公积金提取管理办法",
            "源网址": "https://www.beijing.gov.cn/...",
            "办理地域": "北京市",
            "发布日期": "2024年10月29日",
            "发布日期可信度": "高",
            "段落": [
              {
                "id": 1,
                "标题": "提取情形",
                "内容": "...",
                "备注": ""
              }
            ]
          }
        ]
      }
    ],
    "common_articles": [],
    "traceId": "auto-83106036d0744e0..."
  }
}
```

### 5.3 空结果返回示例

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "searches": [
      {
        "query": "...",
        "areas": [
          "北京"
        ],
        "result": []
      }
    ],
    "common_articles": [],
    "traceId": "auto-..."
  }
}
```

## 第六章 调用示例

```bash
curl -X POST 'https://open.dknowc.cn/api/services/deep-query/v3' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "query": "北京住房公积金提取需要哪些材料"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/api/services/deep-query/v3",
    headers={"api-key": "sk-你的KEY"},
    json={
      "query": "北京住房公积金提取需要哪些材料"
    },
    timeout=300,
)
print(resp.json())
```

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "searches": [
      {
        "query": "北京住房公积金提取需要哪些材料",
        "areas": [
          "北京"
        ],
        "result": [
          {
            "文章标题": "北京市住房公积金提取管理办法",
            "源网址": "https://www.beijing.gov.cn/...",
            "办理地域": "北京市",
            "发布日期": "2024年10月29日",
            "发布日期可信度": "高",
            "段落": [
              {
                "id": 1,
                "标题": "提取情形",
                "内容": "...",
                "备注": ""
              }
            ]
          }
        ]
      }
    ],
    "common_articles": [],
    "traceId": "auto-83106036d0744e0..."
  }
}
```

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "searches": [
      {
        "query": "...",
        "areas": [
          "北京"
        ],
        "result": []
      }
    ],
    "common_articles": [],
    "traceId": "auto-..."
  }
}
```

## 第七章 错误说明

### 7.1 业务错误

| 场景 | 返回 | 处理建议 |
|---|---|---|
| 缺 query | code=42201 请求参数校验失败 | 补 query；data.errors 含明细 |
| areas 传逗号字符串 | code=42201（type: list_type） | 必须传数组，如 ["北京","上海"] |
| 上游不可用 | HTTP 502 UPSTREAM_CONNECTION_ERROR | 报告上游连接故障；调用其他收费接口前先取得调用方确认 |
| 客户端超时 | 无响应/504 | 单次通常 15–110 秒，客户端超时建议 ≥300 秒 |

### 7.2 HTTP 状态码

| 状态码 | 说明 | 处理建议 |
|---|---|---|
| 200 | 状态正常，从结构体读取内容即可（业务成败仍需校验业务码） | — |
| 401 | 身份校验失败，签名验证失败，缺少授权参数 | 检查 api-key 是否正确、是否置于请求头 |
| 403 | 身份校验成功，对请求的接口无权限 | 确认使用账户级 GLOBAL Key，且账户拥有接口权限 |
| 429 | 服务器繁忙 / 触发限流 / 余额不足 | 勿重试；实名认证领积分或稍后再试 |
| 500 | 服务异常 | 报告实际错误，勿自动重放；持续失败联系平台支持 |
