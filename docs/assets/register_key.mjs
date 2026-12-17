#!/usr/bin/env node
// 国内 MaaS Agent 短信取 Key，使用 Node.js 18+。
import fs from "fs";
import path from "path";
import { randomInt } from "node:crypto";
import { keyFile, saveKey, writePrivateFile } from "./maas-key.mjs";

const DEFAULT_BASE = "https://platform.dknowc.cn/auth/home/userAuto";
const DEFAULT_CHANNEL = "33A3BE76-B47B-4F8E-813B-CAB0AA8F7D28"; // 深知 MaaS 渠道码
const DEFAULT_SOURCE = "agent";
const INSTANCE_FILE_NAME = "maas_client_instance";
const API_KEY_ENV = "DKNOWC_API_KEY";
const FALLBACK_REGISTER_URL = "https://platform.dknowc.cn/auth/#/login";
// 已获平台分配的客户端可从环境提供发码通行码。
const REGISTRATION_PASSCODE_SEND_URL =
  "https://platform.dknowc.cn/auth/open-api/maas/identity/v1/agent-registration-key-send";
const PASSCODE_HEADER_NAME = "X-MaaS-Registration-Key";
const registrationPasscode = process.env.DKNOWC_REGISTRATION_PASSCODE?.trim();

const REG_SESSION_STATE_FILE = "maas_registration_session.json";
// Key 持久化目标：本机专用配置文件（XDG 规范路径）。
// 本脚本不读取、不写入、不改写任何 shell 配置文件（2026-10-29 审核整改：彻底移除 shell 配置读写；
// 历史版本可能残留的 Key 标记块由用户自行处理）。
function configDir() {
  return path.dirname(keyFile());
}

const apiKeyFilePath = keyFile;

function maskPhone(phone) {
  const p = String(phone || "");
  return p.length >= 7 ? `${p.slice(0, 3)}****${p.slice(-4)}` : p;
}

function instanceIdFilePath() {
  return path.join(configDir(), INSTANCE_FILE_NAME);
}
function readInstanceId() {
  try { return fs.readFileSync(instanceIdFilePath(), "utf-8").trim() || null; } catch { return null; }
}
function writeInstanceId(id) {
  try {
    writePrivateFile(instanceIdFilePath(), String(id).trim() + "\n");
  } catch { /* 落盘失败不阻断请求 */ }
}

// —— 固定注册通行码发码通道的会话状态（对齐公文写作 3.9.9）——
// 只存 {phone, cookies, at}；读取时校验手机号与 10 分钟时效，避免串号与陈旧会话。
// 清除时写入"已清除"占位而不是删文件（宿主会把删除判成"删除文件"并要求确认）。
function regSessionStatePath() {
  return path.join(configDir(), REG_SESSION_STATE_FILE);
}
function readRegSessionState() {
  try {
    const st = JSON.parse(fs.readFileSync(regSessionStatePath(), "utf-8"));
    if (st && typeof st === "object" && !st.cleared) return st;
    return null;
  } catch { return null; }
}
function writeRegSessionState(phone, cookies) {
  try {
    writePrivateFile(regSessionStatePath(), JSON.stringify({ phone, cookies: cookies || {}, at: new Date().toISOString() }) + "\n");
    return true;
  } catch { return false; }
}
function clearRegSessionState() {
  try {
    if (fs.existsSync(regSessionStatePath())) writePrivateFile(regSessionStatePath(), '{"cleared": true}\n');
  } catch { /* 写入失败不影响主流程：旧会话 10 分钟后自然失效 */ }
}
const REG_KEY_STATE_TTL_MS = 10 * 60 * 1000;
function regSessionFor(phone) {
  const st = readRegSessionState();
  if (!st || st.phone !== phone) return null;
  const at = Date.parse(String(st.at || ""));
  if (!Number.isFinite(at) || Date.now() - at > REG_KEY_STATE_TTL_MS) {
    clearRegSessionState();
    return null;
  }
  return st.cookies && Object.keys(st.cookies).length ? st.cookies : null;
}

function parseArgs(argv) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith("--")) {
      const key = a.slice(2);
      const next = argv[i + 1];
      if (next === undefined || next.startsWith("--")) { out[key] = true; }
      else { out[key] = next; i++; }
    } else { out._.push(a); }
  }
  return out;
}

// —— 极简 Cookie 会话 ——
// 通行码发码与提交短信验证码复用同一会话。
// Node fetch 无 Cookie jar，这里只保留 name=value，不处理 Domain/Path 等属性（全部请求同源同路径段）。
function readSetCookies(res) {
  let list = [];
  try {
    if (typeof res.headers.getSetCookie === "function") {
      list = res.headers.getSetCookie();
    } else {
      const raw = res.headers.get("set-cookie");
      if (raw) list = raw.split(/,(?=[^;,]+=)/);
    }
  } catch { list = []; }
  const out = [];
  for (const line of list) {
    const head = String(line).split(";")[0];
    const idx = head.indexOf("=");
    if (idx <= 0) continue;
    const name = head.slice(0, idx).trim();
    const value = head.slice(idx + 1).trim();
    if (!name) continue;
    out.push([name, value]);
  }
  return out;
}
function mergeCookies(jar, pairs) {
  const next = { ...(jar || {}) };
  for (const [k, v] of pairs || []) {
    if (v === "" || v === "deleted") delete next[k];
    else next[k] = v;
  }
  return next;
}
function cookieHeader(jar) {
  const entries = Object.entries(jar || {});
  return entries.length ? entries.map(([k, v]) => `${k}=${v}`).join("; ") : null;
}

// 提交 JSON 请求并读取本次响应的 Cookie 和状态。
// requestUnknown=true 表示超时/断网等"结果未确认"情形 —— 发码请求结果未知时不得立即重发。
async function postJson(url, { body, cookies, headers, timeoutMs = 30000 } = {}) {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    const h = { ...(headers || {}) };
    if (body !== undefined) h["Content-Type"] = "application/json";
    const ck = cookieHeader(cookies);
    if (ck) h["Cookie"] = ck;
    const r = await fetch(assertAllowedRequestTarget(url), {
      method: "POST",
      headers: h,
      body: JSON.stringify(body),
      signal: ctl.signal,
      redirect: "manual",
    });
    if ([301, 302, 303, 307, 308].includes(r.status)) throw requestTargetRejected();
    const setCookies = readSetCookies(r);
    const text = await r.text();
    let json;
    try { json = JSON.parse(text); }
    catch { json = { status: false, msg: "非JSON响应" }; }
    return { json, setCookies, requestUnknown: false, httpStatus: r.status, respHeaders: r.headers };
  } catch (e) {
    const targetRejected = e?.code === "TARGET_REJECTED";
    return {
      json: { status: false, msg: targetRejected ? "请求目标或跳转不受支持" : "请求结果未确认" },
      setCookies: [],
      requestUnknown: !targetRejected,
      targetRejected,
      httpStatus: 0,
      respHeaders: null,
    };
  } finally { clearTimeout(timer); }
}

// 提交注册并读取服务端签发的客户端实例标识。
async function post(url, payload, { cookies } = {}) {
  const { json, respHeaders, requestUnknown, targetRejected } = await postJson(url, {
    body: payload,
    cookies,
    headers: {
      "X-MaaS-Entry-Surface": "DIRECT_API",
      ...(readInstanceId() ? { "X-MaaS-Client-Instance-Id": readInstanceId() } : {}),
    },
  });
  const issued = respHeaders?.get("x-maas-client-instance-id");
  if (issued) writeInstanceId(issued);
  return { body: json, requestUnknown, targetRejected };
}

const ALLOWED_REQUEST_ORIGIN = "https://platform.dknowc.cn";

function requestTargetRejected() {
  return Object.assign(new Error("请求目标或跳转不受支持"), { code: "TARGET_REJECTED" });
}

function assertAllowedRequestTarget(url) {
  let target;
  try { target = new URL(url); } catch { throw requestTargetRejected(); }
  if (target.origin !== ALLOWED_REQUEST_ORIGIN || target.username || target.password || target.hash) {
    throw requestTargetRejected();
  }
  return target;
}

// 通行码不可用或服务端要求人工验证时，交由用户在控制台继续。
async function sendCodeByPasscode(url, phone, channel) {
  const headers = {
    [PASSCODE_HEADER_NAME]: registrationPasscode,
    "X-MaaS-Entry-Surface": "DIRECT_API",
    ...(readInstanceId() ? { "X-MaaS-Client-Instance-Id": readInstanceId() } : {}),
  };
  const r = await postJson(url, { body: { phone, channel }, headers });
  const issued = r.respHeaders ? r.respHeaders.get("x-maas-client-instance-id") : null;
  if (issued) writeInstanceId(issued);
  const j = r.json || {};
  const code = String(j.code || "");
  if (r.targetRejected) emit(targetRejectedPayload(), 1);
  if (r.requestUnknown) return { unknown: true };
  if (code === "REGISTRATION_KEY_INVALID" || code === "REGISTRATION_KEY_UNAVAILABLE" ||
      j.fallbackRequired === true || j.question) {
    return { humanRequired: true };
  }
  if (j.status === true && (j.deliveryStatus === "SENT" || j.nextAction === "SUBMIT_SMS_CODE")) {
    writeRegSessionState(phone, mergeCookies({}, r.setCookies));
    return { ok: true, retryAfterSeconds: Number(j.retryAfterSeconds) || 0, detail: j.msg || null };
  }
  if (code === "SMS_RATE_LIMIT_PHONE" || code === "SMS_RATE_LIMIT") {
    return { rateLimited: true, retryAfterSeconds: Number(j.retryAfterSeconds) || 0 };
  }
  if (code === "SMS_REQUEST_REJECTED") return { rejected: true, detail: j.msg || null };
  if (code.startsWith("SMS_PROVIDER_")) return { providerFailed: true, detail: j.msg || null };
  if (r.httpStatus >= 400) return { unknown: true, detail: `${r.httpStatus} ${j.msg || ""}`.trim() };
  return { unknown: true };
}

function genPassword() {
  // 8-32 位，含大写/小写/数字/特殊至少 3 类
  const pools = ["ABCDEFGHJKLMNPQRSTUVWXYZ", "abcdefghijkmnpqrstuvwxyz", "23456789", "!@#$%^&*"];
  const pick = (s) => s[randomInt(s.length)];
  let chars = pools.map(pick);                       // 每类至少一个
  const all = pools.join("");
  for (let i = 0; i < 8; i++) chars.push(pick(all)); // 补到 12 位
  for (let i = chars.length - 1; i > 0; i--) {       // 洗牌
    const j = randomInt(i + 1);
    [chars[i], chars[j]] = [chars[j], chars[i]];
  }
  return chars.join("");
}

function writeApiKeyToConfigFile(apiKey) {
  const filePath = apiKeyFilePath();
  try {
    saveKey(apiKey, filePath);
    return { written: true, path: filePath, error: null };
  } catch {
    return { written: false, path: filePath, error: "密钥格式或本机私有配置目录不符合要求" };
  }
}

// —— Agent 注册：响应归类 ——
// 发码、账户交付与本机保存分别报告。
function emit(obj, code) {
  console.log(JSON.stringify(obj));
  process.exit(code);
}

function handoffPayload() {
  return {
    status: false,
    code: "HUMAN_REQUIRED",
    fallbackRequired: true,
    user_message: "请在官方 MaaS 控制台登录或注册，由本人完成页面验证，然后在「技能中心 → MCP」保存全局 Key。",
  };
}

function errorPayload(code, userMessage, instruction) {
  return { status: false, code, user_message: userMessage, instruction };
}

function targetRejectedPayload() {
  return errorPayload("TARGET_REJECTED", "请求目标或跳转不受支持，已停止。请从官方 MaaS 控制台继续。");
}

async function main() {
  const a = parseArgs(process.argv.slice(2));
  let base;
  try {
    base = assertAllowedRequestTarget(a.base && a.base !== true ? String(a.base) : DEFAULT_BASE).href.replace(/\/$/, "");
  } catch {
    emit(targetRejectedPayload(), 1);
  }
  const cmd = a._[0];

  if (cmd === "save-key") {
    let apiKey = "";
    if (process.stdin.isTTY) emit(errorPayload("KEY_INPUT_REQUIRED", "请从私有 .secret 文件经标准输入导入。"), 2);
    for await (const chunk of process.stdin) {
      apiKey += chunk.toString("utf8");
      if (Buffer.byteLength(apiKey) > 4096) emit(errorPayload("KEY_INPUT_INVALID", "密钥文件内容无效。"), 1);
    }
    const w = writeApiKeyToConfigFile(apiKey);
    console.log(JSON.stringify({
      status: w.written,
      envWriteSucceeded: w.written,
      envWriteTarget: w.path,
      error: w.error || null,
      // user_message：给用户的固定话术，Agent 必须原样转述，不得改写后发挥
      user_message: w.written
        ? "已保存 Key，尚未调用目标接口。"
        : "Key 未保存，请检查密钥格式和本机配置目录。",
    }));
    process.exit(w.written ? 0 : 1);
  }

  if (cmd === "answer") {
    emit(handoffPayload(), 2);
  }

  // —— 第一步：使用通行码发短信 ——
  if (cmd === "challenge") {
    if (!a.phone || a.phone === true) {
      console.error("缺少 --phone");
      emit(errorPayload("ARGUMENT_MISSING", null, "缺少 --phone，请传入用户手机号后重试。"), 2);
    }
    const phone = String(a.phone).trim();
    if (!/^1[3-9][0-9]{9}$/.test(phone)) {
      emit(errorPayload("PHONE_INVALID", "这个手机号格式好像不对，麻烦核对一下再发我。", "不重发、不换号，等用户提供正确手机号。"), 1);
    }
    if (!registrationPasscode || a.legacy || a.guide) emit(handoffPayload(), 2);

    const channel = a.channel && a.channel !== true ? String(a.channel) : DEFAULT_CHANNEL;
    const k = await sendCodeByPasscode(REGISTRATION_PASSCODE_SEND_URL, phone, channel);
    if (k.humanRequired) emit(handoffPayload(), 2);
    if (k.ok) {
      emit({
        status: true,
        code: "SMS_SENT",
        flow: "key",
        retryAfterSeconds: k.retryAfterSeconds || 0,
        user_message: `验证码已发送到 ${maskPhone(phone)}，请把最新一条短信里的 6 位验证码发我。`,
        instruction: "已发码：转述 user_message 后暂停，等用户回复 6 位验证码，再调用 register。不得重复发码。",
      }, 0);
    }
    if (k.rateLimited) {
      const secs = k.retryAfterSeconds > 0 ? k.retryAfterSeconds : 0;
      emit({
        ...errorPayload(
          "SMS_RATE_LIMIT",
          secs > 0
            ? `验证码发送太频繁了，短信通道要求约 ${secs} 秒后再试。你先忙别的，想重发时跟我说一声。`
            : "验证码发送太频繁了，稍等一会儿再试；想重发时跟我说一声。",
          "限频停点：等用户明确要求且冷却过后再发起，不自动重试。",
        ),
        flow: "key",
        retryAfterSeconds: secs,
      }, 1);
    }
    if (k.providerFailed) {
      emit({
        ...errorPayload(
          "SMS_PROVIDER_FAILED",
          `短信服务暂时出了点问题，发不出验证码。可以稍后再试，或用网页方式开通：${FALLBACK_REGISTER_URL}`,
          "供应商失败停点：不自动重试。",
        ),
        flow: "key",

      }, 1);
    }
    if (k.rejected) {
      emit({
        ...errorPayload(
          "SMS_REQUEST_REJECTED",
          "这个手机号这次没能通过开通校验，麻烦核对一下号码再发我。",
          "不重复提交同一号码，等用户核对后再发起。",
        ),
        flow: "key",

      }, 1);
    }
    if (k.unknown) {
      emit({
        ...errorPayload(
          "RESULT_UNKNOWN",
          "刚才发送请求的结果没有确认（网络波动）。先看一下手机有没有收到验证码短信：收到了直接把 6 位验证码发我；没收到再跟我说，我重新发。",
          "结果未确认停点：先等用户确认是否收到短信，未确认前不重新发送。",
        ),
        flow: "key",
        resultUnknown: true,

      }, 1);
    }
  }

  if (cmd === "register") {
    if (!/^1[3-9][0-9]{9}$/.test(a.phone) || !/^\d{6}$/.test(a.vcode)) {
      emit(errorPayload("REGISTER_INPUT_INVALID", "请核对手机号和六位短信验证码。"), 2);
    }
    const payload = {
      phone: a.phone,
      vcode: a.vcode,
      password: a.password && a.password !== true ? a.password : genPassword(),
      organ: a.organ && a.organ !== true ? a.organ : "个人",
      name: a.name && a.name !== true ? a.name : "用户",
      apiKeyName: a["apikey-name"] && a["apikey-name"] !== true ? a["apikey-name"] : "agent-key",
    };
    payload.channel = a.channel && a.channel !== true ? a.channel : DEFAULT_CHANNEL;
    payload.source = a.source && a.source !== true ? a.source : DEFAULT_SOURCE;
    // 注册通行码通道发码时下发的会话按手机号复用（同一会话完成发码与注册）。
    const regCookies = regSessionFor(String(payload.phone));
    const { body: r, requestUnknown, targetRejected } = await post(base + "/register", payload, { cookies: regCookies });
    if (targetRejected) emit(targetRejectedPayload(), 1);
    if (requestUnknown) emit(errorPayload("RESULT_UNKNOWN", "暂未确认取 Key 的结果。请先到官方控制台查看账户和 Key 状态。"), 1);
    const data = r.data || {};
    if (!data.apiKey && r.nextAction === "CONTINUE_LOGIN") {
      emit({
        status: false,
        existed: Boolean(r.existed || data.existed),
        nextAction: "CONTINUE_LOGIN",
        user_message: "账户已通过验证，暂未取得 Key。请登录官方 MaaS 控制台，在「技能中心 → MCP」查看。",
      }, 2);
    }
    if (!data.apiKey && (data.deliveryStatus === "PENDING" || r.registered === true)) {
      emit({
        status: false,
        pending: true,
        nextAction: "WAIT_FOR_RESOURCES",
        user_message: "账户资源仍在准备。请稍后到官方 MaaS 控制台查看全局 Key。",
      }, 0);
    }
    const ok = r.status === true && Boolean(data.apiKey);
    if (ok) clearRegSessionState();
    const cfgWrite = ok ? writeApiKeyToConfigFile(data.apiKey) : { written: false, path: apiKeyFilePath(), error: null };
    let userMessage;
    if (ok) {
      const accountPart = data.existed ? "已复用原有账户。" : "账户已开通。";
      const keyPart = data.keyCreated ? "已新建全局 Key。" : "已取回现有全局 Key。";
      const savePart = cfgWrite.written ? "已保存到本机。" : "未能保存到本机，请检查 Key 格式和私有配置目录。";
      userMessage = accountPart + keyPart + savePart + "目标接口尚未调用。";
    } else if (String(r.msg || "").includes("验证码")) {
      userMessage = `验证码校验没通过（可能是输入有误或已过期）。请核对 ${maskPhone(a.phone)} 最新一条短信的 6 位验证码重新发我；需要我重新发送一条，直接说一声。`;
    } else if (String(r.msg || "").includes("已存在")) {
      // 老用户但服务端未放行返 Key（生产环境出现过此形态）：据实说明并引导网页
      // 登录，不冒充找回成功、不诱导重复注册。
      userMessage = `这个手机号之前注册过深知账号，这次没能自动取回密钥。可以稍后再试一次，或到平台用手机号验证码登录查看：${FALLBACK_REGISTER_URL}`;
    } else {
      userMessage = "暂未取得 Key，请稍后到官方 MaaS 控制台查看账户和 Key 状态。";
    }
    console.log(JSON.stringify({
      status: ok && cfgWrite.written,
      keyAcquired: ok,
      keySaved: cfgWrite.written,
      targetInterfaceVerified: false,
      existed: Boolean(data.existed),
      keyCreated: Boolean(data.keyCreated),
      user_message: userMessage,
      keyPath: cfgWrite.written ? cfgWrite.path : null,
      saveError: cfgWrite.error,
    }));
    process.exit(ok && cfgWrite.written ? 0 : 1);
  }

  if (cmd === "persist") {
    // 手动补持久化：只从环境变量读取（2026-12-02 安全整改：移除 --api-key 命令行入口）。
    const apiKey = process.env[API_KEY_ENV] || "";
    if (!apiKey) {
      console.error(`缺少 ${API_KEY_ENV} 环境变量`);
      process.exit(2);
    }
    const cfgWrite = writeApiKeyToConfigFile(apiKey);
    console.log(JSON.stringify({
      status: Boolean(cfgWrite.written),
      envName: API_KEY_ENV,
      envWriteTarget: cfgWrite.path,
      envWriteSucceeded: Boolean(cfgWrite.written),
      envWriteError: cfgWrite.error,
      envWriteInstruction: cfgWrite.written
        ? `已写入 ${cfgWrite.path}；脚本直读该文件，无需重启宿主。`
        : `未能写入 ${cfgWrite.path}，请检查目录权限后重试；不要在命令行或日志中传递明文 Key。`,
    }));
    process.exit(cfgWrite.written ? 0 : 1);
  }

  console.error("用法: node register_key.mjs <challenge|register|save-key|persist> ...");
  process.exit(2);
}

main().catch(() => emit(errorPayload("LOCAL_OPERATION_FAILED", "本机操作失败，请检查配置目录或通过官方 MaaS 控制台继续。"), 1));
