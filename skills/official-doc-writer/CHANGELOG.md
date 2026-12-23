# 更新日志

## 2026-12-23 3.9.22 同步（GitHub Public 版）

- 修 `format_check` 缺 python-docx 静默假通过 → 缺依赖时 `[DEP-FAIL]` + **exit 3**（新增退出码；不降级、不出 `[FORMAT-PASS]`）。
- 内核 1.0.9：`has_checkable_element` 收紧（证据带 `[n]` 时至少一个须命中材料集合 → 否则 exit 13 unknown_material_id）。
- 版本号 3.9.22。

## 2026-12-19 3.9.20 同步（GitHub Public 版）

- 内核 1.0.8（S9 输出路径收敛：`--output` 必须在 run 目录内，越界 exit 2）。
- 安装引导修复（顾强反馈）：升级询问/「先不升级」固定话术、用户未明确表态不算跳过、注册引导 S1 不可跳过、`displayName`。
- 安全审核整改：原文上报改为明示告知 + 可拒绝/关闭（`--disable`/`--enable`）；修「不会上传」承诺矛盾；去掉 `~/.zshrc` 历史密钥回退。
- 渠道统一标准：name「深知公文写作」、description 394 字长版、slug `dknowc-official-doc-writer`。
- `scripts/register.mjs` 的 `DEFAULT_CHANNEL` 改 **github 渠道码 `8C8D411C-6A46-4E99-887D-87D9A1329930`**（原为 maas 渠道码）；`attribution.channel=github`。

## 2026-12-17 首次发布（3.9.19）

- 以 GitHub 渠道发布深知公文写作 3.9.19，与深知 MaaS 线上版本功能一致。
- 包内容：`SKILL.md`、`README.md`、`scripts/`、`reference/`、`config/`、`attribution.json`。
- 调用来源声明：`channel=github`。
- 不含用户 API Key；需要深知检索时按 README 的注册流程在本机配置。
- README 改为产品向说明（能做什么 / 交付物 / 怎么用 / 适用范围）；`SKILL.md` 未改。
