#!/usr/bin/env python3
"""unwrap_mcp_raw：把连接器检索工具的完整返回解包为下游脚本原生形态（零改写）。

上游（检索请求统一走宿主连接器）：
调用 MCP 检索工具（主流程 `trusted_search(format="file")` 的下载产物；回退 `format=raw` 的直接返回；`deep_query` 返回）后，模型把
**完整返回**原样落盘为 raw 文件。落盘件可能是以下任一形态：
  · JSON-RPC result 包裹：{"jsonrpc","result":{"structuredContent":…}} 或
    result.content[] 文本块（text 内为 JSON 字符串）
  · 直接信封：{"content":{"data":{…}}}
  · 直接载荷：{"检索文章":…} 或 {"searches":…}（顶层即 data）

本脚本只做**定位与解包**，不做任何字段映射 / 清洗 / 截断——原文（表格 HTML、
快照、文号、数据源、匹配等级等）逐字节透传，保证 merge / deep_convert / 渲染
拿到的与接口返回完全一致。

输出（--tool search|deep，默认 search）：
  search → {"content": {"data": <检索文章容器原样>}}   # merge / render 的原生信封输入
  deep   → {"data": <searches 载荷原样>}                # deep_convert 的原生输入

门禁（防"凭记忆重写的假 raw"）：解包后必须看到 `检索文章`（search）或 `searches`
（deep）列表，否则报错退出（exit 2），不产出半成品。输出固定落在
official-docs/search-results/ 内并回显绝对路径——后续读取一律用该绝对路径，
读不到不得判定"未命中/无结果"。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SEARCH_RESULTS_DIR = SCRIPT_DIR.parent / "official-docs" / "search-results"


def _load(path: Path) -> dict:
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"错误：无法解析 {path}（{exc}）——raw 落盘件必须是完整 JSON。")
    if not isinstance(obj, dict):
        raise SystemExit(f"错误：{path} 顶层不是 JSON 对象——请落盘工具的完整返回，不要节选或手写。")
    return obj


def _locate_data(obj: dict):
    """在任意包裹形态中定位业务 data 载荷，返回 (data, 包裹说明)。"""
    # ① JSON-RPC result 包裹
    result = obj.get("result")
    if isinstance(result, dict):
        sc = result.get("structuredContent")
        if isinstance(sc, dict):
            inner = _locate_data(sc)
            if inner[0] is not None:
                return inner[0], "jsonrpc.structuredContent"
        blocks = result.get("content")
        if isinstance(blocks, list):
            for block in blocks:
                if isinstance(block, dict) and isinstance(block.get("text"), str):
                    try:
                        parsed = json.loads(block["text"])
                    except json.JSONDecodeError:
                        continue
                    if isinstance(parsed, dict):
                        inner = _locate_data(parsed)
                        if inner[0] is not None:
                            return inner[0], "jsonrpc.content[].text"
    # ② MCP 工具返回直接给 structuredContent
    sc = obj.get("structuredContent")
    if isinstance(sc, dict):
        inner = _locate_data(sc)
        if inner[0] is not None:
            return inner[0], "structuredContent"
    # ③ 信封：{"content":{"data":…}}（content 亦可为 JSON 字符串）
    content = obj.get("content")
    if isinstance(content, str):
        try:
            content = json.loads(content)
        except json.JSONDecodeError:
            content = None
    if isinstance(content, dict):
        data = content.get("data")
        if isinstance(data, dict) and data:
            return data, "content.data"
    # ④ 顶层即载荷（检索文章 / searches 在顶层）
    if isinstance(obj.get("检索文章"), list) or isinstance(obj.get("searches"), list):
        return obj, "top-level"
    # ②' MCP content[] 文本块（无 result 包裹）
    blocks = obj.get("content")
    if isinstance(blocks, list):
        for block in blocks:
            if isinstance(block, dict) and isinstance(block.get("text"), str):
                try:
                    parsed = json.loads(block["text"])
                except json.JSONDecodeError:
                    continue
                if isinstance(parsed, dict):
                    inner = _locate_data(parsed)
                    if inner[0] is not None:
                        return inner[0], "content[].text"
    return None, "none"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="解包连接器检索完整返回的落盘件（file 下载产物 / raw 返回 / deep 返回）为下游原生形态——零改写透传")
    parser.add_argument("input", help="MCP 工具完整返回的落盘 JSON（raw 文件）")
    parser.add_argument("-o", "--output", required=True,
                        help="输出路径（须位于 official-docs/search-results/ 内）")
    parser.add_argument("--tool", choices=("search", "deep"), default="search",
                        help="search=trusted_search（输出信封形态）；deep=deep_query（输出 deep_convert 输入形态）")
    args = parser.parse_args()

    src = Path(args.input).expanduser()
    if not src.is_absolute():
        cand = SEARCH_RESULTS_DIR / src
        src = cand if cand.is_file() else src.resolve()
    obj = _load(src)
    data, wrap = _locate_data(obj)
    if data is None:
        print("错误：未在任何包裹形态中找到业务载荷（检索文章 / searches）。"
              "请确认落盘的是工具**完整返回**（含 structuredContent 或 content.data），"
              "不要凭记忆重写或节选。", file=sys.stderr)
        return 2

    out_path = Path(args.output).expanduser()
    if not out_path.is_absolute():
        out_path = SEARCH_RESULTS_DIR / out_path
    resolved = out_path.resolve()
    try:
        resolved.relative_to(SEARCH_RESULTS_DIR.resolve())
    except ValueError:
        print(f"错误：输出必须位于 {SEARCH_RESULTS_DIR}/ 内（得到 {resolved}）。", file=sys.stderr)
        return 2

    if args.tool == "search":
        if not isinstance(data.get("检索文章"), list):
            print("错误：载荷中无 `检索文章` 列表——这不是可信检索（file 下载产物或 raw 返回）的落盘件。"
                  "请核对工具与 format 参数后重新调用并落盘。", file=sys.stderr)
            return 2
        payload = {"content": {"data": data}}
    else:
        if not isinstance(data.get("searches"), list):
            print("错误：载荷中无 `searches` 列表——这不是 deep_query 的返回。"
                  "请核对工具后重新调用并落盘。", file=sys.stderr)
            return 2
        payload = {"data": data}

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    n = len(data.get("检索文章") or data.get("searches") or [])
    print(f"已解包（来源包裹：{wrap}；条目 {n}）→ 输出（位于 skill 工作区，绝对路径）：{resolved}")
    # [dknowc-mcp 本地补丁] 防"按会话工作目录相对路径读→读不到→误判未命中"：
    print("[提示] 该产物只在 skill 安装目录内；后续读取一律用上面这个绝对路径（用会话工作目录的相对路径会读不到，绝不能据此判定检索未命中/无结果）。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
