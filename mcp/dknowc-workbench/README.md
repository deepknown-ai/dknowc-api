# 深知可信工作台 MCP

**给支持 MCP 的 AI 客户端：把 9 个“深知可信”工具接进你的助手，直接查政策原文、做深度研究、取公文大纲、筛政策、查政务事项。**

版本 **1.10.1**（服务版本）｜ 渠道 **GitHub**

## 能做什么

| 工具 | 用途 |
|---|---|
| `trusted_search` | 可信搜索：查政策文件原文、法规条文、标准与权威依据 |
| `deep_query` | 深度研究：多地区/多政策对比、系统梳理 |
| `doc_outline` | 公文写作大纲与搜索建议（起草报告、总结、计划、方案、讲话稿前先出结构） |
| `policy_filter` | 规范性文件条件筛选（地域/标题/字号/发文机关） |
| `policy_document` | 取指定政策原文/附件 |
| `gov_affair_search` | 政务事项检索 |
| `gov_affair_detail` | 政务事项详情（栏目原文） |
| `atomic_search` | 原子搜索：原始知识召回（政策/政府网站/办事/问答） |
| `create_api_key` | 为当前已授权账户创建 MaaS API Key（需单独的 OAuth 工具授权） |

> `credible_chat` 默认不注册；以客户端 `tools/list` 实际返回为准。

## 交付物长什么样

MCP 是“工具服务”，本身不产出文件；由客户端里的助手调用工具后生成答案、Word、PPT 或三页核验报告。接入配置与工具契约是交付物。

## 怎么用

1. 在 [MaaS 控制台](https://platform.dknowc.cn/auth/#/login) 获取全局 Key（或在客户端完成 OAuth 授权）。
2. 在客户端添加 HTTP MCP 服务：端点 `https://mcp.dknowc.cn/s6/mcp`，传输 Streamable HTTP，请求头 `Authorization: Bearer $DKNOWC_API_KEY`。
   ```json
   {"mcpServers":{"dknow-workbench":{"type":"http","url":"https://mcp.dknowc.cn/s6/mcp","headers":{"Authorization":"Bearer ${DKNOWC_API_KEY}"}}}}
   ```
3. 重连后调用 `initialize`、`tools/list` 确认 9 个工具，再用一个检索问题验证。

> 需要 Key；`create_api_key` 需要客户端完成单独的 OAuth 工具授权，不影响其他工具。

## 适用 / 不适用

**适合**：支持 HTTP MCP 的客户端（Claude Code、Cursor、WorkBuddy 等），需要把权威检索与政务数据接进 AI 助手。

**别指望**：不支持 MCP 的客户端请直接用 REST API（见仓库 `docs/`）；各客户端对传输/环境变量展开支持不同，配置以客户端文档为准；第三方客户端兼容性未经逐一验收。

## 技术细节

端点 `https://mcp.dknowc.cn/s6/mcp`；传输 Streamable HTTP；鉴权 Bearer GLOBAL Key；工具 9 个。详细工具参数、授权与计费边界见 [`docs/mcp/dknowc-workbench.md`](../../docs/mcp/dknowc-workbench.md)。
