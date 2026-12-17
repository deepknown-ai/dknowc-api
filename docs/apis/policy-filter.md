# 规范性文件条件筛选

> 深知 MaaS 对外接口文档 · 产品侧维护（2026-11-03 自线上开发文档站同步）。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/policy-filter.html)

## 第一章 文档介绍

### 1.1 阅读指南

> 本文档面向需要接入「规范性文件条件筛选」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。调用前准备：在深知智能 MaaS 服务系统获取账户级 GLOBAL Key（sk- 开头），无需创建应用。建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

> 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。计量与积分以控制台当前牌价、实际返回状态及账单为准。调用不承诺幂等，失败或超时不要盲目重试。凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

按明确条件查找规范性文件档案或规范性文件，返回属性和内容预览，不返回正文全文。

> 接口地址

**接口地址**：`POST https://open.dknowc.cn/open-api/maas/policy-data/v1/policies/filter`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | YOUR_API_KEY | String | 必填 | API 访问密钥，从深知智能 MaaS 服务系统获取（账户级 GLOBAL Key） |
| Content-Type | application/json | String | 必填 | 请求体类型 |

### 3.2 最小调用示例

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/policy-data/v1/policies/filter' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "filters": {
    "title": "住房公积金管理办法",
    "regions": {
      "values": [
        "北京市"
      ],
      "includeAllChildRegions": true
    }
  },
  "searchType": [
    "policy"
  ],
  "limit": 3
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/policy-data/v1/policies/filter",
    headers={"api-key": "sk-你的KEY"},
    json={
      "filters": {
        "title": "住房公积金管理办法",
        "regions": {
          "values": [
            "北京市"
          ],
          "includeAllChildRegions": true
        }
      },
      "searchType": [
        "policy"
      ],
      "limit": 3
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
    "policyCount": 3,
    "policies": [
      {
        "encryptedFileId": "0072195356",
        "searchType": "policy",
        "contentPreview": "北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知..."
      }
    ]
  }
}
```

示例说明：条件交集为空，放宽条件重试

```json
{
  "ret": 1,
  "code": 200,
  "content": {
    "policyCount": 0,
    "policies": []
  }
}
```

```json
{
  "ret": -1,
  "code": 400,
  "message": "filters：至少提供标题、地域、发文单位、发文字号、URL网址、日期、文件主题标签或时效性中的一个筛选条件",
  "content": null
}
```

## 第四章 参数说明

### 4.1 请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| filters | {"title": "住房公积金管理办法", "regions": {"values": ["北京市"], "includeAllChildRegions": true}} | object | 否 | 文件业务筛选条件。 |
| filters.title | 施工许可 | string | 否 | 文件标题或标题片段，不是正文关键词。 |
| filters.regions | {"values": ["北京市"], "includeAllChildRegions": true} | object | 否 | 地域归属及上下级扩展。 |
| filters.regions.values | ["北京市"] | string[] | 否 | 一个或多个标准地域名称。 |
| filters.regions.includeAllParentRegions | false | boolean | 否 | 递归包含全部上级地域。 |
| filters.regions.includeAllChildRegions | true | boolean | 否 | 递归包含全部下级地域。 |
| filters.issuingAuthorities | ["北京市人民政府"] | string[] | 否 | 发文机关或单位名称。 |
| filters.documentNumbers | ["京政发〔2022〕10号"] | string[] | 否 | 发文字号。 |
| filters.writtenDate.from | 2022-01-01 | string(date) | 否 | 成文日期下界。 |
| filters.writtenDate.to | 2022-12-31 | string(date) | 否 | 成文日期上界。 |
| filters.effectiveDate.from | 2022-01-01 | string(date) | 否 | 生效日期下界，不表示该日仍有效。 |
| filters.effectiveDate.to | 2025-12-31 | string(date) | 否 | 生效日期上界。 |
| filters.expirationDate.from | 2020-01-01 | string(date) | 否 | 失效日期下界。 |
| filters.expirationDate.to | 2030-12-31 | string(date) | 否 | 失效日期上界。 |
| searchType | ["policy", "govSite"] | string[] | 否 | 搜索材料类型。 |
| dataScope.cloudKnowledgeBaseNames | ["深知全国库"] | string[] | 否 | 限定云端知识库。 |
| dataScope.privateKnowledgeBaseDirectoryPaths | ["/制度文件/2026"] | string[] | 否 | 私有知识目录，当前版本未开放。 |
| dataScope.policyTopicTags | ["政策/主题标签/城乡建设、环境保护/城乡建设（含住房）"] | string[] | 否 | 政策业务主题标签。 |
| dataScope.policyFileUrls | ["https://www.beijing.gov.cn"] | string[] | 否 | 限定政策文件公开网址。 |
| limit | 3 | integer | 否 | 本次最多返回条数，不是全部匹配总量。取值范围 1~300，默认 3。**超出范围时 HTTP 状态仍是 200，但响应体 `ret=-1`、`code=400`，`message` 为「limit：必须是1~300的整数」——不要只按 HTTP 状态码判断成败。** |

### 4.2 参数使用说明

> filters 至少提供一个有效筛选条件（标题 / 地域 / 发文单位 / 发文字号 / URL 网址 / 日期 / 文件主题标签 / 时效性），否则返回 400——报错文案会列出全部可用条件；filters.title 是标题匹配而非正文关键词：全名可精确命中；片段（如"公积金"）按模糊匹配返回多篇；地域须为行政区划规范中文名称；includeAllChildRegions=true 会纳入全部下级地域（如浙江省→各市区县文件），includeAllParentRegions=true 纳入上级（如杭州市→浙江省/全国级文件）；documentNumbers 传发文字号（如"京政发〔2022〕10号"）可精确定位文件；日期区间为闭区间，格式 YYYY-MM-DD；searchType 仅支持 policy / govSite 两值（与知识检索接口的 5 类枚举不同）；filters.validityStatuses 仅接受 EXPIRED_OR_REPEALED / NOT_YET_EFFECTIVE / OTHER 三值，传 VALID 或 EXPIRED 会返回 400（当前无法按「现行有效」正筛，需自行排除已失效项）；dataScope.policyFileUrls 须在 searchType 含 govSite 时才允许传入；limit 是本次返回条数而非匹配总量；需要翻页请细化条件，本接口暂无分页参数，响应也不返回 total，调用方无法从响应判断是否被截断。

> documentNumber 可能为空；为空时请用标题全名定位，不把缺失文号当作没有此文件。发布或实施机构有多个时，真实返回可能以 ## 分隔。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| ret | 1 | Integer | 是 | 状态标识 |
| code | 200 | Integer | 是 | 业务状态码（200 成功） |
| requestId | req_20261027175413_ee5ovr668 | String | 是 | 请求追踪 ID |
| content | { … } | Object | 是 | 业务数据体 |
| content.policyCount | 3 | Integer | 是 | 本次返回的政策条数 |
| content.policies | [ … ] | Array | 是 | 文件条目数组 |
| content.policies[].encryptedFileId | 0072195356 | String | 是 | 文件定位凭证（后续接口的入参） |
| content.policies[].searchType | policy | String | 是 | 材料类型（policy/govSite） |
| content.policies[].contentPreview | 北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知 中国散装水泥推… | String | 是 | 内容预览片段 |
| content.policies[].contentPreviewType | CONTENT_SNIPPET | String | 是 | 预览类型（CONTENT_SNIPPET 片段） |
| content.policies[].contentLength | 32780 | Integer | 是 | 正文字符数 |
| content.policies[].sourceUrl | https://chinabca.com/front/detail?id=159… | String | 是 | 原始来源网址 |
| content.policies[].title | 北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知 | String | 是 | 标题 |
| content.policies[].region | 北京市 | String | 是 | 地域 |
| content.policies[].documentNumber | 京政发〔2022〕10号 | String | 条件 | 发文字号（部分文件可能为空，可用标题 / 来源网址定位） |
| content.policies[].issuingAuthority | 北京市人民政府 | String | 条件 | 发布机关 |
| content.policies[].publicationDate | 2026-10-23 | String | 条件 | 发布日期 |
| content.policies[].writtenDate | 2022-02-22 | String | 条件 | 成文日期 |
| content.policies[].effectiveDate | — | — | 条件 | — |
| content.policies[].expirationDate | — | — | 条件 | — |
| content.policies[].policyTopicTags | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| content.policies[].validityStatus | OTHER | String | 条件 | 时效状态，实测取值 EXPIRED_OR_REPEALED（已失效或废止）/ NOT_YET_EFFECTIVE（尚未生效）/ OTHER（其他） |

注：共 3 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空，类型及是否返回以实际响应为准。

### 5.2 成功返回示例

```json
{
  "ret": 1,
  "code": 200,
  "requestId": "req_...",
  "content": {
    "policyCount": 3,
    "policies": [
      {
        "encryptedFileId": "0072195356",
        "searchType": "policy",
        "contentPreview": "北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知..."
      }
    ]
  }
}
```

### 5.3 空结果返回示例

示例说明：条件交集为空，放宽条件重试

```json
{
  "ret": 1,
  "code": 200,
  "content": {
    "policyCount": 0,
    "policies": []
  }
}
```

## 第六章 调用示例

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/policy-data/v1/policies/filter' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "filters": {
    "title": "住房公积金管理办法",
    "regions": {
      "values": [
        "北京市"
      ],
      "includeAllChildRegions": true
    }
  },
  "searchType": [
    "policy"
  ],
  "limit": 3
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/open-api/maas/policy-data/v1/policies/filter",
    headers={"api-key": "sk-你的KEY"},
    json={
      "filters": {
        "title": "住房公积金管理办法",
        "regions": {
          "values": [
            "北京市"
          ],
          "includeAllChildRegions": true
        }
      },
      "searchType": [
        "policy"
      ],
      "limit": 3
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
    "policyCount": 3,
    "policies": [
      {
        "encryptedFileId": "0072195356",
        "searchType": "policy",
        "contentPreview": "北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知..."
      }
    ]
  }
}
```

示例说明：条件交集为空，放宽条件重试

```json
{
  "ret": 1,
  "code": 200,
  "content": {
    "policyCount": 0,
    "policies": []
  }
}
```

```json
{
  "ret": -1,
  "code": 400,
  "message": "filters：至少提供标题、地域、发文单位、发文字号、URL网址、日期、文件主题标签或时效性中的一个筛选条件",
  "content": null
}
```

## 第七章 错误说明

### 7.1 业务错误

| 场景 | 返回 | 处理建议 |
|---|---|---|
| filters 无有效条件 | ret=-1, code=400 | 报错文案列出全部 9 类可用条件，按提示补充 |
| searchType 含非法值 | ret=-1, code=400「仅支持 policy、govSite」 | 改用合法枚举 |
| policyFileUrls 未配 govSite | ret=-1, code=400 | 须 searchType 含 govSite 才允许传 |

### 7.2 HTTP 状态码

| 状态码 | 说明 | 处理建议 |
|---|---|---|
| 200 | 状态正常，从结构体读取内容即可（业务成败仍需校验业务码） | — |
| 401 | 身份校验失败，签名验证失败，缺少授权参数 | 检查 api-key 是否正确、是否置于请求头 |
| 403 | 身份校验成功，对请求的接口无权限 | 确认 Key 类型与接口匹配 |
| 429 | 服务器繁忙 / 触发限流 / 余额不足 | 勿重试；实名认证领积分或稍后再试 |
| 500 | 服务异常 | 先确认上次请求结果，持续失败联系平台支持 |
