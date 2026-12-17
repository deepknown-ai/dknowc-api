# 政务事项预置摘要

> 深知 MaaS 对外接口文档 · 产品侧维护（2026-11-03 自线上开发文档站同步）。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/affairs-summary.html)

## 第一章 文档介绍

### 1.1 阅读指南

> 本文档面向需要接入「政务事项预置摘要」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。调用前准备：在深知智能 MaaS 服务系统获取账户级 GLOBAL Key（sk- 开头），无需创建应用。建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

> 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。计量与积分以控制台当前牌价、实际返回状态及账单为准。调用不承诺幂等，失败或超时不要盲目重试。凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

读取源端预置 abstract 栏目纯文本摘要，并返回全部栏目附件源数据。

> 接口地址

**接口地址**：`POST https://open.dknowc.cn/open-api/maas/gov-affairs/v1/affairs/summary`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | YOUR_API_KEY | String | 必填 | API 访问密钥，从深知智能 MaaS 服务系统获取（账户级 GLOBAL Key） |
| Content-Type | application/json | String | 必填 | 请求体类型 |

### 3.2 最小请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| ref | 0048098549 | string | 是 | 必填；从 011 的政务事项文章混淆 ID 或 006 recommendationItems[].articleId 原样透传，为 10 位纯数字事项 ID（实证 600 条 articleId 均为 10 位）；19 位 ID 出现在规范性文件族 govSite 类条目，不用于政务事项族。 |

### 3.3 最小调用示例

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/gov-affairs/v1/affairs/summary' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "ref": "0048098549"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/gov-affairs/v1/affairs/summary",
    headers={"api-key": "sk-你的KEY"},
    json={
      "ref": "0048098549"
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
    "summary": null,
    "charCount": 0,
    "attachments": [
      {
        "section": "apply_materials",
        "name": "施工许可申请书(样表).docx",
        "sourceUrl": "https://attach.dknowc.cn/..."
      }
    ]
  }
}
```

## 第四章 参数说明

### 4.1 请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| ref | 0048098549 | string | 是 | 必填；从 011 的政务事项文章混淆 ID 或 006 recommendationItems[].articleId 原样透传，为 10 位纯数字事项 ID（实证 600 条 articleId 均为 10 位）；19 位 ID 出现在规范性文件族 govSite 类条目，不用于政务事项族。 |

### 4.2 参数使用说明

> ref 口径同 007；summary 为预置摘要文本；attachments 返回该事项的申请材料样表等附件直链，可直接下载使用。

> ref 的两类无效结果须分别处理：通过格式或编码校验但查无此事项时，返回 ret=1、code=200、content=null；未通过校验时，返回 ret=-1、code=400「政务事项定位信息无效，请重新查询」。不要把 content=null 当作有事项，也不要反复重放同一无效 ref；需要时重新查询 articleId。attachments[].sourceUrl 可能保留未转义中文；不会自动编码的客户端应先 percent-encode 中文等字符，保留 URL 的冒号、斜杠与原有结构，不要重复编码已有的百分号转义。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| ret | 1 | Integer | 是 | 状态标识 |
| code | 200 | Integer | 是 | 业务状态码（200 成功） |
| requestId | req_20261027175438_ptirsw678 | String | 是 | 请求追踪 ID |
| content | { … } | Object | 是 | 业务数据体 |
| content.summary | — | — | 条件 | 预置摘要文本（数据建设中可为 null） |
| content.charCount | 0 | Integer | 是 | 摘要字符数 |
| content.attachments | [ … ] | Array | 是 | 附件清单 |
| content.attachments[].section | apply_materials | String | 是 | 栏目英文标识，原样传入事项详情的 section。 |
| content.attachments[].name | 施工许可申请书(样表) | String | 是 | 附件展示名称（扩展名不保证与文件实际格式一致） |
| content.attachments[].type | reslib_doc | String | 是 | 附件类型 |
| content.attachments[].sourceName | 施工许可申请书(样表).docx | String | 是 | 附件原始文件名 |
| content.attachments[].sourceUrl | https://attach.dknowc.cn/file/beijing/13… | String | 是 | 原始来源网址 |
| content.attachmentCount | 145 | Integer | 是 | 附件数量 |

注：共 1 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空，类型及是否返回以实际响应为准。

### 5.2 成功返回示例

```json
{
  "ret": 1,
  "code": 200,
  "requestId": "req_...",
  "content": {
    "summary": null,
    "charCount": 0,
    "attachments": [
      {
        "section": "apply_materials",
        "name": "施工许可申请书(样表).docx",
        "sourceUrl": "https://attach.dknowc.cn/..."
      }
    ]
  }
}
```

### 合同补充字段

以下补充字段按版本化接口合同列出；具体出现条件、可空性及业务结构以字段说明为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| message | string | 错误响应描述；成功响应可不返回。 |

## 第六章 调用示例

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/gov-affairs/v1/affairs/summary' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "ref": "0048098549"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/gov-affairs/v1/affairs/summary",
    headers={"api-key": "sk-你的KEY"},
    json={
      "ref": "0048098549"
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
    "summary": null,
    "charCount": 0,
    "attachments": [
      {
        "section": "apply_materials",
        "name": "施工许可申请书(样表).docx",
        "sourceUrl": "https://attach.dknowc.cn/..."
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
