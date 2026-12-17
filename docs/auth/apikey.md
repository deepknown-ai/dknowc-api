# 获取并安全配置账户全局 Key

先检查本机是否已有可用的 MaaS 账户全局 Key。缺少 Key 时，可在用户同意后用短信验证开通账户或获取全局 Key，也可以在 MaaS 控制台下载。接口权限随账户授权生效。

## 复用本机 Key

按顺序读取环境变量 `DKNOWC_API_KEY` 和本机专用配置文件。

- macOS / Linux：`$XDG_CONFIG_HOME/dknowc/api_key`（默认 `~/.config/dknowc/api_key`）
- Windows：`%APPDATA%\dknowc\api_key`

用 [maas-key.mjs](../assets/maas-key.mjs) 的 `node maas-key.mjs check` 检查本机配置。命令只返回配置状态和来源。确认凭据属于当前账户且作用域为 GLOBAL 后复用。

## 用短信获取全局 Key

需要平台已分配注册通行码，以及可运行 Node.js 18+ 并能保存本机配置的环境。将同一来源的 [register_key.mjs](../assets/register_key.mjs) 和 [maas-key.mjs](../assets/maas-key.mjs) 保存到同一私有目录。没有通行码、使用纯网页对话或无法写入本机配置时，使用下文的控制台路径。

1. 用户同意后提交手机号，执行 `node register_key.mjs challenge --phone <手机号>`。
2. 返回 `SMS_SENT` 后，等待用户提供收到的 6 位短信验证码。若返回 `HUMAN_REQUIRED` 或流程出现验证题，暂停脚本，引导用户在下文链接的官方 MaaS 控制台自行完成页面验证，再从控制台下载并导入全局 Key。
3. 收到验证码后执行 `node register_key.mjs register --phone <手机号> --vcode <验证码>`。脚本将取得的全局 Key 写入本机专用私有配置。

短信限频时提示用户等待。发码结果未确认时，先请用户查看手机。重发由用户确认。手机号在对外回复中脱敏，验证码仅用于本次验证。

按脚本结果分别反馈账户是新开通还是复用、Key 是复用还是新建且是否保存成功，以及目标接口是否已验证。

- `keySaved: true` 表示 Key 已保存在本机。目标接口要实际调用并按接口文档确认结果。
- `CONTINUE_LOGIN` 表示账户已通过验证，暂未取得 Key。请在控制台的「技能中心 → MCP」查看。
- `WAIT_FOR_RESOURCES` 表示账户资源仍在准备。请稍后到控制台查看。

## 从控制台下载并导入

1. 在 [MaaS 控制台](https://platform.dknowc.cn/auth/#/login) 登录或注册，进入「技能中心 → MCP」，点击「保存全局 Key 到本机」。
2. 下载同源的 [maas-key.mjs](../assets/maas-key.mjs)，从标准输入导入下载的 `.secret` 文件。
   - POSIX：`node maas-key.mjs save-key < /绝对私有路径/dknowc-api-key.secret`
   - PowerShell：`Get-Content -LiteralPath 'C:\绝对私有路径\dknowc-api-key.secret' -Raw | node maas-key.mjs save-key`
3. 运行 `node maas-key.mjs check`，确认配置后删除这次下载的 `.secret` 文件。

完整 Key 只保存在本机专用私有配置中。请避免将完整 Key 写入聊天、命令参数、源码、日志或共享目录。

## 按目标接口验证

在用户要求实际调用目标接口时，按该接口文档判断业务结果。若需额外发起付费试调，先说明积分费用并取得用户确认。

| 返回 | 处理 |
|---|---|
| `401` | 先检查请求头和实际使用的 Key。若环境变量优先命中旧 Key，应更新对应来源，再判断是否需要重新获取。 |
| `403` | 先查账户对目标接口的授权，以及接口需要的 APP 状态。 |
| `402` | 提示账户余额不足。 |
