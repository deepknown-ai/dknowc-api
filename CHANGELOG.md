# 更新日志

本仓记录深知 MaaS 公开接口文档与示例的对外可见变化。接口契约以 [docs/apis/all.md](docs/apis/all.md) 与线上文档站为准，接口增减先更新该目录。

## 2026-12-17 增补能力形态目录

- 新增 `skills/`：8 个 Agent Skill 目录（目录名 = 去 `dknowc-` 前缀的 slug）；先提交完整样例 `skills/official-doc-writer/`（深知公文写作 3.9.19），其余 7 个为骨架。
- 新增 `agents/office-assistant/`、`mcp/dknowc-workbench/`、`dsh-plugins/dsh/` 骨架（下一批灌入）。
- README 新增「能力形态：Skill / Agent / MCP / DSH 插件」与资产映射表。
- 新增目录的 `.gitignore` 覆盖 `__pycache__/`、`.DS_Store`、`_backup*/`、`public/` 等。

## 2026-12-17 首次发布

- 镜像 MaaS 公开接口文档：**27 个接口（7 组）+ `all.md` 总目录**。
- 收录鉴权说明 `docs/auth/apikey.md`（含本机 Key 检查/保存脚本 `maas-key.mjs`、短信注册脚本 `register_key.mjs`）。
- 收录 MCP 接入文档 `docs/mcp/dknowc-workbench.md`：端点、传输、9 个工具与授权边界。
- 新增 5 个可直接运行的 curl 示例（可信搜索 / 反思搜索 / 规范性文件筛选 / 原子搜索 / 政务事项检索）。
- 采用 MIT License。
