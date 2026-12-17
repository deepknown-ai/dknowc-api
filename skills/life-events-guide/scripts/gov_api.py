#!/usr/bin/env python3
"""政务事项 MaaS 接口封装（人生大事办事指南）。

统一处理：API Key 解析（api_key.py）、来源声明头（attribution.py）、
open.dknowc.cn 网关、业务信封校验（ret=1 且 code=200 才算成功）、
结果落盘 run 目录（不写回 Skill 安装目录）。

子命令：
  query            事项属性搜索（标题/地域/层级/性质/单位/服务对象组合检索）
  metadata         事项主信息（按 ref）
  sections         栏目清单（按 ref，探测有哪些栏目及是否有正文）
  detail           事项详情（按 ref，可只取指定栏目）
  summary          预置摘要与附件（按 ref）
  related-policies 政务事项查询关联政策（按事项名称或真实 itemId）

命令约定（与 SKILL.md 一致）：
  - macOS/Linux 用 python3，Windows 用 python（python3 是商店占位别名）。
  - 成功判据 = 退出码 0 且输出含 [GATE-PASS]；零输出不算成功。
  - 输出为 JSON（stdout 摘要 + run 目录完整结果文件）；任何失败不盲目重试。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

from api_key import resolve_api_key  # noqa: E402
from attribution import build_attribution_header, ATTRIBUTION_HEADER  # noqa: E402

BASE_URL = "https://open.dknowc.cn"
AFFAIRS = "/open-api/maas/gov-affairs/v1/affairs"
PORTAL_RELATED = "/open-api/maas/portal/v1/knowledge/govaffairs/related/policies"

try:
    import requests
except ImportError:
    print(json.dumps({"ret": -1, "error": "missing_dependency", "message": "缺少 requests 库，请先 pip install requests"}, ensure_ascii=False))
    sys.exit(3)


def _headers() -> dict:
    key, source = resolve_api_key()
    if not key:
        print(json.dumps({
            "ret": -1, "error": "api_key_missing",
            "message": "未找到 DKNOWC_API_KEY（环境变量或 ~/.config/dknowc/api_key 均无有效 Key），请先运行注册流程（scripts/register.mjs）。",
        }, ensure_ascii=False))
        sys.exit(2)
    headers = {"api-key": key, "Content-Type": "application/json"}
    attr = build_attribution_header()
    if attr:
        headers[ATTRIBUTION_HEADER] = attr
    return headers


def _post(path: str, body: dict, timeout: int = 30) -> dict:
    resp = requests.post(BASE_URL + path, headers=_headers(), json=body, timeout=timeout)
    if resp.status_code == 401:
        return {"ret": -1, "error": "auth_failed", "message": "鉴权失败（401）：请检查 API Key 是否有效。"}
    if resp.status_code == 403:
        return {"ret": -1, "error": "no_permission", "message": "无权限（403）：请确认使用账户级 GLOBAL Key。"}
    if resp.status_code == 429:
        return {"ret": -1, "error": "busy_or_quota", "message": "服务繁忙/限流/余额不足（429）：勿重试；请实名认证领积分或稍后再试。"}
    try:
        data = resp.json()
    except ValueError:
        return {"ret": -1, "error": "bad_response", "message": f"响应不是 JSON（HTTP {resp.status_code}）。"}
    return data


def _ok(payload: dict) -> bool:
    return payload.get("ret") == 1 and payload.get("code") == 200


def _save(run_dir: Path, name: str, payload: dict) -> Path:
    run_dir.mkdir(parents=True, exist_ok=True)
    out = run_dir / name
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def _finish(payload: dict, run_dir: Path, name: str, summary_keys: list) -> int:
    """统一收口：成功写盘 + 摘要 + [GATE-PASS]；失败只报错退出。"""
    if not _ok(payload):
        print(json.dumps({
            "ret": -1, "error": "business_error",
            "code": payload.get("code"),
            "message": payload.get("message") or "业务失败，详见返回。",
            "raw": payload,
        }, ensure_ascii=False, indent=2))
        return 1
    out_path = _save(run_dir, name, payload)
    content = payload.get("content")
    summary = {"ret": 1, "code": 200, "requestId": payload.get("requestId"), "saved": str(out_path)}
    for k in summary_keys:
        summary[k] = _summarize(content, k)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"[GATE-PASS] gov_api: {name} 已落盘 {out_path}")
    return 0


def _summarize(content, key):
    if isinstance(content, dict):
        v = content.get(key)
        if isinstance(v, list):
            return {"count": len(v), "items": v[:50]}
        return v
    return None


def cmd_query(a) -> int:
    filters = {}
    if a.title:
        filters["title"] = a.title
    if a.region:
        filters["regions"] = {"values": [a.region], "includeAllChildRegions": not a.no_child_regions}
    if a.level:
        filters["levels"] = [a.level]
    if a.prop:
        filters["itemProps"] = [a.prop]
    if a.unit:
        filters["units"] = [a.unit]
    if a.audience:
        filters["itemCategories"] = [a.audience]
    if not filters:
        print(json.dumps({"ret": -1, "message": "至少提供一个筛选条件（--title/--region/--level/--prop/--unit/--audience）"}, ensure_ascii=False))
        return 1
    payload = _post(AFFAIRS + "/query", {"filters": filters, "page": a.page, "pageSize": a.size})
    return _finish(payload, a.run, a.out or "candidates.json", ["total", "recommendationItems"])


def _ref_body(a) -> dict:
    return {"ref": a.ref}


def cmd_ref(a, path: str, out: str, timeout: int = 30) -> int:
    payload = _post(AFFAIRS + path, _ref_body(a) if not getattr(a, "section", None) else {"ref": a.ref, "section": a.section}, timeout)
    if _ok(payload) and payload.get("content") is None:
        print(json.dumps({"ret": -1, "error": "item_not_found", "message": "ref 通过校验但查无此事项，请回 query 重新获取 articleId。"}, ensure_ascii=False))
        return 1
    return _finish(payload, a.run, a.out or out, ["sections", "title", "itemName"])


def cmd_related(a) -> int:
    if bool(a.item_id) == bool(a.title):
        print(json.dumps({"ret": -1, "message": "必须且只能提供 --item-id 或 --title 之一。"}, ensure_ascii=False))
        return 1
    if a.item_id:
        body = {"itemId": a.item_id}
    else:
        body = {"filters": {"title": a.title}}
        if a.region:
            body["filters"]["regions"] = {"values": [a.region]}
    payload = _post(PORTAL_RELATED, body, timeout=45)
    return _finish(payload, a.run, a.out or "policies.json", ["policies", "recommendationItems"])


def main() -> int:
    parser = argparse.ArgumentParser(description="政务事项 MaaS 接口封装")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("query", help="事项属性搜索")
    p.add_argument("--run", required=True, help="本次运行目录（Skill 安装目录之外）")
    p.add_argument("--title", help="事项标题关键词（完整或部分匹配）")
    p.add_argument("--region", help="地域名称，如 北京市")
    p.add_argument("--no-child-regions", action="store_true", help="不含下级地域（默认包含）")
    p.add_argument("--level", help="行使层级：区县级/市级/省级")
    p.add_argument("--prop", help="事项性质，如 行政许可")
    p.add_argument("--unit", help="实施单位名称（部分匹配）")
    p.add_argument("--audience", help="服务对象分类，如 企业/自然人")
    p.add_argument("--page", type=int, default=1)
    p.add_argument("--size", type=int, default=20, help="1~100，默认 20")
    p.add_argument("--out", help="结果文件名（默认 candidates.json）")
    p.set_defaults(func=cmd_query)

    for name, help_text, out_name in (
        ("metadata", "事项主信息（按 ref）", "metadata.json"),
        ("sections", "栏目清单（按 ref）", "sections.json"),
        ("summary", "预置摘要与附件（按 ref）", "summary.json"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("--run", required=True)
        p.add_argument("--ref", required=True, help="事项 articleId（query 结果原样透传）")
        p.add_argument("--out", help=f"结果文件名（默认 {out_name}）")
        p.set_defaults(func=lambda a, n=name, o=out_name: cmd_ref(a, {"metadata": "/metadata", "sections": "/sections", "summary": "/summary"}[n], o))

    p = sub.add_parser("detail", help="事项详情（按 ref，可指定栏目）")
    p.add_argument("--run", required=True)
    p.add_argument("--ref", required=True)
    p.add_argument("--section", help="栏目英文标识（取自 sections 结果的 columnName，不传为全量）")
    p.add_argument("--out", help="结果文件名（默认 detail.json）")
    p.set_defaults(func=lambda a: cmd_ref(a, "/detail", a.out or "detail.json"))

    p = sub.add_parser("related-policies", help="政务事项查询关联政策")
    p.add_argument("--run", required=True)
    p.add_argument("--item-id", help="事项真实 ID（如拿得到；与 --title 互斥）")
    p.add_argument("--title", help="事项名称（与 --item-id 互斥）")
    p.add_argument("--region", help="地域（名称模式下用于消歧，精确匹配）")
    p.add_argument("--out", help="结果文件名（默认 policies.json）")
    p.set_defaults(func=cmd_related)

    args = parser.parse_args()
    args.run = Path(args.run).resolve()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
