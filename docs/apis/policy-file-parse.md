# 规范性文件解析

> 根据子玄2026-11-16交付的接口HTML正文同步整理。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/policy-file-parse.html)

## 第一章 文档介绍

### 1.1 阅读指南

- 本文档面向需要接入「规范性文件解析」的开发者与接入方，提供接口说明、参数含义、调用示例与返回结构。

- 调用前准备：账户级 API Key 可直接调用本接口，无需单独接口授权。

- 建议阅读顺序：接口简介 → 快速开始（五分钟上手）→ 参数说明 → 返回参数说明。

### 1.2 使用限制

- 所提供的参数与能力应在双方约定的项目及需求范围内合理使用，禁止用于其他未授权内容。

- 按次计量：解析 SUCCESS 计 20 积分；正文为空但 parseStatus=SUCCESS 当前仍计 20；FAIL 计 0。本接口未承诺幂等，重复调用可能重复计量，失败后不要盲目重试。

- 凭据仅通过请求头 api-key 传递，请勿在 URL、正文或日志中暴露。

## 第二章 接口简介

通过上传文件或 fileUrl 提取文件标题、正文和解析状态。

接口地址

POST
`https://open.dknowc.cn/llm-api/proxy-form/policy-consistency-fileparse/zhiyuan`

## 第三章 快速开始（五分钟上手）

### 3.1 请求头参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| api-key | sk-xxxxxxx*** | String | 必填 | 账户级 GLOBAL Key |
| Content-Type | multipart/form-data | String | 必填 | 表单上传，文件与文本字段同传 |

### 3.2 最小请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| file | policy.pdf | file | 否 | 与 fileUrl 二选一；支持 PDF、DOC、DOCX、TXT（实测 HTML、SVG 会被拒绝，返回「不支持的文件类型」）。 |
| fileUrl | — | string | 否 | **暂不可用**，请改用 file 上传；传该参数会被忽略并返回「参数错误：file和fileUrl不能同时为空」。 |
| title | 示例市住房公积金管理办法 | string | 是 | 附件标题。 |

### 3.3 最小调用示例

```bash
curl -X POST 'https://open.dknowc.cn/llm-api/proxy-form/policy-consistency-fileparse/zhiyuan' \
  -H 'api-key: sk-你的KEY' \
  -F 'file=@示例政策.txt' \
  -F 'title=示例市住房公积金管理办法'
```

```python
import requests

resp = requests.post(
    "https://open.dknowc.cn/llm-api/proxy-form/policy-consistency-fileparse/zhiyuan",
    headers={"api-key": "sk-你的KEY"},
    files={"file": open("示例政策.txt", "rb")},
    data={"title": "示例市住房公积金管理办法"},
    timeout=120,
)
print(resp.json())
```

## 第四章 参数说明

### 4.1 请求参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| file | policy.pdf | file | 否 | 与 fileUrl 二选一；支持 PDF、DOC、DOCX、TXT（实测 HTML、SVG 会被拒绝，返回「不支持的文件类型」）。 |
| fileUrl | — | string | 否 | **暂不可用**，请改用 file 上传；传该参数会被忽略并返回「参数错误：file和fileUrl不能同时为空」。 |
| title | 示例市住房公积金管理办法 | string | 是 | 附件标题。 |

### 4.2 参数使用说明

- file 必传；fileUrl 通道当前不可用，传了也会被忽略并返回 ret=-1、code=0「参数错误：file和fileUrl不能同时为空」；

- 支持 PDF、DOC、DOCX、TXT；HTML 与 SVG 实测会被拒绝（返回「不支持的文件类型」）；title 为附件标题，必填；

- parseStatus=SUCCESS 只表示解析流程走完，正文可能为空或仅含空白字符，判空须先去空白；

- 以 ret 判定成败：失败时 code 也可能为 0，不能据 code 判断。

当前 fileUrl 通道存在已知不可用问题，请先使用 file 上传文件；不要自动重试失败的 URL 解析请求。

## 第五章 返回参数说明

### 5.1 成功返回参数（HTTP 200）

| 参数名 | 示例值 | 参数类型 | 是否必返 | 参数描述 |
|---|---|---|---|---|
| ret | 0 | Integer | 是 | 状态标识 |
| code | 0 | Integer | 是 | 上游错误码（成功时为 0；失败样例中也可能为 0，不能用于判定成功） |
| message | success | String | 是 | 处理消息或失败原因（成功为 success） |
| requestId | req_20261116172301_wmfz9x464 | String | 是 | 请求追踪 ID |
| content | { … } | Object | 是 | 业务数据体 |
| content.title | 示例市住房公积金管理办法 | String | 是 | 标题 |
| content.content | 第一条 为规范住房公积金管理，制定本办法。 第二条 本市行政区域内住房公积金的缴… | String | 是 | 解析得到的正文；可能为空或仅含空白字符，判空须去空白 |
| content.parseStatus | SUCCESS | String | 是 | 解析状态：SUCCESS 解析流程完成 / PARTIAL 部分完成；不代表一定取到正文 |
| content.parseTime | 2026-11-16 17:23:01 | String | 是 | 解析时间 |
| content.metadata | { … } | Object | 是 | 嵌套对象，见子字段 |
| content.metadata.fileSize | 154 | Integer | 是 | 文件字节数 |
| content.metadata.pageCount | -1 | Integer | 是 | 页数（未知为 -1） |
| content.metadata.fileType | txt | String | 是 | 文件类型 |

注：共 1 份实测样本推导；「条件」= 依赖可选参数或数据存在性；「—」= 实测样本中该字段为空。

### 5.2 响应示例

 **✓ 成功**  **○ 空结果**  **✕ 失败** 以 ret=0 判定成功；code 在失败样例中也可能为 0，不可据 code 判定

```json
{
  "ret": 0,
  "code": 0,
  "message": "success",
  "requestId": "req_20261116172301_wmfz9x464",
  "content": {
    "title": "示例市住房公积金管理办法",
    "content": "第一条 为规范住房公积金管理，制定本办法。\n第二条 本市行政区域内住房公积金的缴存、提取、使用适用本办法。",
    "parseStatus": "SUCCESS",
    "parseTime": "2026-11-16 17:23:01",
    "metadata": {
      "fileSize": 154,
      "pageCount": -1,
      "fileType": "txt"
    }
  }
}
```

```json
{
  "ret": 0,
  "code": 0,
  "message": "success",
  "content": {
    "title": "空白文件测试",
    "content": "   \n",
    "parseStatus": "SUCCESS",
    "metadata": {
      "fileSize": 5,
      "pageCount": -1,
      "fileType": "txt"
    }
  }
}
```

正文为空白仍返回 SUCCESS，判空需去空白；当前仍按 20 积分计费

```json
{
  "ret": -1,
  "code": 0,
  "message": "参数错误：file和fileUrl不能同时为空",
  "requestId": "req_20261116173100_jttx34478",
  "content": null
}
```

注意 code=0，不能据 code 判断成功

## 第六章 错误说明

### 6.1 业务错误

| 场景 | 返回 | 处理建议 |
|---|---|---|
| file 未传 | ret=-1、code=0「参数错误：file和fileUrl不能同时为空」 | file 必传（fileUrl 通道当前不可用） |
| 解析失败 / 不支持的文件格式 | ret=-1、HTTP 200、content=null | 以 ret 判定失败；HTTP 非 200 一律判失败 |
| 文件大小超限 | HTTP 413 / code=10007 | 改用更小的文件 |
| 不支持的文件格式（按 HTTP 状态返回时） | HTTP 415 / code=10008 | 改用 PDF、DOC、DOCX、TXT |
| 正文为空白 | ret=0、parseStatus=SUCCESS、正文空白 | 需去空白判空；当前仍按 20 积分计费 |

### 6.2 HTTP 状态码

| 状态码 | 说明 | 处理建议 |
|---|---|---|
| 200 | 状态正常，从结构体读取内容即可（业务成败仍需校验业务码） | — |
| 401 | 身份校验失败，签名验证失败，缺少授权参数 | 检查 api-key 是否正确、是否置于请求头 |
| 403 | 身份校验成功，对请求的接口无权限 | 确认 Key 类型与接口匹配 |
| 429 | 服务器繁忙 / 触发限流 / 余额不足 | 勿重试；实名认证领积分或稍后再试 |
| 500 | 服务异常 | 先确认上次请求结果，持续失败联系平台支持 |
