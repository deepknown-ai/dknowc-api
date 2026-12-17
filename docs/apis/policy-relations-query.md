# 规范性文件关联关系查询

> 深知 MaaS 对外接口文档 · 产品侧维护（2026-11-03 自线上开发文档站同步）。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/policy-relations-query.html)

## 第一章 文档介绍

### 1.1 阅读指南

> 本文档面向需要接入「规范性文件关联关系查询」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。调用前准备：在深知智能 MaaS 服务系统获取账户级 GLOBAL Key（sk- 开头），无需创建应用。建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

> 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。计量与积分以控制台当前牌价、实际返回状态及账单为准。调用不承诺幂等，失败或超时不要盲目重试。凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

查询文件整体及各版本已经确认的依据、废止和修订关系，不推断新关系。

> 接口地址

**接口地址**：`POST https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-relations/query`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | YOUR_API_KEY | String | 必填 | API 访问密钥，从深知智能 MaaS 服务系统获取（账户级 GLOBAL Key） |
| Content-Type | application/json | String | 必填 | 请求体类型 |

### 3.2 最小调用示例

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-relations/query' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "encryptedFileId": "0072195356",
  "searchType": "policy",
  "limitPerGroup": 5
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-relations/query",
    headers={"api-key": "sk-你的KEY"},
    json={
      "encryptedFileId": "0072195356",
      "searchType": "policy",
      "limitPerGroup": 5
    },
    timeout=30,
)
print(resp.json())
```

示例说明：上限 limitPerGroup

```json
{
  "ret": 1,
  "code": 200,
  "requestId": "req_...",
  "content": {
    "title": "...",
    "relationGroups": [
      {
        "relationScope": "UNSPECIFIED_VERSION",
        "relations": []
      }
    ]
  }
}
```

## 第四章 参数说明

### 4.1 请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| encryptedFileId | 0072195356 | string | 否 | 001 返回的规范性文件档案文件凭证。 |
| searchType | policy | string | 否 | 材料类型。 |
| encryptedVersionId | V20221a2b3c4d | string | 否 | 已知版本凭证，用于定位所属文件。 |
| limitPerGroup | 5 | integer | 否 | 每个具体版本或未确定版本分组的返回上限。取值范围 1~10，默认 5；超出范围返回 400。 |

### 4.2 参数使用说明

> encryptedFileId 与 searchType 口径同 002；limitPerGroup 控制每个关系分组内的返回上限（如设为 1 则每组只返回 1 条），需要更多关联时调大；关联关系按分组返回（如上位文件 / 下位文件），跨组结果不做混合排序。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| ret | 1 | Integer | 是 | 状态标识 |
| code | 200 | Integer | 是 | 业务状态码（200 成功） |
| requestId | req_20261027175504_chhpmg681 | String | 是 | 请求追踪 ID |
| content | { … } | Object | 是 | 业务数据体 |
| content.title | 北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知 | String | 是 | 标题 |
| content.relationGroups | [ … ] | Array | 是 | 关联关系分组数组 |
| content.relationGroups[].relationScope | UNSPECIFIED_VERSION | String | 是 | 关系范围枚举：UNSPECIFIED_VERSION（未确定具体版本，此时 policyVersion 为 null）/ SPECIFIC_VERSION（已确定具体版本，policyVersion 有值） |
| content.relationGroups[].policyVersion | { … } | Object | 是 | 嵌套对象，见子字段 |
| content.relationGroups[].policyVersion.encryptedVersionId | 0053452386 | String | 是 | 版本定位凭证 |
| content.relationGroups[].policyVersion.title | 北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知 | String | 是 | 标题 |
| content.relationGroups[].policyVersion.documentNumber | 京政发〔2022〕10号 | String | 是 | 发文字号（部分政策可能为空，可用标题 / 来源网址定位） |
| content.relationGroups[].policyVersion.statedWrittenDate | 2022-02-22 | String | 是 | — |
| content.relationGroups[].policyVersion.statedEffectiveDate | — | — | 条件 | — |
| content.relationGroups[].relations | [ … ] | Array | 是 | 组内关联条目 |
| content.relationGroups[].relations[].relationType | BASIS | String | 是 | 关联关系类型 |
| content.relationGroups[].relations[].directRelation | { … } | Object | 是 | 嵌套对象，见子字段 |
| content.relationGroups[].relations[].directRelation.direction | CURRENT_TO_RELATED | String | 是 | 关系方向（如 CURRENT_TO_RELATED 现行→关联） |
| content.relationGroups[].relations[].directRelation.relatedPolicy | { … } | Object | 是 | 嵌套对象，见子字段 |
| content.relationGroups[].relations[].directRelation.relatedPolicy.title | 北京城市总体规划 | String | 是 | 标题 |

注：共 2 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空，类型及是否返回以实际响应为准。

### 5.2 成功返回示例

示例说明：上限 limitPerGroup

```json
{
  "ret": 1,
  "code": 200,
  "requestId": "req_...",
  "content": {
    "title": "...",
    "relationGroups": [
      {
        "relationScope": "UNSPECIFIED_VERSION",
        "relations": []
      }
    ]
  }
}
```

### 合同补充字段

以下补充字段按版本化接口合同列出；具体出现条件、可空性及业务结构以字段说明为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| relationGroups[].relations[].revisionChain | object | 仅 AMENDMENT 返回。 |
| relationGroups[].relations[].revisionChain.currentPolicyRole | string | AMENDING_POLICY、AMENDED_POLICY 或 RESULT_POLICY。 |
| relationGroups[].relations[].revisionChain.amendingPolicy | object | 发起修订的文件 A。 |
| relationGroups[].relations[].revisionChain.amendedPolicy | object | 被修订的文件 B。 |
| relationGroups[].relations[].revisionChain.resultPolicy | object | 修订后文件 C。 |
| relatedPolicy.encryptedVersionId | string | 关联文件具体版本凭证。 |
| relatedPolicy.region | string | 关联文件地域。 |
| relatedPolicy.documentNumber | string | 关联文件文号。 |
| relatedPolicy.writtenDate | string(date) | 关联文件成文日期。 |
| relatedPolicy.effectiveDate | string(date) | 关联文件生效日期。 |
| relatedPolicy.sourceUrl | string(uri) | 关联文件公开原文页面。 |

## 第六章 调用示例

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-relations/query' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "encryptedFileId": "0072195356",
  "searchType": "policy",
  "limitPerGroup": 5
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-relations/query",
    headers={"api-key": "sk-你的KEY"},
    json={
      "encryptedFileId": "0072195356",
      "searchType": "policy",
      "limitPerGroup": 5
    },
    timeout=30,
)
print(resp.json())
```

示例说明：上限 limitPerGroup

```json
{
  "ret": 1,
  "code": 200,
  "requestId": "req_...",
  "content": {
    "title": "...",
    "relationGroups": [
      {
        "relationScope": "UNSPECIFIED_VERSION",
        "relations": []
      }
    ]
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
