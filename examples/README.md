# 示例

所有示例使用同一把全局 Key：先 `export DKNOWC_API_KEY="sk-..."`，再执行脚本。响应与错误语义以对应接口文档为准。

| 脚本 | 接口 | 说明 |
|---|---|---|
| [trusted-search.sh](trusted-search.sh) | 深知可信搜索 | `POST /open-api/maas/dependable/v2/search`，政策/政府网站检索 |
| [reflect-search.sh](reflect-search.sh) | 反思搜索 | `POST /open-api/maas/reflect-search/v1/search`，多轮检索与汇总 |
| [policy-filter.sh](policy-filter.sh) | 规范性文件条件筛选 | `POST /open-api/maas/policy-data/v1/policies/filter` |
| [atomic-search.sh](atomic-search.sh) | 原子搜索 | `POST /open-api/maas/knowledge-recall/v1/atomic`，原始知识召回 |
| [affairs-query.sh](affairs-query.sh) | 政务事项检索 | `POST /open-api/maas/gov-affairs/v1/affairs/query` |

```bash
export DKNOWC_API_KEY="sk-..."
bash examples/trusted-search.sh
```
