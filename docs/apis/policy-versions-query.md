# 规范性文件历史版本查询

> 深知 MaaS 对外接口文档 · 产品侧维护（2026-11-03 自线上开发文档站同步）。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/policy-versions-query.html)

## 第一章 文档介绍

### 1.1 阅读指南

> 本文档面向需要接入「规范性文件历史版本查询」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。调用前准备：在深知智能 MaaS 服务系统获取账户级 GLOBAL Key（sk- 开头），无需创建应用。建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

> 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。计量与积分以控制台当前牌价、实际返回状态及账单为准。调用不承诺幂等，失败或超时不要盲目重试。凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

查询规范性文件档案已经收录的历次版本、正文载明日期和平台维护的推定适用区间。

> 接口地址

**接口地址**：`POST https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-versions/query`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | YOUR_API_KEY | String | 必填 | API 访问密钥，从深知智能 MaaS 服务系统获取（账户级 GLOBAL Key） |
| Content-Type | application/json | String | 必填 | 请求体类型 |

### 3.2 最小调用示例

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-versions/query' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "encryptedFileId": "0072195356",
  "searchType": "policy"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-versions/query",
    headers={"api-key": "sk-你的KEY"},
    json={
      "encryptedFileId": "0072195356",
      "searchType": "policy"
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
    "title": "...",
    "versions": [
      {
        "encryptedVersionId": "...",
        "title": "示例政策标题",
        "documentNumber": "示例文号",
        "statedWrittenDate": "2022-02-22",
        "statedEffectiveDate": null,
        "statedExpirationDate": null,
        "inferredApplicableFrom": "2022-02-22",
        "inferredApplicableTo": null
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

### 4.2 参数使用说明

> encryptedFileId 与 searchType 口径同 002；encryptedVersionId 用于"已知版本反查所属文件"的场景：已知某个版本凭证时可直接定位其规范性文件档案。
>
> **返回顺序不保证按生效日期排序**：实测同一文件的多个版本可能以 2024 → 2023 → 2026 这类非单调顺序返回（最新版排在最后）。需要取最新版本时，请按 `statedEffectiveDate` / `statedWrittenDate` 自行排序，不要假定数组首位即最新。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| ret | 1 | Integer | 是 | 状态标识 |
| code | 200 | Integer | 是 | 业务状态码（200 成功） |
| requestId | req_20261027175504_j4p2kt680 | String | 是 | 请求追踪 ID |
| content | { … } | Object | 是 | 业务数据体 |
| content.title | 北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知 | String | 是 | 标题 |
| content.versions | [ … ] | Array | 是 | 历次版本数组 |
| content.versions[].encryptedVersionId | 0053452386 | String | 是 | 版本定位凭证 |
| content.versions[].title | 北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知 | String | 是 | 标题 |
| content.versions[].documentNumber | 京政发〔2022〕10号 | String | 是 | 发文字号（部分文件可能为空，可用标题 / 来源网址定位） |
| content.versions[].statedWrittenDate | 2022-02-22 | String | 是 | 文件正文载明的成文日期；不是生效日期。 |
| content.versions[].statedEffectiveDate | — | — | 条件 | 文件正文载明的施行或生效日期；未载明或未收录时可能为 null。 |
| content.versions[].statedExpirationDate | — | — | 条件 | 文件正文载明的失效或终止日期；未载明或未收录时可能为 null。 |
| content.versions[].inferredApplicableFrom | 2022-02-22 | String | 是 | 平台维护的推定适用起始日期；与正文载明日期分别理解。 |
| content.versions[].inferredApplicableTo | — | — | 条件 | 平台维护的推定适用截止日期；null 表示未给出截止值，不据此认定永久有效。 |

注：共 1 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空，类型及是否返回以实际响应为准。

日期判读：stated* 是正文载明日期，inferredApplicable* 是平台维护的推定适用区间。缺失或 null 不等于当前有效、永久有效或已失效；不得按最大成文日期或同标题、同文号直接选定现行版本。应结合查询基准日、版本链及官方原文核验。示例仅演示字段结构，不表示具体文件的效力结论。

### 5.2 成功返回示例

```json
{
  "ret": 1,
  "code": 200,
  "requestId": "req_...",
  "content": {
    "title": "...",
    "versions": [
      {
        "encryptedVersionId": "...",
        "title": "示例政策标题",
        "documentNumber": "示例文号",
        "statedWrittenDate": "2022-02-22",
        "statedEffectiveDate": null,
        "statedExpirationDate": null,
        "inferredApplicableFrom": "2022-02-22",
        "inferredApplicableTo": null
      }
    ]
  }
}
```

## 第六章 调用示例

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-versions/query' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "encryptedFileId": "0072195356",
  "searchType": "policy"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-versions/query",
    headers={"api-key": "sk-你的KEY"},
    json={
      "encryptedFileId": "0072195356",
      "searchType": "policy"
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
    "title": "...",
    "versions": [
      {
        "encryptedVersionId": "...",
        "title": "示例政策标题",
        "documentNumber": "示例文号",
        "statedWrittenDate": "2022-02-22",
        "statedEffectiveDate": null,
        "statedExpirationDate": null,
        "inferredApplicableFrom": "2022-02-22",
        "inferredApplicableTo": null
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
