# 规范性文件正文与附件查询

> 深知 MaaS 对外接口文档 · 产品侧维护（2026-11-03 自线上开发文档站同步）。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/policy-contents-get.html)

## 第一章 文档介绍

### 1.1 阅读指南

> 本文档面向需要接入「规范性文件正文与附件查询」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。调用前准备：在深知智能 MaaS 服务系统获取账户级 GLOBAL Key（sk- 开头），无需创建应用。建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

> 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。计量与积分以控制台当前牌价、实际返回状态及账单为准。调用不承诺幂等，失败或超时不要盲目重试。凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

定位文件正文或指定附件，返回内容地址和附件列表，不在 JSON 响应中内联全文。

> 接口地址

**接口地址**：`POST https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-contents/get`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | YOUR_API_KEY | String | 必填 | API 访问密钥，从深知智能 MaaS 服务系统获取（账户级 GLOBAL Key） |
| Content-Type | application/json | String | 必填 | 请求体类型 |

### 3.2 最小调用示例

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-contents/get' \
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
    "https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-contents/get",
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
    "title": "北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知",
    "documentNumber": "京政发〔2022〕10号",
    "contentType": "text/plain",
    "contentLength": 77371,
    "contentFile": {
      "downloadUrl": "https://open.dknowc.cn/...download?...downloadToken=MTc5..."
    },
    "attachments": []
  }
}
```

示例说明：纯附件文件看 attachments

```json
{
  "ret": 1,
  "code": 200,
  "content": {
    "title": "...",
    "contentFile": null,
    "attachments": [
      {
        "name": "附件.pdf",
        "encryptedAttachmentId": "..."
      }
    ]
  }
}
```

```json
{
  "ret": -1,
  "code": 400,
  "message": "政策定位信息无效，请重新查询。",
  "content": null
}
```

## 第四章 参数说明

### 4.1 请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| encryptedFileId | 0072195356 | string | 否 | 001 返回的文件定位凭证。与 encryptedVersionId 互斥、二选一。 |
| searchType | policy | string | 否 | 与文件凭证配套的材料类型。 |
| encryptedVersionId | V20221a2b3c4d | string | 否 | 指定一个文件版本，不自动切换到最新版。  与 encryptedFileId 互斥、二选一；同传返回400。 |
| encryptedAttachmentId | A1b2c3d4e5 | string | 否 | 省略时读正文，传入时读指定附件。 |

### 4.2 参数使用说明

> encryptedFileId 必须来自 001 的返回，不能自行构造；searchType 须与 001 检索时一致（仅 policy / govSite）；encryptedFileId 与 encryptedVersionId 互斥、二选一：读最新版只传 encryptedFileId + searchType；读历史版本只传 003 返回的 encryptedVersionId + searchType，不再传 encryptedFileId；两者同传返回400「政策定位信息无效」；省略 encryptedAttachmentId 读正文；传入时读指定附件（来自本接口返回的 attachments[].encryptedAttachmentId）；返回的 contentFile.downloadUrl 含短时效 downloadToken，有效期内可重复使用，拿到后尽快调用 005 下载，过期后重新获取。

> 附件对象仅定义 encryptedAttachmentId（定位凭证）、name（展示名称）和 downloadUrl（原附件地址）三个字段。name 的扩展名不保证与实际格式相同，应以下载响应头 Content-Type 判断格式。附件 downloadUrl 可能含未转义中文，不会自动编码的客户端需按 URL 规范编码；它与 contentFile.downloadUrl 的短时效正文下载凭证不同。encryptedFileId 与 encryptedVersionId 仍互斥、二选一；正文凭证有效期内可重复下载。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| ret | 1 | Integer | 是 | 状态标识 |
| code | 200 | Integer | 是 | 业务状态码（200 成功） |
| requestId | req_20261027175503_ipmkso679 | String | 是 | 请求追踪 ID |
| content | { … } | Object | 是 | 业务数据体 |
| content.title | 北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知 | String | 是 | 标题 |
| content.documentNumber | 京政发〔2022〕10号 | String | 条件 | 发文字号（部分文件可能为空，可用标题 / 来源网址定位） |
| content.sourceUrl | https://chinabca.com/front/detail?id=159… | String | 是 | 原始来源网址 |
| content.contentType | MAIN_TEXT | String | 是 | 正文内容类型 |
| content.contentLength | 32780 | Integer | 是 | 正文字符数 |
| content.contentFile | { … } | Object | 是 | 正文下载凭证对象 |
| content.contentFile.downloadUrl | https://open.dknowc.cn/open-api/maas/pol… | String | 是 | 短时效下载地址（有效期内可重复下载，不可自拼） |
| content.attachments | [ … ] | Array | 是 | 附件清单 |
| content.attachments[].encryptedAttachmentId | 0052554107 | String | 条件 | 附件定位凭证（传入 002 读取该附件） |
| content.attachments[].name | 1661914230209.jpeg | String | 条件 | 附件展示名称（扩展名不保证与文件实际格式一致） |
| content.attachments[].downloadUrl | https://www.bjhd.gov.cn/tyjrj/veterans-a… | String | 条件 | 附件原始下载地址（地址中的中文可能未转义，需按 URL 规范编码） |

注：共 1 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空，类型及是否返回以实际响应为准。

### 5.2 成功返回示例

```json
{
  "ret": 1,
  "code": 200,
  "requestId": "req_...",
  "content": {
    "title": "北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知",
    "documentNumber": "京政发〔2022〕10号",
    "contentType": "text/plain",
    "contentLength": 77371,
    "contentFile": {
      "downloadUrl": "https://open.dknowc.cn/...download?...downloadToken=MTc5..."
    },
    "attachments": []
  }
}
```

### 5.3 空结果返回示例

示例说明：纯附件文件看 attachments

```json
{
  "ret": 1,
  "code": 200,
  "content": {
    "title": "...",
    "contentFile": null,
    "attachments": [
      {
        "name": "附件.pdf",
        "encryptedAttachmentId": "..."
      }
    ]
  }
}
```

### 合同补充字段

以下补充字段按版本化接口合同列出；具体出现条件、可空性及业务结构以字段说明为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| attachments[].name | string | 附件公开名称。 |
| attachments[].downloadUrl | string(uri) | 原附件实际文件地址，不保证属于平台域名。 |

## 第六章 调用示例

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-contents/get' \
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
    "https://open.dknowc.cn/open-api/maas/policy-data/v1/policy-contents/get",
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
    "title": "北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知",
    "documentNumber": "京政发〔2022〕10号",
    "contentType": "text/plain",
    "contentLength": 77371,
    "contentFile": {
      "downloadUrl": "https://open.dknowc.cn/...download?...downloadToken=MTc5..."
    },
    "attachments": []
  }
}
```

示例说明：纯附件文件看 attachments

```json
{
  "ret": 1,
  "code": 200,
  "content": {
    "title": "...",
    "contentFile": null,
    "attachments": [
      {
        "name": "附件.pdf",
        "encryptedAttachmentId": "..."
      }
    ]
  }
}
```

```json
{
  "ret": -1,
  "code": 400,
  "message": "政策定位信息无效，请重新查询。",
  "content": null
}
```

## 第七章 错误说明

### 7.1 业务错误

| 场景 | 返回 | 处理建议 |
|---|---|---|
| 凭证缺失/无效 | ret=-1, code=400「政策定位信息无效」 | 回 001 重新获取 |
| searchType 不配套 | ret=-1, code=400「仅支持policy、govSite」 | 与 001 保持一致 |
| 鉴权失败 | HTTP 401 | 检查 api-key |

### 7.2 HTTP 状态码

| 状态码 | 说明 | 处理建议 |
|---|---|---|
| 200 | 状态正常，从结构体读取内容即可（业务成败仍需校验业务码） | — |
| 401 | 身份校验失败，签名验证失败，缺少授权参数 | 检查 api-key 是否正确、是否置于请求头 |
| 403 | 身份校验成功，对请求的接口无权限 | 确认 Key 类型与接口匹配 |
| 429 | 服务器繁忙 / 触发限流 / 余额不足 | 勿重试；实名认证领积分或稍后再试 |
| 500 | 服务异常 | 先确认上次请求结果，持续失败联系平台支持 |
