# 关联规范性文件查询

> 根据子玄2026-11-16交付的接口HTML正文同步整理。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/policy-related-query.html)

## 第一章 文档介绍

### 1.1 阅读指南

- 本文档面向需要接入「关联规范性文件查询」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。

- 调用前准备：账户级 API Key 可直接调用本接口，无需单独接口授权。

- 建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

- 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。

- 按次计量：关联结果非空 10 积分；空结果 1 积分；FAIL 计 0。本接口未承诺幂等，重复调用可能重复计量，失败后不要盲目重试。

- 凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

按文件标题查询知识库中的上位、下位文件与关系树。

接口地址

POST
`https://open.dknowc.cn/llm-api/proxy-post/policy-consistency-queryRelated/zhiyuan`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | sk-xxxxxxx*** | String | 必填 | API 访问密钥，从深知智能 MaaS 服务系统获取（账户级 GLOBAL Key） |
| Content-Type | application/json | String | 必填 | 请求体类型 |

### 3.2 最小请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| serviceType | queryRelated | string | 是 | 固定服务类型，传 queryRelated。 |
| title | 示例市住房公积金管理办法 | string | 是 | 当前可用的政策标题查询方式。 |

### 3.3 最小调用示例

```bash
curl -X POST 'https://open.dknowc.cn/llm-api/proxy-post/policy-consistency-queryRelated/zhiyuan' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "serviceType": "queryRelated",
  "title": "北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知"
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/llm-api/proxy-post/policy-consistency-queryRelated/zhiyuan",
    headers={"api-key": "sk-你的KEY"},
    json={
      "serviceType": "queryRelated",
      "title": "北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知"
    },
    timeout=30,
)
print(resp.json())
```

## 第四章 参数说明

### 4.1 请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| serviceType | queryRelated | string | 是 | 固定服务类型，传 queryRelated。 |
| title | 示例市住房公积金管理办法 | string | 是 | 当前可用的政策标题查询方式。 |
| fileId |  | string | 否 | 预留字段；当前版本请使用 title 查询。 |
| filterOptions | {"includeContent": true} | object | 否 | 可选筛选。 |
| filterOptions.area | 示例市 | string | 否 | 地域筛选。 |
| filterOptions.includeContent | true | boolean | 否 | 是否包含文件正文，默认true。 |

### 4.2 参数使用说明

- serviceType 固定传 queryRelated；按文件标题查询，fileId 当前不适用；

- 目标文件查无时返回 ret=0、content=null、message「未找到相关文件」，按空结果处理（计 1 积分）；

- filterOptions.includeContent=true 时上位文件正文随包返回，体积明显变大，默认 false；

- content 含 targetFile、upperPolicies、lowerPolicies、relationTree 四部分。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| ret | 0 | Integer | 是 | 状态标识 |
| message | — | — | 条件 | 处理消息（成功时为说明或 success，失败时为原因） |
| requestId | req_20261116173042_u1lsoc470 | String | 是 | 请求追踪 ID |
| content | { … } | Object | 是 | 业务数据体 |
| content.targetFile | { … } | Object | 是 | 嵌套对象，见子字段 |
| content.targetFile.fileId | 0072195356 | String | 是 | 规范性文件 ID |
| content.targetFile.title | 北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知 | String | 是 | 标题 |
| content.targetFile.area | 北京市 | String | 是 | 地域 |
| content.targetFile.level | 省级 | String | 是 | 层级（区县级 / 市级 / 省级） |
| content.upperPolicies | [ … ] | Array | 是 | 上位文件列表 |
| content.upperPolicies[].relationType | upper | String | 是 | 关联关系类型 |
| content.upperPolicies[].title | 国家发展改革委 国家能源局关于印发《“十四五”现代能源体系规划》的通知 | String | 是 | 标题 |
| content.upperPolicies[].area | 中国 | String | 是 | 地域 |
| content.upperPolicies[].level | 国家级 | String | 是 | 层级（区县级 / 市级 / 省级） |
| content.upperPolicies[].validityStatus | 现行有效 | String | 是 | 时效状态 |
| content.upperPolicies[].content | 国家发展改革委 国家能源局关于印发《“十四五”现代能源体系规划》的通知 发改… | String | 是 | 业务数据体 |
| content.lowerPolicies | [ … ] | Array | 是 | 下位文件列表 |
| content.relationTree | [ … ] | Array | 是 | 上下位关系树 |
| content.relationTree[].relationType | upper | String | 是 | 关联关系类型 |
| content.relationTree[].level | 国家级 | String | 是 | 层级（区县级 / 市级 / 省级） |
| content.relationTree[].policies | [ … ] | Array | 是 | 该层级下的文件列表 |
| content.relationTree[].policies[].title | 国家发展改革委 国家能源局关于印发《“十四五”现代能源体系规划》的通知 | String | 是 | 标题 |

注：共 1 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空。

### 5.2 响应示例

 **✓ 成功**  **○ 空结果** ret=0 且 content 非空；content=null 表示未找到该文件

```json
{
  "ret": 0,
  "message": null,
  "requestId": "req_20261116172305_x9o8an466",
  "content": {
    "targetFile": {
      "fileId": "0072195356",
      "title": "北京市人民政府关于印发《北京市“十四五”时期能源发展规划》的通知",
      "area": "北京市",
      "level": "省级"
    },
    "upperPolicies": [
      {
        "relationType": "upper",
        "title": "国家发展改革委 国家能源局关于印发《“十四五”现代能源体系规划》的通知",
        "area": "中国",
        "level": "国家级",
        "validityStatus": "现行有效",
        "content": null
      }
    ],
    "lowerPolicies": [],
    "relationTree": [
      {
        "relationType": "upper",
        "level": "国家级",
        "policies": []
      }
    ]
  }
}
```

```json
{
  "ret": 0,
  "message": "未找到相关文件",
  "requestId": "req_20261116173056_7d1ia7474",
  "content": null
}
```

标题查无对应文件：ret=0 + content=null，按 EMPTY 计 1 积分

## 第六章 错误说明

### 6.1 业务错误

| 场景 | 返回 | 处理建议 |
|---|---|---|
| 未找到关联文件 | ret=0、content=null、message「未找到相关文件」 | 按空结果处理（计 1 积分） |
| 文件 ID 不存在 | HTTP 404 / code=10004 | 当前版本请改用 title 查询 |
| 地域信息无效 | HTTP 400 / code=10005 | 核对地域名称 |
| 鉴权失败 | HTTP 401 | 检查 api-key |

### 6.2 HTTP 状态码

| 状态码 | 说明 | 处理建议 |
|---|---|---|
| 200 | 状态正常，从结构体读取内容即可（业务成败仍需校验业务码） | — |
| 401 | 身份校验失败，签名验证失败，缺少授权参数 | 检查 api-key 是否正确、是否置于请求头 |
| 403 | 身份校验成功，对请求的接口无权限 | 确认 Key 类型与接口匹配 |
| 429 | 服务器繁忙 / 触发限流 / 余额不足 | 勿重试；实名认证领积分或稍后再试 |
| 500 | 服务异常 | 先确认上次请求结果，持续失败联系平台支持 |
