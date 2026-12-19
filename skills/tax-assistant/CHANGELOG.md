# 更新日志

## 2026-12-19 更新（1.0.12）

- 内核升至 1.0.8（S9 输出路径收敛：`--output` 必须落在运行目录内，越界 exit 2）。
- 政策时效性：`validityFilter` 双轨（现行/最新类查询开启）、材料版本状态（现行有效/已失效或废止/尚未生效）、答案时效四件套。
- R-6 同文号去重（同文号保留权威/最新一份，其余记「同文不同源」）+ 证据身份硬化（article_id=文章Id）。
- 合规整改：CH-07 注册引导披露（platform.dknowc.cn 第三方账号 / 密钥位置 / 注销方式）、displayName、DW-0462 `calc_tax.py --day-count` 帮助、S3 人名清理。
- 渠道统一：H1/slug/name/description 去渠道定制；`attribution.channel=github`；`DEFAULT_CHANNEL` 改为 github 渠道码 `8C8D411C-6A46-4E99-887D-87D9A1329930`。
- 对应包：`dknowc-tax-assistant-github-v1.0.12.zip`（SHA-256 `2fe35d731226dab74a615d623e45a59f3f49eec803acc8334a379670a98abcbe`）。

## 2026-12-17 首次发布（1.0.11）

- 以 GitHub 渠道发布「深知税务助手」1.0.11，与深知 MaaS 线上版本功能一致。
- 渠道标识：`github`。
- 不含用户 API Key；需要检索时按 README 在本机配置。
