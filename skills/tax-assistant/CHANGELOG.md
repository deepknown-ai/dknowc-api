# 更新日志

## 2026-12-23 更新（1.0.13）

- 报告内核升至 1.0.9 rev2（`--contract` → kernel_version 1.0.9）：自检证据材料编号越界拦截（`[9999] …第一条` 不再放行）。
- `check_answer.py` 隐私硬拦截：未脱敏 18 位身份证号 / 11 位手机号 → exit 1，`absolute_review` 不可放行。
- `calc_tax.py` 新增 `--mode bonus --bonus <金额>`：全年一次性奖金单独计税（÷12 月度税率表 7 档 + 速算 + 临界点预警，36,000→1080 / 36,001→3390.10）。
- `tax_search.py`：`--file` 标题自动剥部委前缀；默认按标题调 `policy-filter` 补 `validityStatus`（`_tax.validity_enrich`，`--no-validity-enrich` 可关）。
- `merge_search_results.py`：段内超集去重加「多出部分 ≤40 字且无句末标点」前置条件，合法长段不再被当污染丢弃（短段为长段真子集时弃短留长）。
- 对应包 `dknowc-tax-assistant-github-v1.0.13.zip`（SHA-256 `dd06f4b9c70e5409dffb05f03d597f198af21df556f76eb89b0f509d0bb6fbc9`）。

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
