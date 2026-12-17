# 范文大纲

> 深知 MaaS 对外接口文档 · 产品侧维护（2026-11-03 自线上开发文档站同步）。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/official-doc-outline.html)

## 第一章 文档介绍

### 1.1 阅读指南

> 本文档面向需要接入「范文大纲」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。调用前准备：在深知智能 MaaS 服务系统获取账户级 GLOBAL Key（sk- 开头），无需创建应用。建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

> 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。计量与积分以控制台当前牌价、实际返回状态及账单为准。调用不承诺幂等，失败或超时不要盲目重试。凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

公文写作场景：输入写作需求，返回结构化大纲（文种自动识别 + 每章写作要点 + 检索建议）。

> 接口地址

**接口地址**：`POST https://open.dknowc.cn/llm-api/proxy-builtin/official-doc-outline/v1`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | YOUR_API_KEY | String | 必填 | API 访问密钥，从深知智能 MaaS 服务系统获取（账户级 GLOBAL Key） |
| Content-Type | application/json | String | 必填 | 请求体类型 |

### 3.2 最小请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| query | 写一篇关于推进社区养老服务发展的工作通知 | string | 是 | 写作需求描述（建议 2–1200 字，服务端不做长度校验） |

### 3.3 最小调用示例

```bash
curl -X POST 'https://open.dknowc.cn/llm-api/proxy-builtin/official-doc-outline/v1' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "query": "写一篇关于推进社区养老服务发展的工作通知"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/llm-api/proxy-builtin/official-doc-outline/v1",
    headers={"api-key": "sk-你的KEY"},
    json={
      "query": "写一篇关于推进社区养老服务发展的工作通知"
    },
    timeout=120,
)
print(resp.json())
```

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "success": true,
    "outline_title": "关于推进社区养老服务发展的工作通知",
    "doc_type": "工作通知",
    "outline": [
      {
        "title": "一、发文背景与目的",
        "purpose": "...",
        "writing_points": [
          "..."
        ],
        "search_suggestions": [
          "..."
        ]
      }
    ]
  }
}
```

示例说明：⚠ HTTP 200 也可能失败，必须检查 data.success

```json
{
  "code": 200,
  "data": {
    "success": false,
    "reason": "未检索到可用范文"
  }
}
```

## 第四章 参数说明

### 4.1 请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| query | 写一篇关于推进社区养老服务发展的工作通知 | string | 是 | 写作需求描述（建议 2–1200 字，服务端不做长度校验） |

### 4.2 参数使用说明

> query 写清写作需求即可，文种（通知 / 请示 / 通报 / 总结等）会自动识别，无需额外参数；建议 2~1200 字（客户端校验口径，服务端不强制）；HTTP 200 不代表成功——必须检查 data.success；无可用范文时返回 success=false 与 reason（如"未检索到可用范文"）；大纲每章含 writing_points（写作要点）与 search_suggestions（该章应检索什么材料的建议），可直接衔接可信搜索取素材。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| code | 200 | Integer | 是 | 业务状态码（200 成功） |
| msg | success | String | 是 | 业务信息/错误信息 |
| id | outline-20261028-000003 | String | 是 | 响应 ID |
| created | 1793178212 | Integer | 是 | 请求创建时间戳 |
| data | { … } | Object | 是 | 业务数据体 |
| data.success | True | Boolean | 是 | 是否成功生成（必须检查） |
| data.outline_title | 关于推进社区养老服务发展的工作通知 | String | 是 | 生成的大纲标题 |
| data.doc_type | 工作通知 | String | 是 | 自动识别的文种 |
| data.structure_summary | 建议采用工作通知常用结构：先说明发文背景和目的，再提出总体要求和工作目标，随后分… | String | 是 | 结构思路说明 |
| data.outline | [ … ] | Array | 是 | 章节大纲数组 |
| data.outline[].title | 一、发文背景和目的 | String | 是 | 标题 |
| data.outline[].purpose | 交代制定工作通知的必要性和依据，说明推进社区养老服务发展的现实意义。 | String | 是 | 本章写作目的 |
| data.outline[].writing_points | [ … ] | Array | 是 | 写作要点 |
| data.outline[].search_suggestions | [ … ] | Array | 是 | 各章节检索建议 |
| data.style_notes | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| data.risk_notes | [ … ] | Array | 是 | 嵌套对象，见子字段 |

注：共 1 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空，类型及是否返回以实际响应为准。

### 5.2 成功返回示例

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "success": true,
    "outline_title": "关于推进社区养老服务发展的工作通知",
    "doc_type": "工作通知",
    "outline": [
      {
        "title": "一、发文背景与目的",
        "purpose": "...",
        "writing_points": [
          "..."
        ],
        "search_suggestions": [
          "..."
        ]
      }
    ]
  }
}
```

## 第六章 调用示例

```bash
curl -X POST 'https://open.dknowc.cn/llm-api/proxy-builtin/official-doc-outline/v1' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "query": "写一篇关于推进社区养老服务发展的工作通知"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/llm-api/proxy-builtin/official-doc-outline/v1",
    headers={"api-key": "sk-你的KEY"},
    json={
      "query": "写一篇关于推进社区养老服务发展的工作通知"
    },
    timeout=120,
)
print(resp.json())
```

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "success": true,
    "outline_title": "关于推进社区养老服务发展的工作通知",
    "doc_type": "工作通知",
    "outline": [
      {
        "title": "一、发文背景与目的",
        "purpose": "...",
        "writing_points": [
          "..."
        ],
        "search_suggestions": [
          "..."
        ]
      }
    ]
  }
}
```

示例说明：⚠ HTTP 200 也可能失败，必须检查 data.success

```json
{
  "code": 200,
  "data": {
    "success": false,
    "reason": "未检索到可用范文"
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
