# 规范性文件查重

> 根据子玄2026-11-16交付的接口HTML正文同步整理。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/policy-duplication-check.html)

## 第一章 文档介绍

### 1.1 阅读指南

- 本文档面向需要接入「规范性文件查重」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。

- 调用前准备：账户级 API Key 可直接调用本接口，无需单独接口授权。

- 建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

- 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。

- 按次计量：查重成功（含零匹配）50 积分；FAIL 计 0。本接口未承诺幂等，重复调用可能重复计量，失败后不要盲目重试。

- 凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

在指定知识库地域或定向政策间做文件召回与段落级查重。

接口地址

POST
`https://open.dknowc.cn/llm-api/proxy-post/policy-duplication-check/zhiyuan`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | sk-xxxxxxx*** | String | 必填 | API 访问密钥，从深知智能 MaaS 服务系统获取（账户级 GLOBAL Key） |
| Content-Type | application/json | String | 必填 | 请求体类型 |

### 3.2 最小请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| serviceType | duplicationCheck | string | 是 | 固定服务类型。 |
| queryMode | scope | string | 是 | 查重模式，支持scope（按地域范围）与directed（定向政策）。 |
| targetFile | {"title": "示例区实施细则", "content": "第一条 示例政策正文。"} | object | 是 | 本体文件。 |
| targetFile.title | 示例区实施细则 | string | 是 | 本体标题。 |
| targetFile.content | 第一条 示例政策正文。 | string | 是 | 本体完整正文。 |
| scope | {"scopeType": "specific", "regions": ["示例省"]} | object | 否 | queryMode=scope时必填。 |

### 3.3 最小调用示例

```bash
curl -X POST 'https://open.dknowc.cn/llm-api/proxy-post/policy-duplication-check/zhiyuan' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "serviceType": "duplicationCheck",
  "queryMode": "scope",
  "targetFile": {
    "title": "示例市能源管理办法",
    "content": "第一条 为规范能源管理，制定本办法。\n第二条 市发展改革部门负责本办法实施。"
  },
  "scope": {
    "scopeType": "specific",
    "regions": [
      "北京市"
    ]
  }
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/llm-api/proxy-post/policy-duplication-check/zhiyuan",
    headers={"api-key": "sk-你的KEY"},
    json={
      "serviceType": "duplicationCheck",
      "queryMode": "scope",
      "targetFile": {
        "title": "示例市能源管理办法",
        "content": "第一条 为规范能源管理，制定本办法。\n第二条 市发展改革部门负责本办法实施。"
      },
      "scope": {
        "scopeType": "specific",
        "regions": [
          "北京市"
        ]
      }
    },
    timeout=30,
)
print(resp.json())
```

## 第四章 参数说明

### 4.1 请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| serviceType | duplicationCheck | string | 是 | 固定服务类型。 |
| queryMode | scope | string | 是 | 查重模式，支持scope（按地域范围）与directed（定向政策）。 |
| targetFile | {"title": "示例区实施细则", "content": "第一条 示例政策正文。"} | object | 是 | 本体文件。 |
| targetFile.title | 示例区实施细则 | string | 是 | 本体标题。 |
| targetFile.content | 第一条 示例政策正文。 | string | 是 | 本体完整正文。 |
| scope | {"scopeType": "specific", "regions": ["示例省"]} | object | 否 | queryMode=scope时必填。 |
| scope.scopeType | specific | string | 否 | 地域范围类型，仅支持specific（指定地域）与ancestor（上级地域）。sibling（同级地域）当前实现不支持，已从支持范围撤除。 |
| scope.currentArea | 示例区 | string | 否 | 当前地域，queryMode=scope且scopeType=ancestor时必填；specific模式不使用该字段。 |
| scope.regions | ["示例一区", "示例二区"] | array | 否 | specific时必填，最多5个。 |
| specifiedFiles | [] | array | 否 | directed时必填的目标文件列表。 |
| specifiedFiles[].title | 示例省管理办法 | string | 否 | 目标标题。 |
| specifiedFiles[].content | 第一条 示例目标正文。 | string | 否 | 目标完整正文。 |

### 4.2 参数使用说明

- serviceType 固定传 duplicationCheck；queryMode 支持 scope（按地域）与 directed（定向政策）；

- scope 模式：scopeType 仅支持 specific（regions 最多 5 个）与 ancestor（需 currentArea）；

- directed 模式：specifiedFiles 必填，每项含 title 与 content；

- 外层 ret=0 不代表成功，必须同时检查 content.ret；参数非法时外层 0、内层 -1「请求参数不合法」；

- 结果在 content.content.results[]，每段含 targetSection 与 matchedSections（含 similarity）。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| tid | 3377fb9d0c844d32b0a11db3264b657e | String | 是 | 链路追踪 ID |
| ret | 0 | Integer | 是 | 状态标识 |
| content | { … } | Object | 是 | 业务数据体 |
| content.ret | 0 | Integer | 是 | 状态标识 |
| content.message | success | String | 是 | 处理消息（成功时为说明或 success，失败时为原因） |
| content.requestId | req_c9104e46e159 | String | 是 | 请求追踪 ID |
| content.content | { … } | Object | 是 | 查重业务数据容器（queryMode / targetFile / matchedPolicies / results） |
| content.content.queryMode | scope | String | 是 | 查重模式：scope 按地域 / directed 定向政策 |
| content.content.targetFile | { … } | Object | 是 | 嵌套对象，见子字段 |
| content.content.targetFile.title | 示例市能源管理办法 | String | 是 | 标题 |
| content.content.targetFile.area |  | String | 是 | 地域 |
| content.content.matchedPolicies | [ … ] | Array | 是 | 命中的目标文件 |
| content.content.results | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| content.content.results[].targetSection | { … } | Object | 是 | 本体段落 |
| content.content.results[].targetSection.sectionId | s001 | String | 是 | 段落标识 |
| content.content.results[].targetSection.sectionContent | 第一条 为规范能源管理，制定本办法。 | String | 是 | 段落原文 |
| content.content.results[].targetSection.startIndex | 0 | Integer | 是 | 开始字符序号 |
| content.content.results[].targetSection.endIndex | 18 | Integer | 是 | 结束字符序号 |
| content.content.results[].matchedSections | [ … ] | Array | 是 | 命中的上下位段落；空数组表示该段落无匹配（判 EMPTY 依据） |
| content.content.matchedPolicies[].policyId | p001 | String | 条件 | 目标政策标识 |
| content.content.matchedPolicies[].fileTitle | 示例省能源管理条例 | String | 条件 | 目标文件标题 |
| content.content.matchedPolicies[].fullContent | 第一条 为加强能源管理，制定本条例。 | String | 条件 | 目标文件全文 |
| content.content.matchedPolicies[].attributes | { … } | Object | 条件 | 目标文件属性 |
| content.content.matchedPolicies[].attributes.area | — | — | 条件 | 地域 |
| content.content.matchedPolicies[].attributes.level | — | — | 条件 | 层级（区县级 / 市级 / 省级） |
| content.content.matchedPolicies[].attributes.validityStatus |  | String | 条件 | 时效状态 |
| content.content.matchedPolicies[].attributes.effectiveDate |  | String | 条件 | 生效日期 |
| content.content.matchedPolicies[].attributes.expiryDate |  | String | 条件 | 失效日期 |
| content.content.results[].matchedSections[].policyId | p001 | String | 条件 | 目标政策标识 |
| content.content.results[].matchedSections[].sectionId | m5351a859 | String | 条件 | 段落标识 |
| content.content.results[].matchedSections[].sectionContent | 第一条 为加强能源管理，制定本条例。 | String | 条件 | 段落原文 |
| content.content.results[].matchedSections[].startIndex | 0 | Integer | 条件 | 开始字符序号 |
| content.content.results[].matchedSections[].endIndex | 18 | Integer | 条件 | 结束字符序号 |
| content.content.results[].matchedSections[].similarity | 0.9232011 | Number | 条件 | 相似度（0~1） |

注：共 2 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空。

### 5.2 响应示例

 **✓ 成功**  **○ 空结果**  **✕ 失败** 外层 ret=0 不代表成功，必须同时检查 content.ret

```json
{
  "tid": "3377fb9d0c844d32b0a11db3264b657e",
  "ret": 0,
  "content": {
    "ret": 0,
    "message": "success",
    "requestId": "req_c9104e46e159",
    "content": {
      "queryMode": "scope",
      "targetFile": {
        "title": "示例市能源管理办法",
        "area": ""
      },
      "matchedPolicies": [],
      "results": [
        {
          "targetSection": {
            "sectionId": "s001",
            "sectionContent": "第一条 为规范能源管理，制定本办法。",
            "startIndex": 0,
            "endIndex": 18
          },
          "matchedSections": []
        }
      ]
    }
  }
}
```

```json
{
  "tid": "...",
  "ret": 0,
  "content": {
    "ret": 0,
    "message": "success",
    "content": {
      "queryMode": "scope",
      "matchedPolicies": [],
      "results": []
    }
  }
}
```

零匹配：内层 ret=0，按 EMPTY 计 50 积分

```json
{
  "tid": "5594af810afa4a4f8682899981b6ae38",
  "ret": 0,
  "content": {
    "ret": -1,
    "message": "请求参数不合法",
    "requestId": "req_522c4d622ef0",
    "content": null
  }
}
```

外层 ret=0，必须再看内层 ret

## 第六章 错误说明

### 6.1 业务错误

| 场景 | 返回 | 处理建议 |
|---|---|---|
| queryMode 非法 | 外层 ret=0、内层 ret=-1「请求参数不合法」 | 改为 scope 或 directed |
| scopeType=sibling（同级地域） | 外层 ret=0、内层 ret=-1 | 改用 specific 或 ancestor |
| 地域信息无效 | HTTP 400 / code=10005 | 核对地域名称 |
| 指定地域超过上限 | HTTP 400 / code=10010 | regions 最多 5 个 |
| 缺少地域范围参数 | HTTP 400 / code=10012 | 补齐 scope 或 specifiedFiles |

### 6.2 HTTP 状态码

| 状态码 | 说明 | 处理建议 |
|---|---|---|
| 200 | 状态正常，从结构体读取内容即可（业务成败仍需校验业务码） | — |
| 401 | 身份校验失败，签名验证失败，缺少授权参数 | 检查 api-key 是否正确、是否置于请求头 |
| 403 | 身份校验成功，对请求的接口无权限 | 确认 Key 类型与接口匹配 |
| 429 | 服务器繁忙 / 触发限流 / 余额不足 | 勿重试；实名认证领积分或稍后再试 |
| 500 | 服务异常 | 先确认上次请求结果，持续失败联系平台支持 |
