# 规范性文件查询关联政务事项

> v1.4 · [接口目录](all.md) · [Key获取](../auth/apikey.md) · [网页文档](https://platform.dknowc.cn/static/api-docs/portal-policy-related-items.html)

按真实文件ID、版本ID或政策名称定位DT政策，唯一候选时返回关联政务事项，多候选时返回文件候选供消歧。

## 接入

POST `https://open.dknowc.cn/open-api/maas/portal/v1/knowledge/policy/related/items`

账户级GLOBAL Key，无需单独接口授权。Content-Type: application/json。

```bash
curl -X POST 'https://open.dknowc.cn/open-api/maas/portal/v1/knowledge/policy/related/items' \
  -H "api-key: $MAAS_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
  "fileId": "55801845"
}'
```

```python
import os
import requests

response = requests.post(
    'https://open.dknowc.cn/open-api/maas/portal/v1/knowledge/policy/related/items',
    headers={"api-key": os.environ["MAAS_API_KEY"]},
    json={'fileId': '55801845'},
    timeout=45,
)
response.raise_for_status()
print(response.json())
```

## 请求字段

| 参数 | 类型 | 必填/必返 | 说明 |
|---|---|---|---|
| fileId | string | 否/条件必填 | 条件必填：可单独提供或与versionId联合提供；不可与filters.title混用。真实正 Long 十进制字符串，范围1至9223372036854775807；拒绝数字、零、负数、前导零、科学计数法、空格、溢出和加密/混淆ID。 |
| versionId | string | 否/条件必填 | 条件必填：可单独提供或与fileId联合提供；不可与filters.title混用。真实正 Long 十进制字符串，范围1至9223372036854775807；拒绝数字、零、负数、前导零、科学计数法、空格、溢出和加密/混淆ID。 |
| searchType | string | 否/条件必填 | 省略或精确为policy，不能传数组或govSite。 |
| filters | object | 否/条件必填 | 名称模式必填；ID模式可省略，空对象不添加筛选。 |
| filters.title | string | 否/条件必填 | 名称模式必填，与ID互斥；非空白且不超过2000字符。 |
| filters.regions | object | 否/条件必填 | 名称模式可选，只包含values。 |
| filters.regions.values | array | 是 | 父对象存在时必填，1至50项非空字符串，各项最多2000字符，地域名称精确匹配。 |
| filters.regions.values[] | string | 是 | 每一地域名称非空白且不超过2000字符；不扩展上下级。 |
| filters.issuingAuthorities | array | 否/条件必填 | 仅名称模式；1至50项非空字符串，各项不超过2000字符，单位名称部分匹配。 |
| filters.issuingAuthorities[] | string | 是 | 非空白且不超过2000字符；同数组多值OR。 |

## 响应字段

| 参数 | 类型 | 必填/必返 | 说明 |
|---|---|---|---|
| ret | integer | 是 | 成功1；失败-1。 |
| code | integer | 是 | 业务码：成功200；失败400、422或500。HTTP状态通常仍为200。 |
| requestId | string | 是 | 最终请求ID，与响应头 `X-Trace-Id` 一致。 |
| content | object | 是 | 成功为结果对象；失败为null。 |
| message | string | 否/条件必填 | 失败时必返具体提示；成功信封不定义此字段。 |
| content.policies | array | 是 | 成功时始终存在；文件候选或关联文件，无结果为空数组。 |
| content.policies[].searchType | string | 是 | 当前固定policy。 |
| content.policies[].fileId | string | 是 | 唯一可用生效文件真实ID。真实正 Long 十进制字符串，范围1至9223372036854775807；拒绝数字、零、负数、前导零、科学计数法、空格、溢出和加密/混淆ID。 |
| content.policies[].versionId | string | 是 | DT版本真实ID，同文件多版本分别返回。真实正 Long 十进制字符串，范围1至9223372036854775807；拒绝数字、零、负数、前导零、科学计数法、空格、溢出和加密/混淆ID。 |
| content.policies[].title | string | 是 | 生效文件展示标题，按首次读取行为取值，不借用版本标题。 |
| content.policies[].region | string | 是 | 合格地域标签展示名去重后用英文逗号拼接，无值为null。 |
| content.policies[].issuingAuthority | string | 是 | 发文单位标签展示名去重后用英文逗号拼接，无值为null。 |
| content.recommendationItems | array | 是 | 成功时始终存在；事项候选或关联事项，无结果为空数组。 |
| content.recommendationItems[].itemId | string | 是 | 事项真实ID，按ID去重。真实正 Long 十进制字符串，范围1至9223372036854775807；拒绝数字、零、负数、前导零、科学计数法、空格、溢出和加密/混淆ID。 |
| content.recommendationItems[].title | string | 是 | 事项名称，可保留历史空字符串。 |
| content.recommendationItems[].region | string | 是 | 地域标签展示名，空白回退标签名称，标签缺失为null。 |
| content.recommendationItems[].unit | string | 是 | 优先事项单位展示文字，空白依次回退实施单位标签展示名、标签名称。 |

## 结果判定与积分

HTTP成功并沿用平台既有明确错误否决后，只按 $.content.recommendationItems 的非空状态区分：非空为成功有结果（FOUND），为空为成功无结果（EMPTY）；路径缺失、响应无法解析等无法判定的情况按未决零价处理。

无匹配、多候选待选择、唯一候选但无关联，只要本接口指定的关联结果字段为空，均归成功无结果（EMPTY），1积分/次；候选数组本身不另作判定。

成功有结果10积分/次，成功无结果1积分/次；平台识别的失败及未决0积分。一次请求只按一个结果档位计费，返回多条关联关系不累加；重复调用和重试分别计费。账户免计费策略另计，实际以调用时有效配置及账单为准。

仅采用平台现有判定，不额外校验候选数量、起点对象存在性、完整业务信封或结果完整性，不要求上游增加 result。业务 complete=false 或告警不单独改变收费档位；HTTP传输未完成仍按平台既有规则处理。不递归核验数组元素有效性或严格校验字段类型，异常类型按现有非空规则处理。

### 成功有结果（10积分）

协议结构示例，ID不保证当前存在。

```json
{
  "requestId": "example-policy-success",
  "ret": 1,
  "code": 200,
  "content": {
    "policies": [
      {
        "searchType": "policy",
        "fileId": "101",
        "versionId": "201",
        "title": "示例政策甲",
        "region": "示例地域甲",
        "issuingAuthority": null
      }
    ],
    "recommendationItems": [
      {
        "itemId": "301",
        "title": "示例事项甲",
        "region": "示例地域甲",
        "unit": "示例单位甲"
      },
      {
        "itemId": "302",
        "title": "示例事项乙",
        "region": "示例地域甲",
        "unit": null
      }
    ]
  }
}
```

### 成功无结果（1积分）

协议结构示例，ID不保证当前存在。

```json
{
  "requestId": "example-empty",
  "ret": 1,
  "code": 200,
  "content": {
    "policies": [],
    "recommendationItems": []
  }
}
```

### 失败（0积分）

协议结构示例，ID不保证当前存在。

```json
{
  "requestId": "example-policy-invalid",
  "ret": -1,
  "code": 400,
  "message": "请提供 fileId、versionId 或 filters.title；标题不能与标识混用。",
  "content": null
}
```

## 使用说明

- 使用账户级GLOBAL Key，无需单独接口授权；公开不代表匿名调用。
- 请求与响应为UTF-8 JSON。未使用的字段应省略；显式null不等于未传。真实ID不能替换为其他接口的加密ID。
- 名称模式可能返回多个候选；选择真实ID再次查询属于一次新的收费请求。地域及单位筛选用于名称定位，不能作为ID模式的关联结果过滤器。
- 不提供page、pageSize、limit、total等公开分页参数；现有请求字段及返回结构保持。
- 上游通常以ret=1、code=200表示成功；HTTP200也可能携带业务错误。平台计费执行下述现有规则，不新增完整信封校验。
- HTTP成功并沿用平台既有明确错误否决后，只按 $.content.recommendationItems 的非空状态区分：非空为成功有结果（FOUND），为空为成功无结果（EMPTY）；路径缺失、响应无法解析等无法判定的情况按未决零价处理。
- 无匹配、多候选待选择、唯一候选但无关联，只要本接口指定的关联结果字段为空，均归成功无结果（EMPTY），1积分/次；候选数组本身不另作判定。
- 成功有结果10积分/次，成功无结果1积分/次；平台识别的失败及未决0积分。一次请求只按一个结果档位计费，返回多条关联关系不累加；重复调用和重试分别计费。账户免计费策略另计，实际以调用时有效配置及账单为准。
- 仅采用平台现有判定，不额外校验候选数量、起点对象存在性、完整业务信封或结果完整性，不要求上游增加 result。业务 complete=false 或告警不单独改变收费档位；HTTP传输未完成仍按平台既有规则处理。不递归核验数组元素有效性或严格校验字段类型，异常类型按现有非空规则处理。
- 响应样例是协议结构示意，不代表对应ID在当前环境存在或必然得到相同结果。上游可能返回部分结果或告警，请结合业务用途阅读；平台不把业务完整性作为额外收费条件。
- `X-Trace-Id`（链路）与 `X-Maas-Event-Id`（事件）只用于日志关联，不提供认证或计费去重。客户端建议超时 ≥90 秒；上游数据慢时实测约 61 秒才返回 504 UPSTREAM_TIMEOUT，后台查询预算不等于整条代理链总超时。
- 只查询DT政策与政务事项；两方向匹配规则可能不同，不保证查询结果完全对称。
- 政务事项反查文件的既有上游合同限制最多30个不同文件；具体业务错误沿上游响应，平台不新增此项验证。

## 业务错误

| 码 | 说明 | 处理 |
|---|---|---|
| 400 | 请求体不是有效的 JSON。 | 修正JSON语法及多余内容。 |
| 400 | requestBody 必须为对象。 | 提供JSON对象，不能用null、数组、字符串或空请求体。 |
| 400 | <path> 必须为对象。 | 检查filters及regions类型。 |
| 400 | <path>.<name> 为未知字段。 | 移除未知字段、跨方向字段及分页字段。 |
| 400 | <field> 必须为非空字符串，长度不超过2000。 | 检查ID、标题及筛选数组元素类型与长度，省略不用字段。 |
| 400 | <field> 必须为1至50项的字符串数组。 | 提供1至50项有效字符串，重复项也计数。 |
| 400 | filters.regions.values 不能为空。 | 提供regions时必须包含有效values数组。 |
| 400 | 请求参数格式无效。 | 核对字段结构及类型。 |
| 400 | 标识必须为正 Long 十进制字符串。 | 使用真实合法ID字符串。 |
| 400 | 地域和单位仅用于标题消歧。 | 删除ID模式的地域和单位筛选，或改用名称模式。 |
| 422 | 文件版本 <versionId> 未关联可用生效文件，无法返回完整结果。 | 记录requestId，由数据维护方修正生效关系及文件状态；不丢弃异常版本当成功。 |
| 422 | 文件版本 <versionId> 关联多个可用生效文件 [<fileIds>]，无法返回完整结果。 | 记录requestId，由数据维护方核对多个生效文件关系；整次失败。 |
| 422 | 版本发文字号数据无法按源接口读取。 | 核对首次非空白文号和多行文号数据，修正后重试。 |
| 422 | 关联查询超时，请缩小查询范围后重试。 | 名称模式增加地域/单位条件；ID模式结合日志优化查询或处理数据。 |
| 422 | 关联查询游标未推进。 | 联系服务维护方检查分页及读取，避免连续自动重试。 |
| 422 | 关联记录标识缺失。 | 联系数据和服务维护方；客户端无法通过补字段修复。 |
| 500 | 关联查询未完成，请稍后重试。 | 记录requestId、条件及耗时，可退避重试；持续失败联系运维。 |
| 400 | 请提供 fileId、versionId 或 filters.title；标题不能与标识混用。 | 选择一种合法文件定位方式。 |
| 400 | searchType 仅支持 policy；当前接口只查询 DT。 | 省略searchType或传字符串policy。 |
| 400 | filters.title 需包含字母或数字。 | 提供含有效汉字、字母或数字的文件名称。 |
