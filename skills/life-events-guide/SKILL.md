---
name: "人生大事办事指南"
slug: "life-events-guide"
display_name: "人生大事办事指南"
display_name_en: "life events gov affairs guide"
description: "从出生到身故的全生命周期政务办事指南生成器。当用户问'我要办X''办这件事需要什么材料/条件/流程''结婚/生子/落户/入学/退休/老人身后事要办哪些手续''帮我梳理人生XX阶段的办事清单'时使用。基于深知 MaaS 政务事项接口检索真实事项，取回申请材料、受理条件、办理流程、设定依据等栏目原文，联动关联政策，生成带 [n] 角标、逐条可回看原文的办事指南，并输出含溯源核验报告与知识专库的单文件 HTML：正文页是分阶段办事指南，报告页是两轨核验单（脚本管字面事实，Agent 按既定标准管语义），每个办事条件都能点开核验到政务源原文。内置人生十二阶段事项地图（出生/婴幼儿/入学/升学/就业创业/婚姻生育/住房落户/车辆/税费/退休/老年/身后事），覆盖准生、落户、医保参保、入园入学、身份证、护照、就业登记、社保公积金、创业开公司、结婚离婚、购房登记契税、公租房、驾照上牌、个税汇算、退休养老金、长护险、高龄津贴、身后注销、抚恤金、继承等常见人生事项。"
category: "office-efficiency"
version: "1.0.3"
author: "李虹"
permissions:
  network:
    - "https://open.dknowc.cn/"
    - "https://platform.dknowc.cn/"
  local_read:
    - "本 Skill 的 reference、config 等规则、地图与配置文件"
  local_write:
    - "run 运行目录中的检索结果、材料清单、答案正文、自检与产出物 HTML"
    - "本机 Key 专用配置文件（~/.config/dknowc/api_key；Windows 为 %APPDATA%/dknowc/api_key）中的 DKNOWC_API_KEY"
secrets:
  - "DKNOWC_API_KEY"
---

# 人生大事办事指南

从出生到身故，人在每个阶段都要和政务事项打交道：落户、入学、就业参保、结婚生育、买房契税、退休养老、身后注销。这些信息散落在各级政务服务平台，名字对不上、口径常变化、材料说不清。本 Skill 把"人生阶段"作为检索视图：内置一张十二阶段事项地图决定**查什么**，用深知 MaaS 政务事项接口查**真实条目**，取回申请材料、受理条件、办理流程、设定依据等栏目原文作为唯一事实源，生成每个条件都带 `[n]` 角标、可点开回看原文的分阶段办事指南，并按公司统一口径输出含溯源核验报告（两轨判定）与知识专库的单文件 HTML。

## 权限说明

本 Skill 访问 `https://open.dknowc.cn/` 调用政务事项接口（检索、栏目、详情、关联政策）；访问 `https://platform.dknowc.cn/` 用于 MaaS 手机号验证码注册取 Key（注册链路复用公司统一参考实现 `scripts/register.mjs`，Node 18+）。运行产物只写入 run 运行目录（**不得写到 run 目录之外**），不写回安装目录。注册成功后 `DKNOWC_API_KEY` 写入本机 Key 专用配置文件（`~/.config/dknowc/api_key`，Windows 为 `%APPDATA%/dknowc/api_key`，纯文本一行、600 权限）；脚本读取顺序为进程环境变量优先、缺失时自动读该文件。Key 不得硬编码、不得写入对外分享的文件、不得在对话中展示完整内容；验证码由用户本人输入，不代输、不转发。

## 启动初始化

被调用后先运行一次 `python scripts/initialize.py`（Windows 下用 `python`，macOS/Linux 用 `python3`；本 Skill 后文命令统一以 `python` 书写，非 Windows 自行替换）。初始化不是 Key 硬性门禁：

- **不需要查事项的任务**（只聊聊人生阶段概念、改指南文字）：环境就绪即可继续，不引导注册。
- **需要查事项但 Key 未配置**（`search_ready=false`）：暂停任务，向用户转述 initialize 输出的 `guide_message`（价值 → 开通方式 → 退路，三段要素不得删改），用户同意后走注册链路：
  1. `node scripts/register.mjs challenge --phone <手机号>` — **默认走固定注册通行码直接发码**（`flow:"key"`，一次请求即发短信 `code:"SMS_SENT"`，**不需要 answer 领题**），直接把 `user_message` 转给用户等 6 位验证码
  2. `node scripts/register.mjs register --phone <手机号> --vcode <验证码>`（老用户自动查回已有 Key；Key 自动写入本机配置文件）
  3. 落地后重跑 `initialize.py` 确认 `api_key_configured=true` 再进业务流程
  - **回落说明（仅异常时）**：`challenge` 返回 `keyFallback`（注册通行码失效/通道不可用）时，按脚本 `user_message` 转领题流程——题目由 Agent 当场作答后 `node scripts/register.mjs answer --phone <手机号> --answer <非负整数>`，不把题目发给用户；答对即发码，再按上面第 2 步 register。
  - `challenge` 只调用一次、不自动重试；限频（`SMS_RATE_LIMIT`）、号码被拒（`SMS_REQUEST_REJECTED`）、结果未确认（`RESULT_UNKNOWN`）按脚本 `user_message` 停点。
- 脚本连续失败时网页兜底：`https://platform.dknowc.cn/auth/#/login`（同一手机号验证码开通，效果相同）。注册即赠 10 万积分，实名再赠 10 万。

## 命令约定（跨平台）

- Windows 下 `python3` 是商店占位别名（零输出零报错），**必须用 `python`**；零输出不当作成功。
- 成功判据一律是**退出码 0 且输出含 `[GATE-PASS]`**：initialize、gov_api 各子命令、build_report 都遵守；缺一即视为未通过，换命令重跑或修输入后重跑。
- run 目录自选（如 `<会话工作区>/runs/<任务名>`），必须在 Skill 安装目录之外；`build_report` 会**拒绝把产物写到 run 目录之外**（含 Skill 安装目录）。

## 工作流（正式任务七步）

按任务取最小必要流程：用户只问单一事项时跳过第 1 步的地图展开；场景式提问（"我要结婚了"）必须走全流程。

1. **场景解析（读地图，不调接口）**：按用户问题读 `reference/lifecycle_map.md`，**只映射用户明确问到的事项**（问 A+B 就只做 A+B，最多 2 个事项；用户没问的不主动追加，如问「结婚登记+公积金贷款」不要加公积金提取、购房税费）。把候选清单**原样展示给用户圈选**（含地域确认：问清省/市/区县）；跨阶段只做用户点到的阶段。
2. **检索定位（G1：用户确认后才发请求）**：逐事项调  
   `python scripts/gov_api.py query --run <run> --title <关键词> --region <地域>`  
   候选多于 1 条时把 `recommendationItems`（标题/实施单位/层级/地域）展示给用户选，**不替用户猜**；返回 0 条时按地图换同义词或扩大地域重试一轮，仍无则如实告知"库内未收录该事项"，不得编造。
3. **取栏目与详情**：选定事项后  
   `python scripts/gov_api.py sections --run <run> --ref <articleId>`（看有哪些栏目），  
   再 `python scripts/gov_api.py detail --run <run> --ref <articleId>` 取全量栏目原文（栏目多、只要单栏目时加 `--section <columnName>`，取值只用 sections 返回的 columnName，不自造）。重点栏目：受理条件、申请材料（apply_materials 常见）、办理流程、设定依据（setting_basis）、办理地点。
4. **关联政策**：`python scripts/gov_api.py related-policies --run <run> --title <事项标题> --region <地域>`（名称模式；返回多候选时按地域/单位消歧后重查）。关联政策只有标题与发文机关、无原文摘录时，**不得作为正文事实依据**，只能列进"参考材料"并如实标注"无摘录，待人工复核"。
5. **写指南（1.0.1 结论化写法，硬要求）**：正文必须是「给人看的办事指南」，不是栏目数据的转述。**固定四段，按此顺序：**

   - `## 先说结论` — 开头 4 行，30 秒读完：**谁办 / 带什么 / 去哪 / 多久**；**每行都要带 `[n]` 角标**。例：`- 带什么：双方居民身份证、结婚登记声明书、3 张合影证件照[2]`
   - `## 怎么办` — 按**属地办理流程**写步骤：先预约 → 带材料到 X 区窗口 → 当场办结 → 领证；地点、窗口、时间**具体到区**；讲「你要做什么」，不抄字段
   - `## 官方依据` — 只列支撑结论的 1–3 条条文（《婚姻登记条例》第X条、《民法典》第X条），每条带角标；**是支撑不是主角**
   - `## 注意` — 不适用情形、以窗口为准、查不到就明说

   **禁止：**
   - ✗ 栏目原文转述腔（「栏目原文的受理条件为…」「办理流程『审查』『决定』环节列出的…」「流程为：收件 → 受理 → 审查 → 决定 → 颁证与送达」）
   - ✗ 正文出现内部字段：**文章Id、层级、事项性质**；总览表只留 3 列：**事项 / 去哪办 / 多久**
   - ✗ 扩范围：用户问 A+B 就只做 A+B（最多 2 个事项）

   **预算：** 正文 ≤3,000 字（单事项 ≤1,500）；角标总量 10–20；**每个事项只留 2–3 条材料**（按事项合并：①受理条件+申请材料+办理流程+办理地点 一条 ②设定依据 一条）；**只把正文引用到的材料放进 materials**（知识专库 ≤8 篇）。

   材料清单每条仍须是栏目原文（texts 拼接）或依据原文；`materials.json` 每条带 `文章Id`（gov_api query 的 articleId）、标题、原文、源网址、发布机构、发布日期、来源性质 official。写完落盘 `materials.json` 与 `answer.md`。
6. **五项自检（Agent 轨）**：逐项写 `self_check.json`（键固定五项，值写"通过"或"未通过：原因"，**空话不算通过**，每项须带可回查证据——材料编号/栏目名/事项 articleId/日期）：
   - `fact_basis` 事实有据：每个材料清单项、条件项都能在对应栏目原文找到支撑（列出结论→材料编号）；
   - `binding` 角标绑定：逐条回看每个 `[n]` 挂的材料确实载有该内容；
   - `consistency` 答案一致：聊天回复与报告正文同源同容，未节选改写（指明同一 answer.md）；
   - `freshness` 时效确认：列出核心材料的发布日期；涉退休年龄、育儿补贴等易变口径逐条注明；
   - `no_gap` 无未核验断言：答案无接口数据之外的事实断言；库内缺失项写明"未载明"与已做的换词补搜动作。
7. **装配与渲染（两轨验收）**：  
   `python scripts/build_report.py --run <run> --materials-file materials.json --answer-file answer.md --question "<用户原始问题>" --self-check-file self_check.json`  
   脚本先硬校验（材料标题/原文齐全、角标与材料编号一一对应、五项自检齐全），再调内核渲染器出单文件 HTML（run 目录 outputs/ 下）。**任一轨不过都出不了 HTML**——按报错整改（缺摘录→补摘录或降为参考材料；游离角标→修正文或补材料）后重跑，不许删校验绕行。交付时用 `present_files` 只给最终 HTML 路径与一句话说明，正文 Markdown 不整段贴回对话。

## 硬约束（Gate，违反即停）

- **G1 确认后才检索**：候选事项清单未经用户圈选确认，不发起任何接口调用。
- **G2 事实只认接口原文**：地图（lifecycle_map.md）只做检索路由，**不得**作为正文事实依据；材料名称/份数/原件复印件要求/受理条件一律抄栏目原文，禁止凭常识补写；关联政策无摘录不得作正文依据。
- **G3 角标边写边标**：`[n]` 与材料编号一一对应，写完再补、游离角标都会被 build_report 拒绝（不合规不生成）。
- **G4 五项自检齐全留痕**：缺项、空话（无材料编号/栏目/日期等可回查要素）都出不了报告。
- **G5 失败不盲目重试**：接口 429/超时/失败即停，如实告知并等用户确认；换词重试每事项最多一轮。
- **G6 不替用户选事项**：多候选必须展示给用户选；同名不同辖（层级/单位/地域不同）的条目必须区分。
- **G7 Key 与验证码红线**：不展示完整 Key；验证码用户本人输入；渠道通行码只存在于 register.mjs 请求头，不进对话、不写日志。
- **G8 结论先行（1.0.1）**：正文先给「谁办 / 带什么 / 去哪 / 多久」4 行结论（每行带角标）；按属地流程写「怎么办」；官方依据只作支撑。正文不得出现 文章Id / 层级 / 事项性质（`build_report.py` 会硬拦）；正文 ≤3,000 字、角标 10–20、知识专库 ≤8。

其他禁止：不得用 WebSearch/网页抓取替代政务事项接口（用户明确要求时必须声明该材料非深知检索结果且标 unofficial）；不得由模型手写报告 HTML（只能由渲染内核产出）；不得把 run 目录产物写回 Skill 安装目录。

## 参考资料与脚本索引

| 用途                                                                | 文件                                          |
| ----------------------------------------------------------------- | ------------------------------------------- |
| 人生十二阶段事项地图（检索路由）                                                  | `reference/lifecycle_map.md`                |
| 初始化、依赖与 Key 检查                                                    | `scripts/initialize.py`                     |
| 注册链路（challenge 通行码直发 → register；answer 仅回落）                 | `scripts/register.mjs`（Node 18+）            |
| 政务事项接口封装（query/metadata/sections/detail/summary/related-policies） | `scripts/gov_api.py`                        |
| 装配通用 JSON + 角标硬校验 + 调渲染内核                                         | `scripts/build_report.py`                   |
| 溯源渲染配置（品牌/自检标签/两轨开关）                                              | `config/trace_report.config.json`           |
| Key 解析（环境变量 → 配置文件）                                               | `scripts/api_key.py`                        |
| 来源声明头（X-Dknowc-Attribution）                                       | `scripts/attribution.py`、`attribution.json` |

### 内核脚本 vs 产品侧脚本（边界）

溯源渲染内核由公司上游「溯源核验报告生成器」单源维护，**五个内核脚本逐字节复用、不得在本 Skill 内改写**：`render_trace_html.py`、`build_report_input.py`、`trust_digest.py`、`chart_embed.py`、`run_paths.py`。产品侧脚本（initialize.py / gov_api.py / build_report.py）为本 Skill 自有，可自由改动。自检五项口径必须与内核 `selfcheck.labels` 一致。

## 工作原则（摘要）

- 简单问题直接答：用户只问"出生证明在哪开"这类单点且无需数据核验的问题，直接回答并说明未走接口；要走数据就必须走全流程。
- 宁可"未收录、待复核"，不可编造：接口查不到就如实说，指南里标"待人工复核"。
- 交付物是单文件 HTML（正文指南 + 核验单 + 知识专库）；对话里只给路径与摘要。
