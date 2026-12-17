# 一致性分析

> 根据子玄2026-11-16交付的接口HTML正文同步整理。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/policy-consistency-analyze.html)

## 第一章 文档介绍

### 1.1 阅读指南

- 本文档面向需要接入「一致性分析」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。

- 调用前准备：账户级 API Key 可直接调用本接口，无需单独接口授权。

- 建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

- 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。

- 按次计量：分析成功（含零匹配、空结果）50 积分；FAIL 计 0。本接口未承诺幂等，重复调用可能重复计量，失败后不要盲目重试。

- 凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

对本体文件与上、下位文件做**段落级匹配**，返回哪些本体段落命中了哪些上下位段落。

> **能力边界（实测）**：本接口只做「段落是否匹配」，**不判定一致性或冲突**。返回结构仅含 `targetSection` 与 `matchedSections`，没有「一致 / 冲突 / 抵触」这类结论字段。对语义直接对立的条款（如一条规定「应当公开」、另一条规定「可以不公开」），实测 `matchedSections` 为空数组，接口不会指出二者冲突。需要冲突判断时请由调用方自行比对匹配到的段落文本。
>
> `matchedSections` 为空数组表示该本体段落未匹配到任何上下位段落，属正常返回（按零匹配计费），不是调用失败。

接口地址

POST
`https://open.dknowc.cn/llm-api/proxy-post/policy-consistency-analyze/zhiyuan`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | sk-xxxxxxx*** | String | 必填 | API 访问密钥，从深知智能 MaaS 服务系统获取（账户级 GLOBAL Key） |
| Content-Type | application/json | String | 必填 | 请求体类型 |

### 3.2 最小请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| serviceType | consistencyAnalyze | string | 是 | 固定服务类型。 |
| targetFile | {"title": "示例市管理办法", "content": "第一条 示例正文。"} | object | 是 | 本体文件。 |
| targetFile.title | 示例市管理办法 | string | 是 | 本体标题。 |
| targetFile.content | 第一条 示例正文。 | string | 是 | 本体正文。 |

### 3.3 最小调用示例

```bash
curl -X POST 'https://open.dknowc.cn/llm-api/proxy-post/policy-consistency-analyze/zhiyuan' \
  -H 'api-key: sk-你的KEY' \
  -H 'Content-Type: application/json' \
  -d '{
  "serviceType": "consistencyAnalyze",
  "targetFile": {
    "title": "示例市能源管理办法",
    "content": "第一条 为规范能源管理，制定本办法。\n第二条 市发展改革部门负责本办法实施。"
  }
}'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/llm-api/proxy-post/policy-consistency-analyze/zhiyuan",
    headers={"api-key": "sk-你的KEY"},
    json={
      "serviceType": "consistencyAnalyze",
      "targetFile": {
        "title": "示例市能源管理办法",
        "content": "第一条 为规范能源管理，制定本办法。\n第二条 市发展改革部门负责本办法实施。"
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
| serviceType | consistencyAnalyze | string | 是 | 固定服务类型。 |
| targetFile | {"title": "示例市管理办法", "content": "第一条 示例正文。"} | object | 是 | 本体文件。 |
| targetFile.title | 示例市管理办法 | string | 是 | 本体标题。 |
| targetFile.content | 第一条 示例正文。 | string | 是 | 本体正文。 |
| upperFiles | [] | array | 否 | 上位文件列表。 |
| upperFiles[].title | 示例省管理条例 | string | 否 | 上位文件标题。 |
| upperFiles[].content | 第一条 示例上位正文。 | string | 否 | 上位文件正文。 |
| lowerFiles | [] | array | 否 | 下位文件列表。 |
| lowerFiles[].title | 示例区实施细则 | string | 否 | 下位文件标题。 |
| lowerFiles[].content | 第一条 示例下位正文。 | string | 否 | 下位文件正文。 |

### 4.2 参数使用说明

- serviceType 固定传 consistencyAnalyze；targetFile.title 与 targetFile.content 均必填；

- upperFiles 可选，不传时仍返回本体段落，matchedSections 全为空即 EMPTY（按 50 积分计）；

- 匹配结果在响应顶层 results，不在 content 内；每个本体段落对应一条 targetSection；

- matchedSections 为空数组表示该段落无匹配，是判空依据。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| ret | 0 | Integer | 是 | 状态标识 |
| message | 分析完成 | String | 是 | 处理消息（成功时为说明或 success，失败时为原因） |
| requestId | req_20261116173140_me29nc482 | String | 是 | 请求追踪 ID |
| results | [ … ] | Array | 是 | 嵌套对象，见子字段 |
| results[].targetSection | { … } | Object | 是 | 本体段落 |
| results[].targetSection.relationType | target | String | 是 | 关联关系类型 |
| results[].targetSection.sectionId | s_001 | String | 是 | 段落标识 |
| results[].targetSection.sectionContent | 第一条 为规范能源管理，制定本办法。 | String | 是 | 段落原文 |
| results[].targetSection.paragraphIndex | 0 | Integer | 是 | 段落序号 |
| results[].targetSection.startIndex | 0 | Integer | 是 | 开始字符序号 |
| results[].targetSection.endIndex | 17 | Integer | 是 | 结束字符序号 |
| results[].matchedSections | [ … ] | Array | 是 | 命中的上下位段落；空数组表示该段落无匹配（判 EMPTY 依据） |

注：共 1 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空。

### 5.2 响应示例

 **✓ 成功**  **○ 空结果** ret=0 且 results 非空；无对比文件时也会返回本体段落，matchedSections 全空即 EMPTY

```json
{
  "ret": 0,
  "message": "分析完成",
  "requestId": "req_20261116173017_06zbt4468",
  "results": [
    {
      "targetSection": {
        "relationType": "target",
        "sectionId": "s_001",
        "sectionContent": "第一条 为规范能源管理，制定本办法。",
        "paragraphIndex": 0,
        "startIndex": 0,
        "endIndex": 17
      },
      "matchedSections": []
    }
  ]
}
```

```json
{
  "ret": 0,
  "message": "分析完成",
  "results": [
    {
      "targetSection": {
        "sectionId": "s_001",
        "sectionContent": "第一条 为规范能源管理，制定本办法。"
      },
      "matchedSections": []
    }
  ]
}
```

matchedSections 全为空即 EMPTY

## 第六章 错误说明

### 6.1 业务错误

| 场景 | 返回 | 处理建议 |
|---|---|---|
| 缺少 targetFile 等必填参数 | HTTP 200 / ret=500 | 补齐 serviceType 与 targetFile；不以 HTTP 200 判成功 |
| 相似度计算失败 | HTTP 422 / code=10002 | 检查输入正文 |
| 分析任务超时 | HTTP 422 / code=10009 | 缩小输入或联系维护方 |
| 鉴权失败 | HTTP 401 | 检查 api-key |

### 6.2 HTTP 状态码

| 状态码 | 说明 | 处理建议 |
|---|---|---|
| 200 | 状态正常，从结构体读取内容即可（业务成败仍需校验业务码） | — |
| 401 | 身份校验失败，签名验证失败，缺少授权参数 | 检查 api-key 是否正确、是否置于请求头 |
| 403 | 身份校验成功，对请求的接口无权限 | 确认 Key 类型与接口匹配 |
| 429 | 服务器繁忙 / 触发限流 / 余额不足 | 勿重试；实名认证领积分或稍后再试 |
| 500 | 服务异常 | 先确认上次请求结果，持续失败联系平台支持 |
