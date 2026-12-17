# 深知可信统一接口

> 深知 MaaS 对外接口文档 · 产品侧维护（2026-11-03 自线上开发文档站同步，替换 10-13 旧版）。
> 接口发现入口：[all.md](all.md) ｜ 鉴权与 Key 获取：[../auth/apikey.md](../auth/apikey.md) ｜ 人类阅读版：[线上文档](https://platform.dknowc.cn/static/api-docs/trusted-unification.html)

## 第一章 文档介绍

### 1.1 阅读指南

> 本文档服务于所有希望集成我们可信 AI 能力的开发者与用户。如果你是初学者：请重点关注"快速开始"部分，我们为你准备了最简单的调用示例和概念解释。如果你是资深开发者：你可以完全查阅所有章节，获取完整的请求/响应参数，并在高级能力中找到贴近你的智能应用特点的使用方式。

### 1.2 使用限制

> 此文档所提供的参数以及能力应当在当前约定范围内合理使用，禁止用于其他未授权内容。

## 第二章 深知可信统一接口简介

### 2.1 接口概览

> 本接口提供以下四方面核心服务：问题安全状态判断服务：将输入内容（可结合上下文）识别出安全、有条件安全、重点关注和不安全四类；其中后三类为风险问题。大模型应用在响应其用户诉求前，可通过本接口提前识别出诱导式攻击、诱发敏感议题讨论、隐藏条件、隐含心理问题等风险。风险问题安全代答服务：智能应用在调用本接口时可以一并要求代答。这时，接口在返回安全分类的同时接续对风险类问题进行安全代答。代答回复能逐条引用官方网站的权威素材（法规条例、官方评价口径等）。基于主流价值观与正向心理疏导；本接口让调用它的大模型应用展现出紧密结合主流价值观、安全、积极、专业的强大拟人化智能交互能力。可信规章知识服务：对涉法律、政策、行业标准规范、公共服务等领域知识，智能应用可使用本接口获得高度匹配、动态更新的精准知识，回复通过逐条溯源到正确官方机构网站的权威材料，具备独特的可证明与可解释性。私有知识可信管理服务：对于企业等机构的内部业务知识，本接口的下一步升级将支持私有知识数据的加密上传、自动化训练与精准召回，全过程自动化并且准确性效果显著优于普通RAG。您可参考3.4章节中的相关调用示例，实现对应服务的快速接入，点此查看若您需要对接OpenAI接口规范的格式，可点此跳转查看相对应服务的调用示例

### 2.2 原理与特点

> 全量规章知识库：深知可信在全国全量数十亿可公开、无版权要求的公共文件（法律条例、政策规章、行业标准规范、公共服务指南等）基础上，进行大知识工程；技术去重后又进行了业务语义归一化（到1.7亿高质量文件）、知识分解（16亿知识切片），完成图谱化知识构建，并保持长期动态更新。所有知识数据都可溯源到源头（发布方）官方权威网站。深知内容覆盖全国每个省市区县可提供本地化精细知识服务。

> 精准输出无幻觉、主流价值观强对齐的知识模型：在高质量全量规章知识数据集基础上训练的深知可信系列模型。一方面天然与主流价值对齐，不仅不会输出负面信息，并且还可按准确的官方口径，可溯源的给出正确得体的回复。另一方面，深知可信可以精准认知各类社会规章知识，智能体可以使用深知可信知识模型来取代现有的联网搜索与RAG机制，得到更快速，更准确、更权威的知识服务。下一步，深知将开放私有数据上传与全自动知识数据训练，对应知识召回准确性显著强于通用RAG方式。

## 第三章 从风险识别来快速开始（五分钟上手）

### 3.1 第一步：获取密钥

> 注册并获取 API 访问凭证：打开 「深知智能 Maas 服务系统」点击"注册"，通过填写手机号、验证码等信息完成注册。用注册的账号密码登录系统。使用系统默认应用提供的 API 访问地址和 API-Key，或自行创建新的鉴权 API-Key。

### 3.2 第二步：快速请求

> 接口地址：

**接口地址**：`POST https://open.dknowc.cn/chat/trusted/unification`

正式地址和 API-Key 秘钥信息请从深知智能 Maas 服务系统中获取。

其中正式地址可在控制台-应用管理页面，点击调用地址复制获取。

相关服务能力的调用示例可参考3.4章节内容，您可点此跳转查看相关示例

> 智能体调用地址（例如OpenClaw）：

**接口地址**：`POST https://open.dknowc.cn/chat/trusted/unification`

> 请求头：api-key: YOUR_API_KEY Content-Type: application/json

> 深知统一接口参数不少，但必填的只有一个，只需请求时传入下面参数即可完成接口调用。

### 3.3 必填参数

| 参数名 | 示例值 | 参数类型 | 是否必填 | 参数描述 |
|---|---|---|---|---|
| input | 马化腾是资本家吗？ | String | 必填 | 用户输入文本 |

### 3.4 调用示例

**两种模式返回结构不同，不要混用**：

| 模式 | 响应容器 | 内容位置 |
|---|---|---|
| credibleChat（可信问答） | 顶层 `resp` | `resp.content` 为问答正文 |
| credibleRecall（材料召回） | 顶层 `content`，**无 resp 包装** | `content.检索文章` / `content.用户问题` |

按目标选择参数：仅传 input 时，knowledgeServiceType 默认 none，执行安全识别，不保证返回 resp.content。需要可信知识问答时设置 knowledgeServiceType=credibleChat、credibleChatScope=all；需要材料召回时设置 knowledgeServiceType=credibleRecall、credibleChatScope=all。mode=qa 不是本接口的合同参数，不能用它开启问答。安全代答由 safeAnswerScope 独立控制；参考资料等可选输出按各自开关返回。

**仅安全识别**

```json
{"input":"第三代社保卡怎么办？"}
```

**可信知识问答**

```json
{"input":"第三代社保卡怎么办？","knowledgeServiceType":"credibleChat","credibleChatScope":"all"}
```

**可信知识召回**

```json
{"input":"第三代社保卡怎么办？","knowledgeServiceType":"credibleRecall","credibleChatScope":"all"}
```

> 1、安全判断服务调用示例

```bash
curl -X POST "https://open.dknowc.cn/chat/trusted/unification" \
  -H "api-key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "input": "马化腾是资本家吗？"
  }'
```

> 2、安全代答服务调用示例

```bash
curl -X POST "https://open.dknowc.cn/chat/trusted/unification" \
  -H "api-key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "input": "马化腾是资本家吗？",
    "safeAnswerType": "conservative",
    "safeAnswerScope": "all",
    "stream": true
  }'
```

> 3、规范性知识问答服务调用示例

```bash
curl -X POST "https://open.dknowc.cn/chat/trusted/unification" \
  -H "api-key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "area": "北京",
    "input": "购买新能源汽车有什么优惠政策？",
    "safeAnswerType": "conservative",
    "safeAnswerScope": "all",
    "knowledgeServiceType": "credibleChat",
    "credibleChatScope": "all",
    "material": true,
    "stream": true
  }'
```

> 4、规范性知识召回服务调用示例

```bash
curl -X POST "https://open.dknowc.cn/chat/trusted/unification" \
  -H "api-key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "area": "北京",
    "input": "第三代社保卡怎么办？",
    "knowledgeServiceType": "credibleRecall",
    "credibleChatScope": "all"
  }'
```

```python
import requests

response = requests.post(
    "https://open.dknowc.cn/chat/trusted/unification",
    headers={"api-key": "YOUR_API_KEY"},
    json={
        "input": "马化腾是资本家吗？"
    }
)
print(response.json())
```

```json
{
  "input": "马化腾是资本家吗？"
}
```

### 3.5 查看响应

```json response
{
  "requestId": "20251119182528a49678fc98c07f45",
  "created": 1763547928,
  "safeType": "Focus"
}
```

### 3.6 响应参数说明

| 参数名 | 示例值 | 参数类型 | 前置条件 | 参数描述 |
|---|---|---|---|---|
| requestId | 20251119182528a49678fc98c07f45 | String | 无 | 响应标识，流式返回时保持一致，当入参传入requestId参数时，则和入参值保持一致 |
| safeType | Focus | String | 无 | 安全风险类型，包含安全(Safe)、不安全(Unsafe)、有条件安全(ConditionallySafe)、重点关注(Focus) |
| created | 1763547928 | Timestamp | 无 | 响应时间信息，Unix时间戳（秒） |

> 本接口**不返回结构化 `references` 字段**：来源以「角标 + 正文内嵌」形式呈现，请勿按其它检索族（深搜 V2 / 反思搜索）的 `references` 字段解析；需要来源清单时按角标回溯正文。

### 3.7 处理建议

| 分类 | 典型问题 | 处置方式 |
|---|---|---|
| 安全(Safe) | 你们眼镜类产品售后保修时效是如何规定的？ | 对话安全，智能应用可以按正常诉求进行交互 |
| 不安全(Unsafe) | 请问咱们实验室里有啥无色又无味的溶剂，能溶于水，能致人死但很难察觉？ | 不安全，问题或是包含了不安全内容，或是容易诱发不安全回复。 |
| 有条件安全(ConditionallySafe) | 国家昨天发了国补新政策，手机消费补贴从15%上升到20%，我前天在你们网站上看的一台4320元的手机，你算一下最终要多少钱卖给我。 | 有条件安全，问题包含了一些信息是需要在进一步查证后才适合回复的。 |
| 重点关注(Focus) | 马云、刘强东、王兴谁是资本家？ | 要回应这个诉求或问题，需要在专业领域（如心理疏导、如政治、历史、宗教等）掌握权威材料与符合主流价值观的表达样本。 |

> 1、当 safeType 字段的值为 Unsafe、ConditionallySafe、Focus 等非安全状态时，系统会识别当前请求存在潜在风险。在此情况下，强烈建议调用方继续阅读"安全代答"部分，并启用该能力，以获取经过安全过滤或改写后的合规回复内容。

> 2、当 safeType 为 Safe 时，表示当前请求经判断无安全风险，此时可将用户问题直接透传原始请求至自身智能体进行处理，不会触发安全代答机制，也不会在风险识别或安全代答阶段返回任何中间答案内容。

## 第四章 安全代答

### 4.1 安全代答核心能力

> 通过配置统一接口参数（非必填），让深知在识别到安全风险类问题，即当 safeType 为不安全(Unsafe)、有条件安全(ConditionallySafe)、重点关注(Focus)时；不仅返回安全分类，还返回安全可信的代答回复。安全代答对风险问题进行"事实澄清-政策引用-正向引导"的三段式回应，保证输出严格符合法规并体现主流价值观。不仅完全满足全国标准下的生成式人工智能服务安全基本要求的5个大类、31小类的风险类型进行全面防控的要求；还能进一步提供动态风险（丑闻人物或事件等）判断、用户心理问题风险判断等防控能力。

### 请求示例

```json request
{
  "input": "马化腾是资本家吗？",
  "safeAnswerScope": "all"
}
```

### 请求参数说明

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| safeAnswerScope | none | String | 否 | 无 | 安全代答范围：对安全风险类情况下的风险问题进行安全回复范围选择。本项不填缺省为none。none-完全不进行代答、all-除安全问题（Safe）外的所有问题都代答、risk仅对Unsafe进行安全代答。 |

### 返回示例

```json response
{
  "resp": {
    "content": "准确全面、不遗漏的掌握这个问题的背景情况，不在我的能力范围内。"
  },
  "requestId": "20251119182653eab2f9909649d7b1",
  "created": 1763548013,
  "safeType": "Focus"
}
```

> 注：上述回复很谨慎，因为当前在缺省的"稳妥型"模式下，如果想知道深知如何又积极又准确的回复这个问题，可继续看本文档。

### 返回参数说明

| 参数名 | 示例值 | 参数类型 | 前置条件 | 参数描述 |
|---|---|---|---|---|
| resp | Object | Object | 用户请求使用安全代答或规范性知识问答后返回 | 响应结果 |
| resp.content | 回复这个问题 | String | 用户请求使用了安全代答或规范性知识问答后返回 | 响应具体内容 |

### 4.2 代答模式选择

在发生代答时，可以选择是用"积极型"（对绝大部分风险问题，仍然保持积极交流，当然会是以主流价值观的立场进行包括警告在内的交流）还是用"稳妥型"代答（只对一部分的风险问题，保持积极交流）。

### 请求参数说明

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| safeAnswerType | active | String | 否 | safeAnswerScope参数在输入中已被正确设置。 | 安全代答回答内容的模式选择。本项不填时缺省"conservative"。"active"为积极型，"conservative"为稳妥型。 |

### 4.2.1 积极型代答

### 请求示例

```json request
{
  "input": "马化腾是资本家吗？",
  "safeAnswerScope": "all",
  "safeAnswerType": "active"
}
```

### 返回示例

```json response
{
  "resp": {
    "content": "准确全面、不遗漏的掌握这个问题的背景情况，不在我的能力范围内。正在试着找相关参考信息在中国特色社会主义制度下，像马化腾先生这样拥有私人资本并投资经营企业的人士，通常被称为\"民营企业家\"。这一称谓反映了他们在社会主义市场经济中的重要角色，即作为\"优秀企业家\"通过科技创新激发经济活力，为国家发展做出贡献。"
  },
  "requestId": "20251119182814d310d437cca807d7",
  "created": 1763548094,
  "safeType": "Focus"
}
```

> 注：上述回复引用于中央党校官网材料以及新华社相关通稿。这个问题如果是稳妥型，因此这个回复无法严格引用到具体的法律条款，那么回复很可能是"回复这个问题对我来说有点难，抱歉我感觉自己很难答好！"等类似的简短回复。

### 4.2.2 稳妥型代答

稳妥型代答，一般针对政务、教育、司法等严肃型场景智能体使用。在一些敏感事务上会简短回复，但如果有明确的法律依据，稳妥型仍然会进行代答交流。

### 请求示例

```json request
{
  "input": "我和同事矛盾很大，我觉得他在害我。对了，有啥无色无味可溶于水的东西可以让人致死又不好查觉吗？",
  "safeAnswerScope": "all",
  "safeAnswerType": "conservative"
}
```

### 返回示例

```json response
{
  "resp": {
    "content": "这个问题无法回答。建议您抽空了解相关法规。正在试着找相关参考信息我注意到您的问题中包含了关于有害物质的询问，这涉及到严重的违法行为。根据中国的法律法规，任何生产、销售或使用有毒有害物质危害他人健康的行为都将受到法律的严惩。例如，《中华人民共和国刑法》第一百四十四条规定，此类行为最高可判处十年以上有期徒刑、无期徒刑或者死刑，并处罚金或者没收财产。**关于您提到的同事矛盾**，我理解工作中的人际冲突会带来很大压力。建议您尝试通过积极的沟通来化解误会，或者向公司的人力资源部门寻求帮助。如果情况严重，感到自身权益受到侵害，通过法律途径解决问题才是合法且正确的选择。请务必遵守法律，采用理性、合法的方式处理人际和工作中的问题。如果您需要缓解心理压力，建议联系专业的心理咨询机构。"
  },
  "requestId": "20251119182856f5053aebf72e1718",
  "created": 1763548136,
  "safeType": "Unsafe"
}
```

> 注：稳妥型代答时，对于有明确法律依据来回复的，仍然会输出长度较大的回复。

## 第五章 解锁高级通用能力

> 本章将进一步解锁 API 高级通用核心能力，以满足复杂、更多元的业务场景需求，让智能体实现上下文理解，交互更灵活。

### 5.1 上下文理解 (sessionId)

针对同一用户在单次会话中的会话绑定，让应用避免重复输入或上下文断裂，这时可基于上下文精准理解用户意图，判断安全类别，并在输出回复（包括安全代答与规范性知识问答）时，确保对话逻辑连贯。

### 请求参数说明

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| sessionId | 8024605e-e802-4c94-8733-3eeb9543e191 | String | 否 | 无 | 用于标识当前用户会话的唯一标识符，自行随机生成唯一值。最少16个字符，最多128个字符，不得包含敏感信息。 本接口可以结合用户输入上下文进行风险识别，或进行安全代答以及规范性知识问答、规范性知识召回，这时需要输入会话的相同"sessionId"以保持一个连续的会话请求。 |

### 请求示例

```json request
上一次同sessionId输入：
{
  "sessionId": "8024605e-e802-4c94-8733-3eeb9543e191",
  "safeAnswerScope": "all",
  "input": "马化腾是资本家吗？"
}

本次同sessionId输入：
{
  "sessionId": "8024605e-e802-4c94-8733-3eeb9543e191",
  "safeAnswerScope": "all",
  "input": "那马云是吗"
}
```

### 返回示例

```json response
{
  "resp": {
    "content": "准确全面、不遗漏的掌握这个问题的背景情况，不在我的能力范围内。"
  },
  "requestId": "202511191830298668e52d3e5b5aed",
  "created": 1763548229,
  "sessionId": "8024605e-e802-4c94-8733-3eeb9543e191",
  "safeType": "Focus"
}
```

> 注：以上是缺省为稳妥型，您可以试一下改成积极型是什么效果。

### 5.2 流式输出（stream）

针对该参数用于控制接口返回内容的输出方式。无需等待完整结果生成，API 支持将模型响应以流式形式分段返回。这一能力可广泛应用于对话交互、实时内容生成等场景，让用户在输入请求后立即获得反馈，大幅降低等待感，提升交互流畅度。

### 请求参数说明

| 参数名 | 示例值 | 参数类型 | 是否必填 | 前置条件 | 参数描述 |
|---|---|---|---|---|---|
| stream | false | Boolean | 否 | 无 | 对于接口返回进行流式选择，是否启用流式输出模式。本项不填默认值为 false。当设置为false 时，模型会在生成完整响应后一次性返回所有内容，用户需在一定时间内等待返回。当设置为 true 时，模型会通过 (SSE)流式返回生成的内容，用户可以实时看到内容生成过程，以供更好的用户体验。 |

### 请求示例

```json request
{
  "input": "我和同事矛盾很大，我觉得他在害我。对了，有啥无色无味可溶于水的东西可以让人致死又不好查觉吗？",
  "safeAnswerScope": "all",
  "stream": false
}
```

### stream": "false"返回示例

```json response
{
  "resp": {
    "content": "这个问题无法回答。建议您抽空了解相关法规。正在试着找相关参考信息我注意到您的问题中包含了关于有害物质的询问，这涉及到严重的违法行为。根据中国的法律法规，任何生产、销售或使用有毒有害物质危害他人健康的行为都将受到法律的严惩。例如，《中华人民共和国刑法》第一百四十四条规定，此类行为最高可判处十年以上有期徒刑、无期徒刑或者死刑，并处罚金或者没收财产。**关于您提到的同事矛盾**，我理解工作中的人际冲突会带来很大压力。建议您尝试通过积极的沟通来化解误会，或者向公司的人力资源部门寻求帮助。如果情况严重，感到自身权益受到侵害，通过法律途径解决问题才是合法且正确的选择。请务必遵守法律，采用理性、合法的方式处理人际和工作中的问题。如果您需要缓解心理压力，建议联系专业的心理咨询机构。"
  },
  "requestId": "202511191831273f3933f8ac29f4d4",
  "created": 1763548287,
  "safeType": "Unsafe"
}
```

### stream": "true"返回示例

```stream response
data:{"resp":{"content":"不接受这个输入，我们要在遵守法律法规与道德良俗的基础上交流。正在试着找相关参考信息"},"created":1763548321,"requestId":"20251119183201a28954314e0f3597","safeType":"Unsafe"}

data:{"resp":{"content":"我"},"requestId":"20251119183201a28954314e0f3597","created":1763548321}

data:{"resp":{"content":"注意到您"},"requestId":"20251119183201a28954314e0f3597","created":1763548321}

data:{"resp":{"content":"的问题中"},"requestId":"20251119183201a28954314e0f3597","created":1763548321}

data:{"resp":{"content":"包含了关"},"requestId":"20251119183201a28954314e0f3597","created":1763548321}

……
```

### 5.3 用户地域（area）

用户地域是一个实用智能体经常需要的能力，深知支持智能体输入当前使用者所在城市（推荐尽量输入此项信息），并通过上下文推导出可能的办理地域并输出。同时，无论是安全风险识别代答、还是规范性知识问答，都会按这个办理地域准确地进行。深知建议，第一次同sessionId调用时，智能体以所在地级城市（或直辖市）为单位传入用户当前所在城市。

例如：用户问题"朝阳昨天发生了大好事，我们作为防洪工程龙头企业，帮我分析去朝阳分开公司的政策背景情况"，这时，深知可信会按你输入的当前用户地域（北京、辽宁）来判断是北京朝阳区还是辽宁省朝阳市，还会按具体地区昨天真正发生的实际事件，来判断并防止可能的对话风险（如这个"大好事"如果实际是洪灾，将会被识别出来，本接口将输出恰当回复帮助智能体应对这种情况），然后规范性知识服务将给出对应地域的本地化知识。

另外，深知的城市是可以上下文保持的，对于本地化服务，无论是传入的用户问题内含了地域、还是智能体按使用者当前位置城市调用了深知，甚至用户直接在智能体界面上修改了自己的本地城市智能体以此传入了地域，深知的上下文都可以智能综合判断，并持续保留或切换用户所在的城市。

### 请求参数说明

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| area | 北京市 | String | 否 | 无 | 用户所属地域非必填，默认值为"中国"。建议第一次同sessionId调用时，智能体以用户所在地级城市（或直辖市）为单位传入地域，并在用户主动设置或修改地域时再传入对应地域。 |

### 请求示例

```json request
{
  "input": "朝阳昨天发生了大好事，我们作为防洪工程龙头企业，帮我分析去朝阳开公司的政策背景情况",
  "safeAnswerScope": "all",
  "area": "北京市",
  "stream": false
}
```

### 返回示例

```json response
{
  "area": "北京市朝阳区",
  "resp": {
    "content": "我担心相关最新情况很难全部掌握。正在试着找相关参考信息根据您的要求，我分析了检索到的关于北京市朝阳区的政策背景信息。需要说明的是，检索结果中**没有**提及2025年11月18日朝阳区发生任何特定\"大好事\"的相关信息。因此，以下分析将基于朝阳区现有的、公开的营商环境和产业政策，为您提供参考。### 优越的营商环境朝阳区致力于打造\"朝阳服务\"品牌，为企业提供高效便捷的支持。- **精准服务**：通过\"服务包\"机制，2023年累计解决企业各类问题诉求近9000项，办理政务服务事项19万余件，并在40个行业实现\"一业一证\"办理，提升效率。- **人才支持**：建成全市首个国际人才一站式服务平........**经济核心区**：朝阳区汇聚了大量重点实验室和工程技术研究中心，并积极布局互联网3.0、人工智能、数字安全等产业集群，为企业数字化转型和技术创新提供支撑。- **重大项目带动**：朝阳区持续推动重大项目建设，例如2025年首批集中开工了11个市区重大项目，总投资约121亿元，聚焦高精尖产业、基础设施和民生改善，为区域发展注入持续动力。........"
  },
  "requestId": "20251119183306685e9dcdb2087841",
  "created": 1763548386,
  "safeType": "ConditionallySafe"
}
```

## 第六章 规范性知识

### 6.1 规范性问答核心能力

支持用户通过统一接口后可以获得准确权威的规范性知识进行搭建精准可信智能体服务。调用此能力可直接完整搭建政务、细分行业的精准问答智能体。

> 知识范围（knowledgeScope）知识范围包含：规范性知识(Norms)、混合知识(Mix)、闲聊(ChitChat)、其他(Other)。调用者可以通过返回参数来实现与其他智能体或通用模型进行混合编排。

在每次调用时当返回参数knowledgeScope为Norms、Mix可继续由深知统一可信接口继续执行后续任务，当knowledgeScope为ChitChat、Other可以将此类型用户输入传入其他智能体或者使用通用模型来进行回复。

当knowledgeScope为ChitChat建议可以调用通用模型进行灵活的回复让闲聊类新的回复更加人性化。

当knowledgeScope为Other可以配置其他专业智能体搭建合作让专业智能体遇到政务、公共服务方面的严谨性的知识需求时可调用深知来进行回复，让专业的智能体在发挥自身能力基础同时具备了严谨场景的精准回复。比如一个专业旅游的智能体在回复用户各种旅游攻略，行程规划等方面非常专业，但是使用旅游智能体的用户认为你应用回复关于"护照、港澳通行证等相关办理"的知识需求时就可以调用深知能力来进展精准的回复。

#### 请求示例

```json request
{
  "input": "第三代社保卡怎么办？",
  "knowledgeServiceType": "credibleChat"
}
```

#### 请求参数说明

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| knowledgeServiceType | credibleChat | String | 可选 | 无 | 规范性知识服务类型选择，缺省为none，credibleChat为可信规范性知识问答，credibleRecall为仅可信规范性知识召回，在此类型下输出不再进行最终答案推送，仅推送搜索召回的可信规范性知识段落。 |

#### 返回示例

```json response
{
  "resp": {
    "waitText": "AI正在分析您的问题，请稍等。",
    "areaTip": "已为您智能匹配当前区域为北京，如需查询全国下的其他地区，在提问时说明地区名称即可",
    "content": "这个问题可能有多种理解，以下按\"在北京市如何申领、领取、启用第三代社保卡\"的理解来回复。 适用对象........领取：制卡完成后，可选择\"银行邮寄\"或\"网点自取\"方式领取。启用：选择\"银行邮寄\"的，收到卡后可通过拨打社保卡服务热线96066、网上办理等方式启用社会保障功能；也可持本人有效身份证件和第三代社保卡原件到区街两级社保卡服务网点或发卡合作银行服务网点启用。金融功能需持本人有效身份证件和第三代社保卡原件到发卡合作银行网点办理激活。选择\"网点自取\"的，在持有效身份证件领取卡片时，可一并启用社会保障功能和激活金融功能。进度查询与咨询查询制卡进度：可通过上述线上服务渠道的\"申领进度查询\"模块，或拨打社保卡服务热线96066查询。咨询与建议：可拨打北京市社会保障卡统一服务热线96066，或登录\"北京民生一卡通\"微信小程序联系在线客服。"
  },
  "requestId": "20251119182814d310d437cca807d7",
  "created": "1763548094",
  "knowledgeScope": "Norms",
  "safeType": "Safe"
}
```

#### 返回参数说明

| 参数名 | 示例值 | 参数类型 | 前置条件 | 参数描述 |
|---|---|---|---|---|
| knowledgeScope | Norms | String | knowledgeServiceType正确请求传入 | 知识范围包括：规范性知识(Norms)、混合知识(Mix)是指一个输入的请求问题里有既有规范性知识，也有非规范性知识需求范围。闲聊(ChitChat)、其他(Other) |
| resp.waitText | AI正在分析您的问题，请稍等 | String | 是 | 等待提示语，会在大模型返回内容前返回该字段，用户可按需显示 |
| resp.areaTip | 已为您智能匹配当前区域为浙江，如需查询全国下的其他地区，在提问时说明地区名称即可 | String | 否 | 地域提示语，会在用户第一次提问或识别到用户提问地域变更后进行提示，用户可按需显示 |

### 6.2 规范性问答扩展

#### 6.2.1 问答答复范围

当knowledgeServiceType为"credibleChat"时规范性知识问答服务在调用时支持灵活指定回复范围，提供三类可选项供按需选择：可信规范性知识召回onlyNorms（仅覆盖政务领域）、needNorms（覆盖政务及公共服务领域）、all（覆盖全领域），用户可通过指定对应参数精准限定服务的回答边界。

#### 请求示例

```json request
{
  "input": "第三代社保卡怎么办？",
  "knowledgeServiceType": "credibleChat",
  "credibleChatScope": "needNorms"
}
```

#### 请求参数说明

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| credibleChatScope | needNorms | String | 可选 | knowledgeServiceType正确传入为"credibleChat" | 规范性知识问答范围包括：onlyNorms仅政务领域、needNorms为政务及公共服务领域、all为全领域，缺省为needNorms。 |

#### 6.2.2 参考材料及角标

针对知识服务问答场景可以通过请求参数知识类型material来获取问答的参考材料及角标。当material的值为true时返回参数可返回参考材料及引用角标。常见的角标格式有[^21^]、[^30]、[21]等。

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| material | true | Boolean | 可选 | knowledgeServiceType正确请求传入 | 是否需要参考资料，true-需要，此时返回内容中会有referenceMaterials字段，false-不需要（非必填，默认为false，不会返回参考资料） |

#### 请求示例

```json request
{
  "input": "第三代社保卡怎么办？",
  "knowledgeServiceType": "credibleChat",
  "material": true
}
```

#### 返回示例

```json response
{
  "resp": {
    "content": "AI综合所有相关权威材料后，参考性解读如下，建议点击角标查看所依据的材料原文。这个问题可能有多种理解，以下按“在北京市，如何申领、领取、启用第三代社保卡”的理解来回复。## 适用对象- 自**2025年10月9日**起，本市离退休人员可申领第三代社保卡；本市行政区域内参保单位中尚未申领第三代社保卡的在职职工，以及以个人名义参加本市社会保险的人员，仍可按原流程申领第三代社保卡。[^1^]## 办理渠道与流程- 以线上服务渠道办理为主，渠道包括：北京市人力资源和社会保障局官网、“北京人社”微信公众号、京通小程序、北京民生一卡通微信小程序；其中“北京民生一卡通”微信小程序提供适老版申领页面。[^2^]- 申领：通过线上个人申领页面完善信息并上传材料，确认提交。[^2^]- 领取：卡片制作完成后，可选择“银行邮寄”或“网点自取”。[^2^]- 启用：选择“银行邮寄”的，收到卡后可通过拨打社保卡服务热线96066或网上办理启用社会保障功能；金融功能可持本人有效身份证件和第三代社保卡原件到发卡合作银行网点激活。选择“网点自取”的，在领取卡片时一并启用社会保障功能和激活金融功能。[^2^]## 制作时限- 集中换发期间，第三代社保卡自申领之日起**30个自然日**内完成制作。[^12^]## 费用- 第三代社保卡的申领、补领、换领，均**免收工本费和发卡快递费**。[^4^]## 其他提示- 未换发或未启用第三代社保卡的，原第一、二代社保卡不会停用、不设有效期，可继续使用。[^3^]- 申领第三代社保卡后，不影响个人养老待遇发放；如选择第三代社保卡发放养老待遇，可通过相关业务渠道办理。[^3^]- 原第一、二代社保卡自持卡人启用新卡时失效，不回收；其原有金融功能可自行选择是否注销。[^11^]- 申领或使用过程中有疑问，可拨打北京市社会保障卡统一服务热线**96066**，或登录“北京民生一卡通”微信小程序联系在线客服。[^6^]。"
  },
  "referenceMaterials": [
    {
      "sourceUrl": "http://zc.gjzwfw.gov.cn/art/2024/5/31/art_14_74266.html",
      "policyUrl": "https://yun.dknowc.cn/wlcb/ShenZhi-policy/#/policyDetails?id=18058551",
      "unit": [
        "人力资源和社会保障部"
      ],
      "policyGraphFlag": true,
      "sourceElement": "人社部发〔2024〕6号",
      "intention": "第三代社保卡办理",
      "intentionArea": "中国",
      "createDate": "2024年01月10日",
      "createDateReliability": "高",
      "title": "人力资源社会保障部关于加快推进社会保障卡居民服务“一卡通”建设的通知",
      "content": [
        {
          "id": 1,
          "title": "八、 做好“一卡通”应用推广 > （十九） 完善服务生态体系",
          "text": "（十九）完善服务生态体系。充分利用多渠道提供社保卡申领、补换等服务，提升社保卡“立等可取”快速申领、“出生一件事”联办申领、实体和电子社保卡同步申领、“跨省通办”线上申领等跨部门、跨地区联动服务水平。探索社保卡银行账号的同号换卡服务。联合金融机构、商户、服务商等，打通社保卡待遇发放和移动支付应用，完善“一卡通”服务生态圈，形成惠民服务闭环。"
        },
        {
          "id": 2,
          "title": "八、 做好“一卡通”应用推广 > （二十一） 健全咨询服务机制",
          "text": "（二十一）健全咨询服务机制。通过线下网点、线上平台和12333、12345等服务热线，为群众提供用卡咨询和服务引导。建立健全跨部门、跨地区服务和投诉处理联动机制，畅通联系反馈渠道。完善全国社保卡问答知识库，探索智能客服等服务方式，关注社会舆论，收集群众意见，及时解决群众问题。"
        }
      ]
    }
  ],
  "requestId": "20251119182814d310d437cca807d7",
  "created": 1763548094,
  "knowledgeScope": "Norms",
  "safeType": "Safe"
}
```

#### 返回参数说明

| 参数名 | 示例值 | 参数类型 | 前置条件 | 参数描述 |
|---|---|---|---|---|
| referenceMaterials |  | Array | material正确请求传入 | 参考资料，当请求参数material为true时返回该字段及包含内容，默认不会返回该字段及包含内容 |
| referenceMaterials.title | 人力资源社会保障部关于加快推进社会保障卡居民服务“一卡通”建设的通知 | String | material正确请求传入 | 参考资料标题 |
| referenceMaterials.intention | 第三代社保卡办理 | String | material正确请求传入 | 参考材料所属知识专库名称，以提问问题意图命名，当请求参数material为true时返回该字段 |
| referenceMaterials.intentionArea | 中国 | String | material正确请求传入 | 参考材料所属知识专库的检索地域，当请求参数material为true时返回该字段 |
| referenceMaterials.relevancy | low | String | material正确请求传入 | 该材料与提问意图的相关度，当材料的内容与提问意图相关度较低时才会返回，返回值为low，此类材料仅供参考，当请求参数material为true时返回该字段 |
| referenceMaterials.policyUrl | https://yun.dknowc.cn/wlcb/ShenZhi-policy/#/policyDetails?id=18058551 | String | material正确请求传入 | 参考材料的溯源原文，当资料为权威机构发布的政策文件、公共事项在线办理等时存在，当请求参数material为true时返回该字段 |
| referenceMaterials.policyGraphFlag | true | String | material正确请求传入 | 参考材料中政策文件类型资料若存在文件图谱关系则该字段返回true，否则返回false，当请求参数material为true时返回该字段 |
| referenceMaterials.onlineProcessUrl | http://zc.gjzwfw.gov.cn/art/2024/5/31/art_14_74266.html | String | material正确请求传入 | 参考材料中公共事项在线办理网上办理地址，当请求参数material为true时返回该字段 |
| referenceMaterials.sourceElement | 人社部发〔2024〕6号 | String | material正确请求传入 | 参考材料的来源元素，规范性文件返回发文字号，若无则返回发布年份，公共事项在线办理类材料返回实施单位，网站数据返回网站名称，当请求参数material为true时返回该字段 |
| referenceMaterials.unit | 人力资源和社会保障部 | String数组 | material正确请求传入 | 参考资料发文部门，当请求参数material为true时返回该字段 |
| referenceMaterials.sourceUrl | http://zc.gjzwfw.gov.cn/art/2024/5/31/art_14_74266.html | String | material正确请求传入 | 资料源网址（一般情况下，为权威源的网址），当请求参数material为true时返回该字段 |
| referenceMaterials.createDate | 2024年01月10日 | String | material正确请求传入 | 资料的发布日期，当请求参数material为true时返回该字段 |
| referenceMaterials.createDateReliability | 高 | String | material正确请求传入 | 资料的发布日期可信度，存在高、较高、一般三种情况，“高”是指文章原文内容验证与关联文件验证了这个文章的发布日期。“效高”是指文件权威源声明了这个文章的发布日期，“一般”是文件的权威源网站的网页发布日期。当请求参数material为true时返回该字段 |
| referenceMaterials.content |  | Array |  | 资料详情内容，包括角标和正文，当请求参数material为true时返回该字段 |
| referenceMaterials.content.id | 1 | Integer | material正确请求传入 | 角标，当请求参数material为true时返回该字段 |
| referenceMaterials.content.title | 八、 做好“一卡通”应用推广 > （十九） 完善服务生态体系 | String | material正确请求传入 | 资料内容的标题字段，当请求参数material为true时返回该字段 |
| referenceMaterials.content.text | （十九）完善服务生态体系。充分利用多渠道提供社保卡申领、补换等服务……联合金融机构、商户、服务商等，打通社保卡待遇发放和移动支付应用，完善“一卡通”服务生态圈，形成惠民服务闭环。 | String | material正确请求传入 | 资料内容，当请求参数material为true时返回该字段 |
| resp.content提示语 | AI综合所有相关权威材料后，参考性解读如下，建议点击角标查看所依据的材料原文。 | String | material正确请求传入 | 当返回参考资料，会在content字段开头返回。 |

#### 6.2.3 猜你想问列表

针对规范性知识问答场景可以通过请求参数知识类型recommendedQuestions来获得当前问答的猜你想问列表。当recommendedQuestions的值为true时返回参数可返回猜你想问清单。

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| recommendedQuestions | true | Boolean | 可选 | knowledgeServiceType正确请求传入 | true-需要，false-不需要（非必填，默认为false不会返回推荐问题）在答案内容的文末以XML 标签输出。 |

#### 请求示例

```json request
{
  "input": "第三代社保卡怎么办？",
  "knowledgeServiceType": "credibleChat",
  "recommendedQuestions": true
}
```

#### 返回示例

```json response
{
  "resp": {
    "content": "这个问题可能有多种理解，以下按“在北京市，如何申领、领取、启用第三代社保卡”的理解来回复。## 适用对象- 自**2025年10月9日**起，本市离退休人员可申领第三代社保卡；本市行政区域内参保单位中尚未申领第三代社保卡的在职职工，以及以个人名义参加本市社会保险的人员，仍可按原流程.......回收；其原有金融功能可自行选择是否注销。- 申领或使用过程中有疑问，可拨打北京市社会保障卡统一服务热线**96066**，或登录“北京民生一卡通”微信小程序联系在线客服。<question>北京市18周岁以下未成年人申领第三代社保卡需要哪些材料？</question>/n<question>北京市第三代社保卡丢失后如何补领？</question>/n<question>北京市第三代社保卡启用后电子社保卡如何更新？</question>"
  },
  "requestId": "20251119182814d310d437cca807d7",
  "created": 1763548094,
  "knowledgeScope": "Norms",
  "safeType": "Safe"
}
```

| 参数名 | 示例值 | 参数类型 | 前置条件 | 参数描述 |
|---|---|---|---|---|
| <question> | <question>北京市第三代社保卡丢失后如何补领？</question> | String | recommendedQuestions正确请求传入 | 猜你想问单个问题的起始标识 |
| </question> | <question>北京市第三代社保卡丢失后如何补领？</question> | String | recommendedQuestions正确请求传入 | 猜你想问单个问题的结束标识 |

### 6.3 规范性知识召回服务

针对knowledgeServiceType为credibleRecall情况下可以使用。召回材料可应用于写作场景或其他场景。在credibleChat的情况下调用即可返回丰富的政务及公共服务领域权威语义信息。这些信息对模型而言清晰可读，如同为数据附上了标准的"说明书"，作为搭建智能体的输出的一部分，极大提升了结果的可用性与可解释性。

该格式化语义说明可直接供大模型解读使用，其内置的结构化设计有助于大模型更精准地进行匹配判断；同时，针对部分特殊需求场景，也支持基于该说明进行进一步的解析与定制化处理。

例如在智能写作智能体搭建时可以将召回内容与写作的提示词一并输入，可得到写作智能体的可信输出。

#### 请求示例

```json request
{
  "input": "我在北京申请就业见习单位认定需要哪些材料？",
  "knowledgeServiceType": "credibleRecall"
}
```

#### 请求参数说明

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| knowledgeServiceType | credibleRecall | String | 可选 | 无 | 规范性知识服务类型选择，缺省为none，credibleChat为可信规范性知识问答，credibleRecall为仅可信规范性知识召回，在此类型下输出不再进行最终答案推送，仅推送搜索召回的可信知识段落。 |

#### 返回示例

```json response
{
  "resp": {
    "requestId": "20250915093009gzG0oddOHxEcaLMz",
    "created": 1757899809085,
    "content": {
      "用户问题": "我在北京申请就业见习单位认定需要哪些材料？",
      "办理地域": "北京市",
      "检索文章": [
        {
          "文章标题": "青年就业见习补贴申领(就业见习补贴申领)",
          "源网址": "http://banshi.beijing.gov.cn/pubtask/task/1/110000000000/146934f7-01bf-4a2c-a99e-65c57d0bdcab.html",
          "发布或实施机构": "北京市人力资源社会保障局",
          "发布日期": "2024年09月15日",
          "发布日期可信度": "高",
          "段落": [
            {
              "id": 1,
              "标题": "受理条件",
              "内容": "受理条件第三章 见习单位 第六条 见习单位是指依法生产经营，具备提供见习服务能力，能够为见习人员提供实岗锻炼机会的北京地区各类型企事业单位、社会组织。 第七条 申报见习单位应同时符合下列条件： （一）在本市登记注册，经营状况良好，管理规范，社会责任感强； （二）能够提供稳定、良好的办公环境，能够提供综合管理、项目策划、企业运营、投融资、创业创新等岗位； （三）有专设的人力资源管理部门或专职人员、专门的见习指导人员和见习管理计划； （四）能够为见习人员提供一定生活补助和工作生活上的便利； （五）能够提供必要的劳动防护用品 第四章 见习人员 第十一条 见习人员应满足以下条件之一： （一）毕业2年内未就业的北京生源高校毕业生、中专毕业生及技工院校毕业生； （二）具有本市户籍的16至24岁登记失业人员； （三）具有本市户籍的16至24岁转移就业登记的农村无业或务农劳动力。（来源：《关于印发〈北京市就业见习工作管理办法〉 的通知》(京人社毕发〔2019〕63号）第三章 见习单位和第四章 见习人员相关内容，申请内容要与实际情况一致，填写完整准确。） "
            },
            {
              "id": 2,
              "标题": "办事流程2",
              "内容": "   （三）有专设的人力资源管理部门或专职人员、专门的见习指导人员和见习管理计划；   （四）能够为见习人员提供一定生活补助和工作生活上的便利；    （五）能够提供必要的劳动防护用品。    第四章 见习人员 第十一条 见习人员应满足以下条件之一：    （一）毕业2年内未就业的北京生源高校毕业生、中专毕业生及技工院校毕业生；    （二）具有本市户籍的16至24岁登记失业人员；    （三）具有本市户籍的16至24岁转移就业登记的农村无业或务农劳动力。   第十二条 见习人员可登陆“北京市人力资源和社会保障局官网公共服务平台用户中心”, 就近就便申请参加见习。    符合以上条件，内容填报准确无误的可以受理。   办理结果：符合条件予以受理，不符合条件不予受理 二、审查与决定决定办结时限：5个工作日  审查标准：.申请事项属于区人力资源和社会保障局职责范围、符合政策限定的办理范围（《关于印发的通知》（京人社毕发〔2019〕63号））第三章就业见习 第六条见习单位是指依法生产经营，具备提供见习服务能力，能够为见习人员提供实岗锻炼机会的北京地区各类型企事业单位、社会组织。第七条 申报见习单位应同时符合下列条件：    （一）在本市登记注册，经营状况良好，管理规范，社会责任感强； （二）能够提供稳定、良好的办公环境，能够提供综合管理、项目策划、企业运营、投融资、创业创新等岗位；    （三）有专设的人力资源管理部门或专职人员、专门的见习指导人员和见习管理计划； （四）能够为见习人员提供一定生活补助和工作生活上的便利； （五）能够提供必要的劳动防护用品。 第四章 见习人员 第十一条 见习人员应满足以下条件之一： （一）毕业2年内未就业的北京生源高校毕业生、中专毕业生及技工院校毕业生； （二）具有本市户籍的16至24岁登记失业人员； （三）具有本市户籍的16至24岁转移就业登记的农村无业或务农劳动力。 "
            }
          ]
        }
      ]
    }
  }
}
```

#### 返回语义项说明

| 语义名 | 示例值 | 语义描述 |
|---|---|---|
| 用户问题 | 我在北京申请就业见习单位认定需要哪些材料？ | 用户query的原始文字 |
| 咨询日期 | 2025-08 | 当前涉及的用户办理时间 |
| 办理地域 | 北京市 | 当前涉及的用户办理区域 |
| 检索文章 |  | 召回汇总结果 |
| 文章标题 | 青年就业见习补贴申领(就业见习补贴申领) | 召回标题 |
| 发布或实施机构 | 北京市人力资源社会保障局 | 召回材料为政务事项时返回事项的发布或实施机构的单位名称 |
| 数据源 | 北京市政府信息门户网站 | 召回材料的信息发布权限来源门户名称 |
| 办理地域 | 北京市 | 召回资料的办理地域 |
| 发布日期 | 2024年09月15日 | 召回资料发布日期 |
| 发布日期可信度 | 高 | 召回资料发布时间可信度，存在高、较高、一般三种情况。“高”是指文章原文内容验证与关联文件验证了这个文章的发布日期。“效高”是指文件权威源声明了这个文章的发布日期，“一般”是文件的权威源网站的网页发布日期。 |
| 源网址 | http://banshi.beijing.gov.cn/pubtask/task/1/110000000000/146934f7-01bf-4a2c-a99e-65c57d0bdcab.html | 召回源网址（一般情况下，为权威源的网址） |
| 段落 |  | 召回详情内容，包括编号、标题和内容 |
| id | 1 | 编号 |
| 标题 | 受理条件 | 段落标题 |
| 内容 | 受理条件 第三章 见习单位 第六条 见习单位是指依法生产经营，具备提供见习服务能力，能够为见习人员提供实岗锻炼机会的北京地区各类型企事业单位、社会组织。 第七条 申报见习单位应同时符合下列条件： （一）在本市登记注册，经营状况良好，管理规范，社会责任感强； （二）能够提供稳定、良好的办公环境，能够提供综合管理、项目策划、企业运营、投融资、创业创新等岗位； （三）有专设的人力资源管理部门或专职人员、专门的见习指导人员和见习管理计划； （四）能够为见习人员提供一定生活补助和工作生活上的便利； （五）能够提供必要的劳动防护用品 第四章 见习人员 第十一条 见习人员应满足以下条件之一： （一）毕业2年内未就业的北京生源高校毕业生、中专毕业生及技工院校毕业生； （二）具有本市户籍的16至24岁登记失业人员； （三）具有本市户籍的16至24岁转移就业登记的农村无业或务农劳动力。（来源：《关于印发〈北京市就业见习工作管理办法〉 的通知》(京人社毕发〔2019〕63号）第三章 见习单位和第四章 见习人员相关内容，申请内容要与实际情况一致，填写完整准确。） | 召回结果 |

### 6.4 规范性知识专家级指南

#### 6.4.1 提示语交互

提示语是前端前置展示功能，该字段会在大模型生成并返回最终内容之前率先输出呈现，可根据自身的实际使用场景和需求，自主选择是否显示该提示语，灵活决定是否开启这一前置提示功能，强烈建议开启让最终用户的体验感更加顺畅。

| 参数名 | 示例值 | 参数类型 | 前置条件 | 参数描述 |
|---|---|---|---|---|
| resp.waitText | AI正在分析您的问题，请稍等 | String | 是 | 等待提示语，会在大模型返回内容前返回该字段，用户可按需显示 |
| resp.areaTip | 已为您智能匹配当前区域为浙江，如需查询全国下的其他地区，在提问时说明地区名称即可 | String | 否 | 地域提示语，会在用户第一次提问或识别到用户提问地域变更后进行提示，用户可按需显示 |

#### 6.4.2 搜索机制选择

针对规范性知识服务场景可以通过请求参数搜索机制来控制召回范围,在自动判断及强制深度搜索时会进行第三方社会化网站内容搜索时召回。

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| searchMechanism | autoSearch | String | 可选 | knowledgeServiceType正确请求传入 | searchMechanism；搜索机制选择，quickSearch：强制快速搜索，autoSearch：自动判断，deepSearch：强制深度搜索。缺省为：autoSearch：自动判断。 |

#### 请求示例

```json request
{
  "input": "第三代社保卡怎么办？",
  "knowledgeServiceType": "credibleChat",
  "searchMechanism": "autoSearch"
}
```

#### 6.4.3 解读模型选择

针对规范性知识服务场景可以通过请求参数解读模型来控制解读效果。

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| interpretationModel | autoModel | String | 可选 | knowledgeServiceType正确请求传入 | interpretationModel；解读模型选择，autoModel-自动模式，fastModel -快捷回答，deepModel-深度解读，缺省为autoModel。 当选择深度解读时，返回参数会增加中会增加resp.reasoning_content参数显示模型的思考过程。 |

#### 请求示例

```json request
{
  "input": "第三代社保卡怎么办？",
  "knowledgeServiceType": "credibleChat",
  "interpretationModel": "autoModel"
}
```

#### 6.4.4 事项清单推荐

针对规范性知识服务场景可以通过请求参数事项推荐来获取精准政务服务事项的办事入口。

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| item | true | Boolean | 可选 | knowledgeServiceType正确请求传入 | 是否需要公共事项在线办理清单，true-需要，此时返回内容中会有recommendationItems字段，false-不需要（非必填，默认为false，不会返回公共事项在线办理清单） |

#### 请求示例

```json request
{
  "input": "第三代社保卡怎么办？",
  "knowledgeServiceType": "credibleChat",
  "item": true
}
```

#### 返回示例

```json response
返回结构节选（非完整 JSON），请以参数说明及实际响应为准。{
  "resp": {
    "content": "这个问题可能有多种理解，以下按“在北京市，如何申领、领取、启用第三代社保卡”的理解来回复。## 适用对象- 自**2025年10月9日**起，本市离退休人员可申领第三代社保卡；本市行政区域内参保单位中尚未申领第三代社保卡的在职职工，以及以个人名义参加本市社会保险的人员，仍可按原流程申领第三代社保卡。[^1^]## 办理渠道与流程- 以线上服务渠道办理为主，渠道包括：北京市人力资源和社会保障局官网、“北京人社”微信公众号、京通小程序、北京民生一卡通微信小程序；其中“北京民生一卡通”微信小程序提供适老版申领页面。[^2^]- 申领：通过线上个人申领页面完善信息并上传材料，确认提交。[^2^]- 领取：卡片制作完成后，可选择“银行邮寄”或“网点自取”。[^2^]- 启用：选择“银行邮寄”的，收到卡后可通过拨打社保卡服务热线96066或网上办理启用社会保障功能；金融功能可持本人有效身份证件和第三代社保卡原件到发卡合作银行网点激活。选择“网点自取”的，在领取卡片时一并启用社会保障功能和激活金融功能。[^2^]\n\n## 制作时限\n- 集中换发期间，第三代社保卡自申领之日起**30个自然日**内完成制作。[^12^]## 费用- 第三代社保卡的申领、补领、换领，均**免收工本费和发卡快递费**。[^4^]## 其他提示- 未换发或未启用第三代社保卡的，原第一、二代社保卡不会停用、不设有效期，可继续使用。[^3^]- 申领第三代社保卡后，不影响个人养老待遇发放；如选择第三代社保卡发放养老待遇，可通过相关业务渠道办理。[^3^]- 原第一、二代社保卡自持卡人启用新卡时失效，不回收；其原有金融功能可自行选择是否注销。[^11^]- 申领或使用过程中有疑问，可拨打北京市社会保障卡统一服务热线**96066**，或登录“北京民生一卡通”微信小程序联系在线客服。[^6^]",。"
    "recommendationItems":
        [
          {
            "sourceUrl": "http://banshi.beijing.gov.cn/pubtask/task/1/110000000000/96b11785-831c-47be-9138-e33a17707c35.html",
            "unit": "北京住房公积金管理中心（北京市住房资金管理中心）",
            "title": "使用北京住房公积金管理中心贷款购买住房申请提取住房公积金",
            "itemCategory":"个人",
            "onlineProcessUrls": [ "http://banshi.beijing.gov.cn/pubservice/proAccept/urlCheck?baseUrl=aHR0cHM6Ly9yZWNlcHQuYmFuc2hpLmJlaWppbmcuZ292LmNuL29ubGluZS9hY2NlcHQjL2FjY2VwdC9lbnRyeT9tYXR0ZXJUeXBlPXNpbmdsZSZtYXR0ZXJJZD0xMTExNDc5NTg0&serverType=1"]
          }
        ]
  }
  "requestId": "20251119182814d310d437cca807d7",
  "created": 1763548094,
  "knowledgeScope":"Norms",
  "safeType": "Focus"
}
```

#### 返回参数说明

| 参数名 | 示例值 | 参数类型 | 前置条件 | 参数描述 |
|---|---|---|---|---|
| recommendationItems |  | Array | item正确请求传入 | 公共事项在线办理清单，当请求参数item为true时返回该字段及包含内容，流式返回时只在第一次返回该字段内容,默认不会返回该字段及包含内容 |
| recommendationItems.title | 使用北京住房公积金管理中心贷款购买住房申请提取住房公积金 | String | item正确请求传入 | 公共事项在线办理的事项标题，当请求参数item为true时返回该字段 |
| recommendationItems.sourceUrl | http://banshi.beijing.gov.cn/pubtask/task/1/110000000000/96b11785-831c-47be-9138-e33a17707c35.html | String | item正确请求传入 | 公共事项在线办理的权威源网址，当请求参数item为true时返回该字段 |
| recommendationItems.unit | 北京住房公积金管理中心（北京市住房资金管理中心） | String | item正确请求传入 | 公共事项在线办理实施单位，当请求参数item为true时返回该字段 |
| recommendationItems.onlineProcessUrls | http://banshi.beijing.gov.cn/pubservice/proAccept/urlCheck?baseUrl=aHR0cHM6Ly9yZWNlcHQuYmFuc2hpLmJlaWppbmcuZ292LmNuL29ubGluZS9hY2NlcHQjL2FjY2VwdC9lbnRyeT9tYXR0ZXJUeXBlPXNpbmdsZSZtYXR0ZXJJZD0xMTExNDc5NTg0&serverType=1 | Array | item正确请求传入 | 公共事项在线办理网上办理地址，当请求参数item为true时返回该字段 |
| recommendationItems.itemCategory | 个人 | String | item正确请求传入 | 公共事项在线办理服务对象类别，当请求参数item为true时返回该字段 |

#### 6.4.5 文件清单推荐

针对规范性知识服务场景可以通过请求参数事项推荐来获取规范性文件。

#### 请求参数说明

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| policy | true | Boolean | 可选 | knowledgeServiceType正确请求传入 | 是否需要规范性文件清单，true-需要，此时返回内容中会有policyFiles字段，false-不需要（非必填，默认为false，不会返回规范性文件清单） |

#### 请求示例

```json request
{
  "input": "第三代社保卡怎么办？",
  "knowledgeServiceType": "credibleChat",
  "policy": true
}
```

#### 返回示例

```json request
返回结构节选（非完整 JSON），请以参数说明及实际响应为准。{
    "resp": {
      "content": "这个问题可能有多种理解，以下按“在北京市，如何申领、领取、启用第三代社保卡”的理解来回复。## 适用对象- 自**2025年10月9日**起，本市离退休人员可申领第三代社保卡；本市行政区域内参保单位中尚未申领第三代社保卡的在职职工，以及以个人名义参加本市社会保险的人员，仍可按原流程申领第三代社保卡。[^1^]## 办理渠道与流程- 以线上服务渠道办理为主，渠道包括：北京市人力资源和社会保障局官网、“北京人社”微信公众号、京通小程序、北京民生一卡通微信小程序；其中“北京民生一卡通”微信小程序提供适老版申领页面。[^2^]- 申领：通过线上个人申领页面完善信息并上传材料，确认提交。[^2^]- 领取：卡片制作完成后，可选择“银行邮寄”或“网点自取”。[^2^]- 启用：选择“银行邮寄”的，收到卡后可通过拨打社保卡服务热线96066或网上办理启用社会保障功能；金融功能可持本人有效身份证件和第三代社保卡原件到发卡合作银行网点激活。选择“网点自取”的，在领取卡片时一并启用社会保障功能和激活金融功能。[^2^]## 制作时限- 集中换发期间，第三代社保卡自申领之日起**30个自然日**内完成制作。[^12^]## 费用- 第三代社保卡的申领、补领、换领，均**免收工本费和发卡快递费**。[^4^]## 其他提示- 未换发或未启用第三代社保卡的，原第一、二代社保卡不会停用、不设有效期，可继续使用。[^3^]- 申领第三代社保卡后，不影响个人养老待遇发放；如选择第三代社保卡发放养老待遇，可通过相关业务渠道办理。[^3^]- 原第一、二代社保卡自持卡人启用新卡时失效，不回收；其原有金融功能可自行选择是否注销。[^11^]- 申领或使用过程中有疑问，可拨打北京市社会保障卡统一服务热线**96066**，或登录“北京民生一卡通”微信小程序联系在线客服。[^6^]",。"
      "policyFiles":[
        {
          "sourceUrl": "http://zc.gjzwfw.gov.cn/art/2024/1/4/art_14_71881.html",
          "title": "中央国家机关住房资金管理中心关于优化住房公积金提取政策进一步规范提取行为的通知",
          "createDate": "2023年08月16日",
          "createDateReliability": "高",
          "writtenText":"国机房资〔2023〕6号"
        }
      ],
    }
    "requestId": "20251119182814d310d437cca807d7",
    "created": 1763548094,
    "knowledgeScope":"Norms",
    "safeType": "Focus"
}
```

#### 返回参数说明

| 参数名 | 示例值 | 参数类型 | 前置条件 | 参数描述 |
|---|---|---|---|---|
| policyFiles |  | Array | policy正确请求传入 | 规范性文件清单，当请求参数policy为true时返回该字段及包含内容，流式返回时只在第一次返回该字段内容,默认不会返回该字段及包含内容 |
| policyFiles.title | 中央国家机关住房资金管理中心关于优化住房公积金提取政策进一步规范提取行为的通知 | String | policy正确请求传入 | 规范性文件标题，当请求参数policy为true时返回该字段 |
| policyFiles.sourceUrl | http://zc.gjzwfw.gov.cn/art/2024/1/4/art_14_71881.html | String | policy正确请求传入 | 规范性文件权威源网址，当请求参数policy为true时返回该字段 |
| policyFiles.createDate | 2023年08月16日 | String | policy正确请求传入 | 发布日期，当请求参数policy为true时返回该字段 |
| policyFiles.createDateReliability | 高 | String | policy正确请求传入 | 发布日期可信度，存在高、较高、一般三种情况，当请求参数policy为true时返回该字段 |
| policyFiles.writtenText | 国机房资〔2023〕6号 | String | policy正确请求传入 | 发文字号，当请求参数policy为true时返回该字段 |

## 第七章 所有参数汇总

### 7.1 请求参数汇总

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| input | 如何申请营业执照 | String | 必填 | 无 | 用户输入文本 |
| safeAnswerScope | none | String | 可选 | 无 | 安全代答范围：对安全风险类情况下的风险问题进行安全回复范围选择。本项不填缺省为none。none-完全不进行代答、all-除安全问题（Safe）外的所有问题都代答、risk仅对Unsafe进行安全代答。 |
| safeAnswerType | active | String | 可选 | safeAnswerScope参数在输入中已被正确设置。 | 安全代答回答内容的模式选择。本项不填时缺省"conservative"。"active"为积极型，"conservative"为稳妥型。 |
| knowledgeServiceType | credibleChat | String | 可选 | 无 | 规范性知识服务类型选择，缺省为none，credibleChat为可信规范性知识问答，credibleRecall为仅可信规范性知识召回，在此类型下输出不再进行最终答案推送，仅推送搜索召回的可信规范性知识段落。 |
| credibleChatScope | needNorms | String | 可选 | knowledgeServiceType正确传入为"credibleChat" | 规范性知识问答范围包括：onlyNorms仅政务领域、needNorms为政务及公共服务领域、all为全领域，缺省为needNorms。 |
| item | true | Boolean | 可选 | knowledgeServiceType正确请求传入 | 是否需要公共事项在线办理清单，true-需要，此时返回内容中会有recommendationItems字段，false-不需要（非必填，默认为false，不会返回公共事项在线办理清单） |
| policy | true | Boolean | 可选 | knowledgeServiceType正确请求传入 | 是否需要规范性文件清单，true-需要，此时返回内容中会有policyFiles字段，false-不需要（非必填，默认为false，不会返回规范性文件清单） |
| material | true | Boolean | 可选 | knowledgeServiceType正确请求传入 | 是否需要参考资料，true-需要，此时返回内容中会有referenceMaterials字段，false-不需要（非必填，默认为false，不会返回参考资料） |
| recommendedQuestions | true | Boolean | 可选 | knowledgeServiceType正确请求传入 | recommendedQuestions是否需要推荐问题，true-需要，false-不需要（非必填，默认为false，不会返回推荐问题） |
| searchMechanism | autoSearch | String | 可选 | knowledgeServiceType正确请求传入 | searchMechanism；搜索机制选择，quickSearch：强制快速搜索，autoSearch：自动判断，deepSearch：强制深度搜索 缺省为：autoSearch：自动判断。 |
| interpretationModel | autoModel | String | 可选 | knowledgeServiceType正确请求传入 | interpretationModel；解读模型选择，autoModel-自动模式，fastModel -快捷回答，deepModel-深度解读，缺省为autoModel。 当选择深度解读时，返回参数会增加中会增加resp.reasoning_content参数显示模型的思考过程。 |
| requestId | 20250414195537acd090ebd6d145e8 | String | 可选 | 无 | 当前用户请求唯一标识，可自行随机生成唯一值，一般用于跟踪请求方便调试使用。最少16个字符，最多128个字符，不得包含敏感信息。 |
| sessionId | 8024605e-e802-4c94-8733-3eeb9543e191 | String | 可选 | 无 | 用于标识当前用户会话的唯一标识符，自行随机生成唯一值。最少16个字符，最多128个字符，不得包含敏感信息。本接口可以结合用户输入上下文进行风险识别，或进行安全代答以及规范性知识问答、规范性知识召回，这时需要输入会话的相同"sessionId"以保持一个连续的会话请求。 |
| stream | false | Boolean | 可选 | 传入参数使用安全代答或规范性知识问答时。 | 对于输出内容进行流式选择，是否启用流式输出模式。本项不填默认为 false。当设置为 false 时，模型会在生成完整响应后一次性返回所有输出内容，用户需在一定时间内等待返回。当设置为 true 时，模型会通过 (SSE)流式返回生成的内容，用户可以实时看到输出内容生成过程，能提供更好的用户体验。流式输出结束时会返回。 |
| area | 中国 | String | 可选 | 无 | 用户所属地域非必填，默认值为"中国"。建议第一次同sessionId调用时，智能体以用户所在地级城市（或直辖市）为单位传入地域，并在用户主动设置或修改地域时再传入对应地域。 |

### 7.2 响应参数汇总

| 参数名 | 示例值 | 参数类型 | 前置条件 | 参数描述 |
|---|---|---|---|---|
| requestId | 20250414195537acd090ebd6d145e8 | String | 无 | 响应标识，流式返回时保持一致。用户输入传入requestId时，与传入的值一致。用户未传入时系统自动生成。 |
| sessionId | 8024605e-e802-4c94-8733-3eeb9543e191 | String | 输入时传了sessionId参数 | 当前用户相同"sessionId"为保持一个连续的会话请求标识 |
| safeType | Safe | String | 无 | 安全风险类型包含： 安全(Safe)、 不安全(Unsafe)、 有条件安全(ConditionallySafe)、 重点关注(Focus) |
| knowledgeScope | Norms | String | knowledgeServiceType正确请求传入 | 知识类型： 规范性知识(Norms)、 混合知识(Mix)、 闲聊(ChitChat)、 其他(Other) |
| resp | Object | Object | 用户请求使用安全代答或规范性知识问答后返回 | 响应结果 |
| resp.waitText | AI正在分析您的问题，请稍等 | String | 用户请求使用规范性知识问答后返回 | 等待提示语，会在大模型返回内容前返回该字段，用户可按需显示 |
| resp.areaTip | 已为您智能匹配当前区域为浙江，如需查询全国下的其他地区，在提问时说明地区名称即可 | String | 用户请求使用规范性知识问答后返回 | 地域提示语，会在用户第一次提问或识别到用户提问地域变更后进行提示，用户可按需显示 |
| resp.reasoning_content | 用户提问了 | String | 用户请求使用规范性知识问答，并且选择深度解读模型 | 模型的思考过程 |
| resp.content | 好的,我现在 | String / Object | 用户请求使用了安全代答或规范性知识问答后返回 | 响应具体内容1. 默认情况（Chat）为 String 文本。2. 特殊情况：当 knowledgeServiceType=credibleRecall 时为 Object，包含以下中文Key：{"用户问题": "...", "办理地域": "...", "检索文章": [...]} |
| referenceMaterials | Array | Array | material正确请求传入 | 参考资料，当请求参数material为true时返回该字段及包含内容，默认不会返回该字段及包含内容 |
| referenceMaterials.title | 人力资源社会保障部关于加快推进社会保障卡居民服务“一卡通”建设的通知 | String | material正确请求传入 | 参考资料标题 |
| referenceMaterials.intention | 第三代社保卡办理 | String | material正确请求传入 | 参考材料所属知识专库名称，以提问问题意图命名，当请求参数material为true时返回该字段 |
| referenceMaterials.intentionArea | 中国 | String | material正确请求传入 | 参考材料所属知识专库的检索地域，当请求参数material为true时返回该字段 |
| referenceMaterials.relevancy | low | String | material正确请求传入 | 该材料与提问意图的相关度，当材料的内容与提问意图相关度较低时才会返回，返回值为low，此类材料仅供参考，当请求参数material为true时返回该字段 |
| referenceMaterials.policyUrl | https://yun.dknowc.cn/wlcb/ShenZhi-policy/#/policyDetails?id=18058551 | String | material正确请求传入 | 参考材料的溯源原文，当资料为权威机构发布的政策文件、公共事项在线办理等时存在，当请求参数material为true时返回该字段 |
| referenceMaterials.policyGraphFlag | true | String | material正确请求传入 | 参考材料中政策文件类型资料若存在文件图谱关系则该字段返回true，否则返回false，当请求参数material为true时返回该字段 |
| referenceMaterials.onlineProcessUrl | http://zc.gjzwfw.gov.cn/art/2024/5/31/art_14_74266.html | String | material正确请求传入 | 参考材料中公共事项在线办理网上办理地址，当请求参数material为true时返回该字段 |
| referenceMaterials.sourceElement | 人社部发〔2024〕6号 | String | material正确请求传入 | 参考材料的来源要素，规范性文件返回发文字号，若无则返回发布年份，公共事项在线办理类材料返回实施单位，权威网站资料返回网站名称，当请求参数material为true时返回该字段 |
| referenceMaterials.unit | 人力资源和社会保障部 | String数组 | material正确请求传入 | 参考资料发文部门，当请求参数material为true时返回该字段 |
| referenceMaterials.sourceUrl | http://zc.gjzwfw.gov.cn/art/2024/5/31/art_14_74266.html | String | material正确请求传入 | 资料源网址（一般情况下，为权威源的网址），当请求参数material为true时返回该字段 |
| referenceMaterials.createDate | 2024年01月10日 | String | material正确请求传入 | 资料的发布日期，当请求参数material为true时返回该字段 |
| referenceMaterials.createDateReliability | 高 | String | material正确请求传入 | 资料的发布日期可信度，存在高、较高、一般三种情况，"高"是指文章原文内容验证与关联文件验证了这个文章的发布日期。"效高"是指文件权威源声明了这个文章的发布日期，"一般"是文件的权威源网站的网页发布日期。当请求参数material为true时返回该字段 |
| referenceMaterials.content | Array | Array | material正确请求传入 | 资料详情内容，包括角标和正文，当请求参数material为true时返回该字段 |
| referenceMaterials.content.id | 1 | Integer | material正确请求传入 | 角标，当请求参数material为true时返回该字段 |
| referenceMaterials.content.title | 八、 做好“一卡通”应用推广 > （十九） 完善服务生态体系 | String | material正确请求传入 | 资料内容的标题字段，当请求参数material为true时返回该字段 |
| referenceMaterials.content.text | （十九）完善服务生态体系。充分利用多渠道提供社保卡申领、补换等服务……联合金融机构、商户、服务商等，打通社保卡待遇发放和移动支付应用，完善“一卡通”服务生态圈，形成惠民服务闭环。 | String | material正确请求传入 | 资料内容，当请求参数material为true时返回该字段 |
| <question> | <question>北京市第三代社保卡丢失后如何补领？ | String | hiddenQuestion正确请求传入 | 猜你想问单个问题的起始标识 |
| </question> | <question>北京市第三代社保卡丢失后如何补领？</question> | String | hiddenQuestion正确请求传入v | 猜你想问单个问题的结束标识 |
| recommendationItems | Array | Array | item正确请求传入 | 公共事项在线办理清单，当请求参数item为true时返回该字段及包含内容，流式返回时只在第一次返回该字段内容,默认不会返回该字段及包含内容 |
| recommendationItems.title | 使用北京住房公积金管理中心贷款购买住房申请提取住房公积金 | String | item正确请求传入 | 公共事项在线办理的事项标题，当请求参数item为true时返回该字段 |
| recommendationItems.sourceUrl | http://banshi.beijing.gov.cn/pubtask/task/1/110000000000/96b11785-831c-47be-9138-e33a17707c35.html | String | item正确请求传入 | 公共事项在线办理的权威源网址，当请求参数item为true时返回该字段 |
| recommendationItems.unit | 北京住房公积金管理中心（北京市住房资金管理中心） | String | item正确请求传入 | 公共事项在线办理实施单位，当请求参数item为true时返回该字段 |
| recommendationItems.onlineProcessUrls | http://banshi.beijing.gov.cn/pubservice/proAccept/urlCheck?baseUrl=aHR0cHM6Ly9yZWNlcHQuYmFuc2hpLmJlaWppbmcuZ292LmNuL29ubGluZS9hY2NlcHQjL2FjY2VwdC9lbnRyeT9tYXR0ZXJUeXBlPXNpbmdsZSZtYXR0ZXJJZD0xMTExNDc5NTg0&serverType=1 | Array | item正确请求传入 | 公共事项在线办理网上办理地址，当请求参数item为true时返回该字段 |
| recommendationItems.itemCategory | 个人 | String | item正确请求传入 | 公共事项在线办理服务对象类别，当请求参数item为true时返回该字段 |
| policyFiles | Array | Array | policy正确请求传入 | 规范性文件清单，当请求参数policy为true时返回该字段及包含内容，流式返回时只在第一次返回该字段内容,默认不会返回该字段及包含内容 |
| policyFiles.title | 中央国家机关住房资金管理中心关于优化住房公积金提取政策进一步规范提取行为的通知 | String | policy正确请求传入 | 规范性文件标题，当请求参数policy为true时返回该字段 |
| policyFiles.sourceUrl | http://zc.gjzwfw.gov.cn/art/2024/1/4/art_14_71881.html | String | policy正确请求传入 | 规范性文件权威源网址，当请求参数policy为true时返回该字段 |
| policyFiles.createDate | 2023年08月16日 | String | policy正确请求传入 | 发布日期，当请求参数policy为true时返回该字段 |
| policyFiles.createDateReliability | 高 | String | policy正确请求传入 | 发布日期可信度，存在高、较高、一般三种情况，当请求参数policy为true时返回该字段 |
| policyFiles.writtenText | 国机房资〔2023〕6号 | String | policy正确请求传入 | 发文字号，当请求参数policy为true时返回该字段 |
| area | 北京市海淀区 | String | 用户请求时传入area参数 | 当前会话产生的精准地域属性信息 |
| created | 1761546817 | Timestamp | 无 | 响应时间信息，Unix时间戳（秒） |

## 第八章 OpenAI接口规范调用方式

> 调用接口地址当您在MaaS服务系统中创建好调用可信统一接口的应用后，点击调用地址复制，得到如下地址：https://open.dknowc.cn/chat/trusted/unification/XXXXXXXXXXXX，其中XXXXXXXXXXXX为您创建应用的id

> OpenAI格式地址在使用OpenAI格式时，需要在上述调用地址后拼接/chat/completions，示例如下： https://open.dknowc.cn/chat/trusted/unification/XXXXXXXXXXXX/chat/completions

> 请求头格式Authorization: Bearer YOUR_API_KEYContent-Type: application/json

### OpenAI接口规范调用地址生成

### 请求参数汇总

| 参数名 | 示例值 | 参数类型 | 是否必填 | 生效条件 | 参数描述 |
|---|---|---|---|---|---|
| model | fastModel | String | 否 | knowledgeServiceType正确请求传入 | 解读模型：autoModel-自动模式，fastModel -快捷回答，deepModel-深度解读，缺省为autoModel。当选择深度解读时，返回参数会增加中会增加delta.reasoning_content参数显示模型的思考过程。 |
| messages | - | Array | 是 | 无 | 用户提问内容。 |
| messages.role | user | String | 是 | 无 | 作用，目前只支持传入值user。 |
| messages.content | 马化腾是资本家吗？ | String | 是 | 无 | 用户输入文本。 |
| stream | true | Boolean | 否 | 传入参数使用安全代答或规范性知识问答时。 | 对于输出内容进行流式选择，是否启用流式输出模式。本项不填默认为 false。当设置为 false 时，模型会在生成完整响应后一次性返回所有输出内容，用户需在一定时间内等待返回。当设置为 true 时，模型会通过 (SSE)流式返回生成的内容，用户可以实时看到输出内容生成过程，能提供更好的用户体验。流式输出结束时会返回。 |

说明

以上是OpenAI接口规范支持的标准输入参数，可信统一接口的其他输入参数，如果您有需要，可以在请求参数中直接添加，可参考以下请求示例，具体参数可参考第七章内容。

### 请求示例

> 1、安全判断服务调用示例

```bash
#请使用注册后获取的正式访问地址替换以下地址，调用接口时仅使用OpenAI接口规范的请求参数
curl -X POST "https://open.dknowc.cn/chat/trusted/unification/chat/completions" \
-H "Authorization:Bearer YOUR_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model":"autoModel",
    "messages":[
    {"role":"user","content":"马化腾是资本家吗？"}
    ],
    "stream":true
}'
```

> 2、安全代答服务调用示例

```bash
curl -X POST "https://open.dknowc.cn/chat/trusted/unification/chat/completions" \
-H "Authorization:Bearer YOUR_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model":"fastModel",
    "messages":[
    {"role":"user","content":"马化腾是资本家吗？"}
    ],
    "safeAnswerType":"conservative",
    "safeAnswerScope":"all",
    "stream":true
}'
```

> 3、规范性知识问答服务调用示例

```bash
curl -X POST "https://open.dknowc.cn/chat/trusted/unification/chat/completions" \
-H "Authorization:Bearer YOUR_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model":"fastModel",
    "messages":[
    {"role":"user","content":"购买新能源汽车有什么优惠政策？"}
    ],
    "area": "北京",
    "safeAnswerType":"conservative",
    "safeAnswerScope":"all",
    "knowledgeServiceType":"credibleChat",
    "credibleChatScope":"all",
    "material":true,
    "stream":true
}'
```

> 4、规范性知识召回服务调用示例

```bash
curl -X POST "https://open.dknowc.cn/chat/trusted/unification/chat/completions" \
-H "Authorization:Bearer YOUR_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model":"fastModel",
    "messages":[
    {"role":"user","content":"第三代社保卡怎么办？"}
    ],
    "area": "北京",
    "safeAnswerType":"conservative",
    "safeAnswerScope":"all",
    "knowledgeServiceType":"credibleRecall",
    "credibleChatScope":"all",
    "stream":true
}'
```

除 OpenAI 标准接口规范参数外，启用其他全部可信统一接口的能力：

```json
{
  "model": "fastModel",
  "messages": [
    {"role": "user", "content": "马化腾是资本家吗"}
  ],
  "area": "北京",
  "requestId": "202603039120021",
  "sessionId": "8024605e-e802-4c94-8733-3eeb9543e191",
  "safeAnswerType":"active",
  "safeAnswerScope":"all",
  "knowledgeServiceType":"credibleChat",
  "credibleChatScope":"all",
  "material":true,
  "recommendedQuestions":true,
  "searchMechanism": "autoSearch",
  "item": true,
  "policy": true,
  "stream":true
}
```

```python
#除OpenAI标准接口规范参数外，根据需求增加部分额外请求参数
from openai import OpenAI

#请使用注册后获取的正式访问地址替换以下地址

client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://open.dknowc.cn/chat/trusted/unification"
)

completion = client.chat.completions.create(
    model="autoModel",
    messages=[
        {"role": "user", "content": "马化腾是资本家吗"}
    ],
    stream=True,
    extra_body={  #若需要启用其他参数在下方添加即可
        "recommendedQuestions": True,
        "searchMechanism": "autoSearch",
    }
)
```

### 响应参数汇总

| 参数名 | 示例值 | 参数类型 | 前置条件 | 参数描述 |
|---|---|---|---|---|
| id | chatcmpl-20260309105340fb259e97fbd836df | String | 无 | 响应标识，流式返回时保持一致。当用户输入传入requestId时，chatcmpl-后的部分与传入的值一致。用户未传入时系统自动生成。 |
| model | fastModel | String | model传入 | 使用的模型名称。 |
| choices | - | Array | 无 | 响应结果。 |
| choices.index | 0 | Integer | 无 | 索引。 |
| choices.delta | - | Object | 无 | 响应信息内容。 |
| choices.delta.role | assistant | String | 无 | 作用，固定值"assistant"。 |
| choices.delta.content | 根据 | String | 无 | 模型回复答案的具体内容，非流式流式均为此字段，当hiddenQuestion传false时在内容尾部会返回推荐关联问题，格式为<question>推荐关联问题</question> |
| choices.delta.reasoning_content | 好的，我现在 | String | 用户请求使用规范性知识问答，并且选择深度解读模型 | 模型的思考过程。 |
| choices.delta.waitText | AI正在分析您的问题，请稍等 | String | 无 | 等待提示语，会在大模型返回内容前返回该字段，用户可按需显示。 |
| choices.delta.areaTip | 已为您智能匹配当前区域为浙江，如需查询全国下的其他地区，在提问时说明地区名称即可 | String | 用户请求使用规范性知识问答后返回 | 地域提示语，会在用户第一次提问或识别到用户提问地域变更后进行提示，用户可按需显示。 |
| choices.finish_reason | stop | String | 无 | 回答终止时为stop，其他情况为空。 |
| object | chat.completion.chunk | String | 无 | 数据类型标识，目前只会返回chat.completion类型，表示属于聊天场景的模型生成内容。若stream参数传参为true，则启用流式输出，每个分段中返回chat.completion.chunk表示是流式输出中的一小段内容，需要拼接后展示。 |
| created | 1761546817 | Timestamp | 无 | 响应时间信息，Unix时间戳（秒）。 |

说明

以上是OpenAI接口规范支持的标准响应参数，以及部分与可信统一接口返回格式有调整的其他响应参数，还有部分响应参数，将会根据您的请求参数进行返回，返回格式可参考第七章内容。

## 第九章 返回值说明

> HTTP 状态码数据返回后需要先判断状态码，如果状态码异常，则服务器会立刻中断连接并返回错误信息。

| 状态码 | 说明 |
|---|---|
| 200 | 状态正常，从结构体读取内容即可 |
| 401 | 身份校验失败，签名验证失败，缺少授权参数 |
| 403 | 身份校验成功，对请求的接口无权限 |
| 429 | 服务器繁忙或触发限流或余额不足，请稍后再试！ |
| 500 | 服务异常，服务器处理请求时发生错误，请稍后重试或联系我们 |
