# 更新日志

## 2026-12-24 1.6.12 同步（GitHub Public 版）

- OAuth 登录接入：新增 `common/oauth.py` + `common/auth.py`（固定 Public Client `dknowc-skill-oauth`、PKCE S256、动态 loopback、共享 `~/.config/dknowc/oauth.json` 0600）；六个检索入口 `--auth-mode auto|oauth|api-key`；`initialize.py` 增 `auth_mode`/`oauth`/`oauth_login_command`、`api_key_source="oauth"`。
- OAuth 引导顺序：`auth_mode=none` 必须先走 OAuth；MCP `create_api_key` 仅作 OAuth 不可用/拒绝/无浏览器的回退。
- 内核 1.0.10 rev3：保留 0511 过程条四步 / 0512 弹窗片段+高亮 / 0525 UTF-8；回退 0513/0526（专库已引用卡摘录默认展开、未引用材料全量段落 = 1.0.9 展示）。
- 平台方人名清理（oauth docstring「平台确认」）。
- 版本号 1.6.12（188 文件）。

## 2026-12-23 1.6.10 同步（GitHub Public 版）

- 内核 **1.0.9 rev2**：自检证据带集合外 `[n]` 且无一命中 → exit 13（`unknown_material_id`）；1.0.8 起 `--output` 必须落在 run 目录内（run 外绝对路径 / `../` → exit 2）。
- 渠道内容统一：README 标题、渠道自称、渠道码文案、slug 去渠道化；`attribution.channel=github`、`DEFAULT_CHANNEL=8C8D411C-6A46-4E99-887D-87D9A1329930`（github 渠道码）。
- 含 1.6.8 / 1.6.9 整改：清内部人名（S3）、ZIP 时间戳归一 1980-01-01、注册口令改 CSPRNG（`node:crypto` `randomInt`，S10）。
- 版本号 1.6.10。
- 2026-12-23 渠道复改：删除 3 个 `.gitkeep` 占位文件（`ppt-assistant/official-docs/output/.gitkeep`、`…/search-results/.gitkeep`、`ppt-assistant/projects/.gitkeep`）→ 包体 186 文件（平台不收 .gitkeep）。

## 2026-12-17 首次发布（1.6.7）

- 以 GitHub 渠道发布「深知晓办公助手（Skill）」1.6.7，与深知 MaaS 线上版本功能一致。
- 渠道标识：`github`。
- 不含用户 API Key；需要检索时按 README 在本机配置。
