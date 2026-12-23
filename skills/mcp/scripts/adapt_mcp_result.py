#!/usr/bin/env python3
"""dknowc-mcp —— 检索返回 → 下游脚本输入 适配器（v2，2026-10-10 大改版；v1.4.0 增 REST 通道）。

上游两种（2026-10-28 起检索统一走宿主连接器，本脚本保留作历史产物适配）：
  ① 历史 REST 直连脚本落盘件（1.5.5 前形态，随脚本一并移除）：
     {tid, ret, content:{code, data:{检索文章 | searches[].result + common_articles}}}
  ② MCP 工具完整返回（doc_outline 等仍走 MCP 时）：content[] 文本块、
     structuredContent 或完整 JSON-RPC result 包裹。
     （1.5.5 起：检索经连接器调用、完整返回落盘后用 unwrap_mcp_raw.py 解包为信封形态，
      本脚本不再位于主流程；历史 REST/MCP 落盘件仍可适配。）
本脚本只接受**带信封的完整返回**（REST 原始响应或 MCP 协议信封）。历史教训：模型把十几轮检索堆在上下文里、最后凭记忆重写"raw"，材料段落
丢失约三分之一。因此本脚本是落盘纪律的第一道结构化门禁：**无信封 = 拒绝执行**，
倒逼"每调用一次立即原样落盘"（raw 文件），再做转换。REST 通道下脚本即落盘，
原文（含表格 HTML / screenShotPath / 数据源）不经模型转写环节，避免转写丢失。

输出形态（search / deep 模式）：与深知公文写作 mcp_convert.py 相同的
--clean 同构形态（merge_search_results.py 与 render_trace_html.py v2 均按此
消费，10-10 之前的旧版按 data.检索文章 消费导致合并塌缩，已废弃）：

  cleaned: true, channel: "mcp"
  articles[]: { 文章标题, 发布日期, 数据源, 段落[{id,标题,内容}],
                源网址, 原文链接, 发布日期可信度, 快照链接, 文号, 类型 }
  policyFiles[] / search_meta / knowledgeBase / _provenance

字段映射（MCP materials → 清洗形态，键名对齐下游契约）：
  title → 文章标题          source → 数据源        date → 发布日期
  url → 源网址/原文链接      date_confidence → 发布日期可信度
  snapshot/screenShotPath → 快照链接
  segments[{title,content}] → 段落[{id,标题,内容}]（缺失时 paragraph 兜底单段）
  doc_number → 文号；缺失时从标题/段落正则提取（GB 等标准号、发文字号）
  内容中的 HTML 实体顺手反转义（MCP 透传未清洗）

chat 模式保持直通透传（渲染脚本 extract_answer/referenceMaterials 兼容）。

用法：
    python3 scripts/adapt_mcp_result.py trace_reports/raw_<工具>_<序号>.json \
        -o trace_reports/norm_<序号>.json --mode <chat|search|deep> \
        [--area 地域] [--purpose "搜索目的"]

_exit code_：0 正常；2 输入/门禁/内容问题（报错并停止，不产出半成品）。
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SKILL_ROOT = Path(__file__).resolve().parent.parent
TRACE_DIR = SKILL_ROOT / "official-docs" / "search-results"

HTML_ENTITIES = (("&lt;", "<"), ("&gt;", ">"), ("&amp;", "&"), ("&quot;", '"'),
                 ("&nbsp;", " "))

# 文号提取：GB 体系标准号 / 常见行业标准号 / 发文字号（标题优先，段落兜底）
RE_GB = re.compile(r"GB(?:/T)?\s*\d+(?:\.\d+)*(?:\s*[—-]\s*\d{4})?")
RE_INDUSTRY = re.compile(
    r"\b(?:JGJ|JG|JB|JB/T|YY|YY/T|HB|SJ|DL|HG|QB|YS|NB|SH|T/CECS|CECS)"
    r"(?:/T)?\s*\d+(?:\.\d+)*(?:\s*[—-]\s*\d{4})?")
RE_DOCNUM = re.compile(r"[一-龥]{2,14}[〔\[]\d{4}[〕\]]\s*第?\d+号")


def clean_text(text: Any) -> str:
    """反转义 HTML 实体并去首尾空白。"""
    out = str(text or "")
    for a, b in HTML_ENTITIES:
        out = out.replace(a, b)
    return out.strip()


def first_value(item: Dict[str, Any], *keys: str) -> str:
    for key in keys:
        value = item.get(key)
        if value not in (None, "", [], {}):
            return clean_text(value)
    return ""


def _extract_mcp_text(o: Any) -> Tuple[Optional[str], str]:
    """从 MCP 协议返回中提取业务文本，并报告信封形态。

    返回 (业务JSON文本或None, 信封标记)。信封标记：
      "content" | "structuredContent" | "result"（JSON-RPC 完整响应）
      ""（无信封——纯业务 dict，门禁将拒绝）
    """
    if not isinstance(o, dict):
        return None, ""
    sc = o.get("structuredContent")
    if isinstance(sc, dict):
        return json.dumps(sc, ensure_ascii=False), "structuredContent"
    content = o.get("content")
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and isinstance(block.get("text"), str):
                parts.append(block["text"])
            elif isinstance(block, str):
                parts.append(block)
        if parts:
            return "\n".join(parts), "content"
    result = o.get("result")
    if isinstance(result, dict):
        text, envelope = _extract_mcp_text(result)
        return text, (envelope or "result")
    return None, ""


def _try_json(text: Optional[str]) -> Optional[Dict[str, Any]]:
    if not isinstance(text, str):
        return None
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


def _rest_article_to_material(article: Dict[str, Any]) -> Dict[str, Any]:
    """REST 文章（中文键，可信搜索原文字段）→ MCP material 同构。

    REST 原文的段落内容未经 clean_text 清洗，<table> 等 HTML 结构原样保留——
    这正是 v1.4.0 切 REST 通道的核心收益，转换时不得触碰内容本身。
    """
    segments = []
    for seg in article.get("段落") or []:
        if isinstance(seg, dict) and (seg.get("内容") or seg.get("标题")):
            segments.append({"title": seg.get("标题") or "", "content": seg.get("内容") or ""})
    return {
        "title": article.get("文章标题") or article.get("标题") or "",
        "source": article.get("发布或实施机构") or article.get("发布机构") or "",
        "date": article.get("发布日期") or "",
        "url": article.get("源网址") or "",
        "snapshot": article.get("screenShotPath") or article.get("快照链接") or "",
        "date_confidence": article.get("发布日期可信度") or "",
        # V2：文号在文章级「发文字号」（policyFiles.writtenText 当前全空）；deep v3 仍用「文号」
        "doc_number": article.get("发文字号") or article.get("文号") or "",
        "segments": segments,
    }


def _extract_rest_payload(raw: Any) -> Optional[Dict[str, Any]]:
    """识别 REST 直连原始返回（trusted_search / deep_query 的 --json-only 落盘件）。

    形态：{tid, ret, content:{code, data:{...}}}（content 亦可为 JSON 字符串）。
      - data.检索文章 → search 形态（materials）
      - data.searches[].result + data.common_articles → deep 形态（search_groups）
    归一为 MCP 业务同构 payload，复用既有 _build_clean 全链转换（段落/文号/类型/快照）。
    返回 None 表示不是 REST 原始响应（交回 MCP 信封分支处理）。
    """
    if not isinstance(raw, dict) or "ret" not in raw:
        return None
    content = raw.get("content")
    if isinstance(content, str):
        try:
            content = json.loads(content)
        except json.JSONDecodeError:
            return None
    if not isinstance(content, dict):
        return None
    data = content.get("data") if isinstance(content.get("data"), dict) else {}
    payload: Dict[str, Any] = {
        "query": data.get("用户问题") or "",
        "service_area": data.get("办理地域") or "",
        "consult_date": data.get("咨询日期") or "",
        "knowledge_base_url": content.get("knowledgeBase") or "",
    }
    articles = data.get("检索文章")
    if isinstance(articles, list) and articles:
        payload["materials"] = [_rest_article_to_material(a) for a in articles if isinstance(a, dict)]
        payload["检索通道"] = "深知可信搜索"
        return payload
    searches = data.get("searches")
    if isinstance(searches, list) and searches:
        groups = []
        for search in searches:
            if not isinstance(search, dict):
                continue
            result = search.get("result") or []
            materials = [_rest_article_to_material(a) for a in result if isinstance(a, dict)]
            if materials:
                groups.append({
                    "query": str(search.get("query") or search.get("question") or ""),
                    "areas": search.get("areas") or search.get("area_list") or [],
                    "materials": materials,
                })
        common = data.get("common_articles")
        if isinstance(common, list) and common:
            materials = [_rest_article_to_material(a) for a in common if isinstance(a, dict)]
            if materials:
                groups.append({"query": "公共文章", "areas": [], "materials": materials})
        if groups:
            payload["检索通道"] = "深知深度搜索"
            payload["search_groups"] = groups
            if data.get("traceId"):
                payload["query_id"] = data.get("traceId")
            return payload
    return None


def parse_segments(material: Dict[str, Any], start_id: int) -> Tuple[List[Dict[str, Any]], int]:
    """segments[{title,content}] → 段落[{id,标题,内容}]；缺失时 paragraph 兜底单段。

    与深知公文写作 mcp_convert.py 同款契约（下游 merge/渲染按此消费）。
    """
    paragraphs: List[Dict[str, Any]] = []
    next_id = start_id
    segments = material.get("segments")
    if isinstance(segments, list):
        for seg in segments:
            if not isinstance(seg, dict):
                continue
            title = first_value(seg, "title", "标题")
            content = first_value(seg, "content", "内容", "text")
            if content:
                paragraphs.append({"id": next_id, "标题": title, "内容": content})
                next_id += 1
    if not paragraphs:
        fallback = first_value(material, "paragraph", "content", "摘要")
        if fallback:
            paragraphs.append({"id": next_id, "标题": "", "内容": fallback})
            next_id += 1
    return paragraphs, next_id


def extract_doc_number(material: Dict[str, Any], title: str, paragraphs: List[Dict[str, Any]]) -> str:
    """文号：优先接口 doc_number（include_details 形态）；缺失时本地提取。

    ① 标题直接含号（如「GB/T 19569-2026 洁净手术室用空气调节机组」）→ 取；
    ② 标题无号（发布公告类）→ 段落兜底，但**只在标准号紧邻书名号**时取
       （「《洁净厂房设计规范》GB 50073」模式）；段落里孤立的号多是引用的
       其他文件——历史误报：一篇化妆品团标征求意见函因正文引用被标成 GB/T16292。
    """
    explicit = first_value(material, "doc_number", "发文字号", "文号", "writtenText")
    if explicit:
        return explicit
    for pattern in (RE_GB, RE_INDUSTRY, RE_DOCNUM):
        m = pattern.search(title)
        if m:
            return re.sub(r"\s+", "", m.group(0))
    def _norm(value: str) -> str:
        return re.sub(r"\s+", "", value)

    title_norm = _norm(title)
    for para in paragraphs[:3]:
        text = str(para.get("内容") or "")
        for pattern in (RE_GB, RE_INDUSTRY, RE_DOCNUM):
            for m in pattern.finditer(text):
                before = text[max(0, m.start() - 40):m.start()]
                quoted = before.rsplit("《", 1)
                if len(quoted) == 2 and "》" in quoted[1]:
                    # 段落兜底只在"号紧邻的书名号内容出现在本文标题中"时取——
                    # 即引用的是本文自身（发布公告类的典型形态）；
                    # 正文引用其他文件的号不取（历史误报：化妆品团标函被标成 GB/T16292）
                    inner = _norm(quoted[1].split("》")[0])
                    if inner and (inner in title_norm or title_norm in inner):
                        return re.sub(r"\s+", "", m.group(0))
    return ""


def classify_article(title: str, doc_number: str, source: str, paragraphs: List[Dict[str, Any]]) -> str:
    """材料类型初筛（merge 阶段可覆盖）：标准规范 / 政策依据 / 数据支撑 / 参考案例。"""
    head = f"{title} {doc_number}"
    if RE_GB.search(head) or RE_INDUSTRY.search(head) or any(
            w in title for w in ("标准", "规范", "Specification")):
        return "标准规范"
    if any(w in title for w in ("通知", "办法", "意见", "条例", "决定", "公告",
                                "政策", "实施方案", "规定", "细则", "导则")):
        return "政策依据"
    body = "".join(p.get("内容", "") for p in paragraphs[:3])
    digits = sum(ch.isdigit() for ch in body)
    if ("统计" in source or "数据" in source) or (len(body) > 80 and digits / max(len(body), 1) > 0.15):
        return "数据支撑"
    return "参考案例"


def _material_to_article(material: Dict[str, Any], para_id: int, search_key: str = "") -> Tuple[Optional[Dict[str, Any]], int]:
    """MCP materials 条目 → --clean 同构文章（含段落/文号/类型）。"""
    title = first_value(material, "title", "文章标题", "标题")
    if not title:
        return None, para_id
    paragraphs, para_id = parse_segments(material, para_id)
    url = first_value(material, "url", "sourceUrl", "源网址")
    doc_number = extract_doc_number(material, title, paragraphs)
    article: Dict[str, Any] = {
        "文章标题": title,
        "发布日期": first_value(material, "date", "发布日期"),
        "发布或实施机构": first_value(material, "发布或实施机构", "source", "来源"),
        "段落": paragraphs,
        "类型": classify_article(title, doc_number,
                                 first_value(material, "source", "来源"), paragraphs),
    }
    if url:
        article["源网址"] = url
        article["原文链接"] = url
    confidence = first_value(material, "date_confidence", "发布日期可信度")
    if confidence:
        article["发布日期可信度"] = confidence
    snapshot = first_value(material, "snapshot", "screenShotPath", "快照链接")
    if snapshot:
        article["快照链接"] = snapshot
    if doc_number:
        article["文号"] = doc_number
    if search_key:
        article["搜索条件"] = search_key
    return article, para_id


def _collect_materials(payload: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], List[str]]:
    """search/deep 共用：摊平 materials 与 search_groups[].materials，返回 (材料, 组标签)。"""
    items: List[Dict[str, Any]] = []
    labels: List[str] = []

    def _push(mat: Dict[str, Any], label: str) -> None:
        items.append(mat)
        labels.append(label)

    for mat in payload.get("materials") or []:
        if isinstance(mat, dict):
            _push(mat, "")
    groups = payload.get("search_groups")
    if isinstance(groups, list):
        for g in groups:
            if not isinstance(g, dict):
                continue
            areas = "、".join(str(a) for a in (g.get("areas") or g.get("area_list") or []))
            query = str(g.get("query") or "").strip()
            label = f"{areas}·{query[:14]}" if areas else query[:18]
            for mat in g.get("materials") or []:
                if isinstance(mat, dict):
                    _push(mat, label)
    return items, labels


def _build_clean(payload: Dict[str, Any], area: str, purpose: str) -> Dict[str, Any]:
    """search / deep 统一：MCP 业务返回 → --clean 同构形态。"""
    materials, labels = _collect_materials(payload)
    articles: List[Dict[str, Any]] = []
    policy_files: List[Dict[str, Any]] = []
    seen_pf = set()
    para_id = 1
    n_source_materials = len(materials)
    channel = payload.get("检索通道") or ""
    for mat, label in zip(materials, labels):
        article, para_id = _material_to_article(mat, para_id, search_key=label)
        if article is None:
            continue
        if channel and not article.get("检索通道"):
            article["检索通道"] = channel
        articles.append(article)
        doc_number = article.get("文号", "")
        title = article["文章标题"]
        if doc_number and title not in seen_pf:
            seen_pf.add(title)
            policy_files.append({
                "title": title, "writtenText": doc_number,
                "sourceUrl": article.get("源网址") or None,
                "createDate": article.get("发布日期") or None,
                "createDateReliability": article.get("发布日期可信度") or None,
            })

    raw_meta = payload.get("search_meta") if isinstance(payload.get("search_meta"), dict) else {}
    query = first_value(payload, "query") or raw_meta.get("query", "")
    knowledge_base = first_value(payload, "knowledge_base_url", "knowledgeBase", "knowledgeBaseUrl")
    search_meta = {
        "query": query,
        "purpose": purpose,
        "area": area or first_value(payload, "service_area") or raw_meta.get("service_area", ""),
        "time": raw_meta.get("eff_time", ""),
        "policy": True,
        "full": False,
        "clean": True,
        "segmentCount": int(raw_meta.get("segmentCount", raw_meta.get("segment_count", 2)) or 2),
        "simplified": bool(raw_meta.get("simplified", False)),
        "knowledgeBase": knowledge_base,
    }
    out: Dict[str, Any] = {
        "cleaned": True,
        "channel": "mcp",
        "articles": articles,
        "total_articles": len(articles),
        "total_paragraphs": para_id - 1,
        "knowledgeBase": knowledge_base,
        "policyFiles": policy_files,
        "search_meta": search_meta,
        "source_materials": n_source_materials,
    }
    if isinstance(payload.get("progress"), list):
        out["progress"] = payload["progress"]
    return out


def detect_mode(payload: Dict[str, Any]) -> str:
    """按 MCP 返回特征自动识别接口类型（deep 特征最特异，先于 search 判断）。"""
    if ("query_id" in payload or isinstance(payload.get("progress"), list)
            or isinstance(payload.get("search_groups"), list)
            or isinstance(payload.get("deep_query_meta"), dict)):
        return "deep"
    if isinstance(payload.get("search_meta"), dict) or (
            isinstance(payload.get("materials"), list) and "answer" not in payload):
        return "search"
    return "chat"


def _normalize_chat(payload: Dict[str, Any]) -> Dict[str, Any]:
    """chat 模式：直通透传 + 防御（answer 兜底 / resp 兼容 / traceUrl 驼峰）。"""
    out = dict(payload)
    if not (isinstance(out.get("answer"), str) and out.get("answer").strip()):
        answer = None
        for value in (payload.get("answer"), payload.get("contentText")):
            if isinstance(value, str) and value.strip():
                answer = value
                break
        if answer:
            out["answer"] = answer
    answer = out.get("answer")
    if isinstance(answer, str) and answer.strip() and not isinstance(out.get("resp"), dict):
        out["resp"] = {"content": answer}
    trace = out.get("traceUrl") or out.get("trace_url") or out.get("trace_report_url")
    if isinstance(trace, str) and trace.strip():
        out["traceUrl"] = trace.strip()
    return out


def envelope_gate(raw_path: Path) -> Tuple[Dict[str, Any], str]:
    """P0-2 第一道门禁：输入必须是完整原始返回（REST 原始响应或 MCP 协议信封）。

    无信封意味着输入是"凭记忆重写/手工拼接"的业务 dict——历史联调表明该形态
    段落丢失三分之一，是合并塌缩与素材罗列的源头，必须在入口拦下。
    """
    try:
        raw = json.loads(raw_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(
            f"错误：{raw_path.name} 不是合法 JSON（{exc}）。必须用文件写入保存接口的"
            "完整返回（--json-only 落盘 / json.dump），不要手工拼接或凭记忆重写。") from None
    rest_payload = _extract_rest_payload(raw)
    if rest_payload is not None:
        return rest_payload, "rest"
    text, envelope = _extract_mcp_text(raw)
    payload = _try_json(text) if text else None
    if payload is None and envelope:
        payload = {"answer": text or ""}
    if not envelope:
        # 兼容窗口：宿主把工具返回直接解包后展示为业务 JSON 的情况无法与
        # "凭记忆重写"区分，按无信封拒绝（结构化 enforcement 的核心规则）。
        raise SystemExit(
            f"错误：{raw_path.name} 缺少原始响应信封（未发现 REST「tid/ret/content」形态，"
            "也没有 MCP content[] / structuredContent / result 包裹）。本脚本只接受接口的"
            "完整返回：连接器检索落盘后用 unwrap_mcp_raw.py 解包（本脚本为历史产物适配，新流程走 unwrap）——落盘到 "
            "trace_reports/raw_*.json；MCP 通道调用工具后立即把完整返回原样落盘。"
            "禁止把检索结果攒在上下文里事后凭记忆重写——该做法曾丢失段落约三分之一。")
    return payload, envelope


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="MCP 返回 → 清洗形态适配器（v2：信封门禁 + --clean 同构 + 段落/文号保真）")
    parser.add_argument("input_json", help="MCP 工具完整返回 JSON（trace_reports/raw_*.json）")
    parser.add_argument("--output", "-o", required=True, help="输出路径（trace_reports/norm_*.json）")
    parser.add_argument("--mode", choices=["chat", "search", "deep"], default=None,
                        help="接口类型；缺省自动识别")
    parser.add_argument("--area", default="", help="本次检索地域（写入 search_meta.area）")
    parser.add_argument("--purpose", default="", help="搜索目的（内部字段，不向用户展示）")
    args = parser.parse_args()

    src = Path(args.input_json).expanduser()
    if not src.is_absolute():
        src = (TRACE_DIR / src.name).resolve()
    if not src.exists():
        print(f"错误：输入文件不存在：{src}", file=sys.stderr)
        return 2

    payload, envelope = envelope_gate(src)

    mode = args.mode or detect_mode(payload)
    if mode in ("search", "deep"):
        out = _build_clean(payload, args.area, args.purpose)
        if envelope == "rest":
            out["channel"] = "rest"
        if not out["articles"]:
            print(
                f"错误：从 {src.name} 解析出 0 篇材料（mode={mode}），已停止。请确认保存的是"
                "对应工具的完整返回；检索确无结果时应如实向用户说明，不得产出空材料文件。",
                file=sys.stderr)
            return 2
        out["_provenance"] = {
            "raw_file": src.name,
            "raw_mtime_ns": src.stat().st_mtime_ns,
            "envelope": envelope,
            "mode": mode,
            "n_articles": out["total_articles"],
            "n_paragraphs": out["total_paragraphs"],
            "generated_at": int(time.time()),
            "generated_by": "adapt_mcp_result.py v2",
        }
        summary = (f"✓ 已转换（mode={mode}，信封={envelope}）：{out['total_articles']} 篇材料、"
                   f"{out['total_paragraphs']} 个段落"
                   + (f"、{len(out['policyFiles'])} 条文号" if out["policyFiles"] else ""))
        print(summary)
    else:
        out = _normalize_chat(payload)
        out["_provenance"] = {
            "raw_file": src.name,
            "raw_mtime_ns": src.stat().st_mtime_ns,
            "envelope": envelope,
            "mode": "chat",
            "generated_at": int(time.time()),
            "generated_by": "adapt_mcp_result.py v2",
        }
        print(f"✓ 已直通（mode=chat，信封={envelope}）")

    out_path = Path(args.output).expanduser()
    if not out_path.is_absolute():
        out_path = (TRACE_DIR / out_path.name).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  → {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
