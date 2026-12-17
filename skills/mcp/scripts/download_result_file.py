#!/usr/bin/env python3
"""download_result_file：把 MCP `trusted_search(format=file)` 的结果文件免凭据下载落盘。

背景：线上 V2 的 trusted_search 支持
`format="file"`——服务端把**完整未截断结果**存为文件（保留 12 小时），工具只返回
一个很小的文件对象（几百字节，过模型上下文成本极低）：

    {"format":"file","total_articles":N,
     "file":{"download_url":"…/mcp-results/v1/files/<id>",
             "download_headers":{"X-Access-Token":"<token>,<expiry>"},
             "filename":"trusted-search.json","size_bytes":B,"sha256":"…",
             "expires_at":"…","expires_in_seconds":43200,"token_expires_at":"…"}}

本脚本读模型落盘的**文件对象 JSON**（token 不出现在任何 shell 命令文本里），
凭 X-Access-Token 请求头下载完整结果并做三重校验（sha256 / 字节数 / 文章数
对 total_articles），全部通过才落盘为下游 unwrap_mcp_raw.py 的输入。

契约要点：
  · token 只认请求头、不进 URL、不加 Bearer；缺/错 token → 403；过期 → 410
  · 同一文件可重复下载（字节一致），**重试下载不重新检索、不重复扣费**
  · 文件保留 12 小时、下载 token 约 10 分钟——token 过期而文件仍在时，
    重新调一次工具拿新 file 对象即可（不要重发检索 query 的其他参数变化）
  · 下载端点与 MCP 同域，网关 502 抖动时本脚本自动重试（不影响计费）

用法：
  python3 scripts/download_result_file.py <file对象JSON路径> -o raw_<任务>_1.json
退出码：0 成功；2 校验失败/输入问题（不产出半成品）。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SEARCH_RESULTS_DIR = SCRIPT_DIR.parent / "official-docs" / "search-results"

RETRY_502 = 6
RETRY_WAIT = 20


# 下载地址白名单：file 对象可能被篡改（如 file:// 读本地文件、
# 内网地址探测），sha256/字节数/文章数三项校验均取自同一对象、拦不住来源问题——
# 因此先做协议与域名校验：仅 https，且主机名必须是 *.dknowc.cn。
ALLOWED_HOST_SUFFIXES = ("dknowc.cn",)


def _validate_download_url(url: str) -> str | None:
    from urllib.parse import urlsplit
    parts = urlsplit(url)
    if parts.scheme != "https":
        return f"下载地址协议不合法（{parts.scheme!r}，仅允许 https）"
    host = (parts.hostname or "").lower()
    if not any(host == s or host.endswith("." + s) for s in ALLOWED_HOST_SUFFIXES):
        return f"下载域名不在白名单（{host}，仅允许 *.dknowc.cn）"
    return None


def _load_file_object(path: Path) -> dict:
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"错误：无法解析 file 对象 JSON（{exc}）。请落盘 trusted_search(format=file) 的完整返回。")
    # 模型可能落盘整个工具返回或仅 file 对象——两种都认，取到 file 为止。
    # 兼容 MCP CallToolResult 包装：{"content":[{"type":"text","text":"<JSON 字符串>"}],"isError":false}
    # （列表、字符串内嵌 JSON 都要能展开，否则 content[].text 形态会提取失败）
    def _find_file(o):
        if isinstance(o, dict):
            if "download_url" in o and "download_headers" in o:
                return o
            for v in o.values():
                r = _find_file(v)
                if r is not None:
                    return r
        elif isinstance(o, list):
            for v in o:
                r = _find_file(v)
                if r is not None:
                    return r
        elif isinstance(o, str) and o.lstrip().startswith("{"):
            try:
                inner = json.loads(o)
            except json.JSONDecodeError:
                return None
            return _find_file(inner)
        return None
    f = _find_file(obj)
    if f is None:
        raise SystemExit("错误：JSON 中未找到 file 对象（download_url/download_headers）。"
                         "请确认落盘的是 format=file 的完整返回。")
    return f


def _download(f: dict) -> tuple[bytes, dict] | None:
    """带 502 重试的下载；返回 (内容, 元数据)。403/410 等契约错误直接判定。"""
    url = f["download_url"]
    headers = dict(f.get("download_headers") or {})
    last = None
    for attempt in range(RETRY_502):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read(), {"status": r.status}
        except urllib.error.HTTPError as e:
            body = e.read()[:200]
            if e.code == 502 and attempt < RETRY_502 - 1:
                print(f"  网关 502，{RETRY_WAIT}s 后重试下载（不重新检索、不计费）…", flush=True)
                time.sleep(RETRY_WAIT)
                continue
            return None, {"status": e.code, "body": body.decode(errors="replace")}
        except (urllib.error.URLError, TimeoutError) as exc:
            last = str(exc)
            if attempt < RETRY_502 - 1:
                time.sleep(RETRY_WAIT)
                continue
    return None, {"status": 0, "body": last or "network error"}


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="下载 MCP trusted_search(format=file) 的完整结果文件并三重校验落盘（token 只从文件对象读取，不进命令行）")
    parser.add_argument("file_obj", help="format=file 工具返回的落盘 JSON 路径（含 download_url/download_headers）")
    parser.add_argument("-o", "--output", required=True,
                        help="输出路径（须位于 official-docs/search-results/ 内，作为 unwrap_mcp_raw.py 的输入）")
    args = parser.parse_args()

    src = Path(args.file_obj).expanduser()
    if not src.is_absolute():
        cand = SEARCH_RESULTS_DIR / src
        src = cand if cand.is_file() else src.resolve()
    f = _load_file_object(src)
    url_problem = _validate_download_url(f["download_url"])
    if url_problem:
        print(f"错误：{url_problem}——file 对象可能被篡改，已拒绝下载。"
              "请重新调用 trusted_search(format=file) 获取新的 file 对象。", file=sys.stderr)
        return 2
    total_expect = None
    # total_articles 通常在 file 对象的上一级；尝试从落盘 JSON 里再找一次
    try:
        root = json.loads(src.read_text(encoding="utf-8"))
        if isinstance(root.get("total_articles"), int):
            total_expect = root["total_articles"]
    except Exception:
        pass

    body, info = _download(f)
    if body is None:
        code = info.get("status")
        hint = {
            403: "token 无效或缺失——请重新调用 trusted_search(format=file) 获取新的 file 对象后重跑本脚本（不要改 query 重检索）",
            410: "下载 token 已过期（文件本身仍在保留期内）——重新调用 trusted_search(format=file) 拿新 file 对象即可，无需重检索",
        }.get(code, f"下载失败（HTTP {code}：{info.get('body','')}）")
        print(f"错误：{hint}", file=sys.stderr)
        return 2

    # 三重校验：sha256 / 字节数 / 文章数
    sha_real = hashlib.sha256(body).hexdigest()
    problems = []
    if f.get("sha256") and sha_real != f["sha256"]:
        problems.append(f"sha256 不符（预期 {f['sha256'][:16]}…，实得 {sha_real[:16]}…）")
    if f.get("size_bytes") and len(body) != f["size_bytes"]:
        problems.append(f"字节数不符（预期 {f['size_bytes']}，实得 {len(body)}）")
    try:
        data = json.loads(body)
    except json.JSONDecodeError as exc:
        print(f"错误：下载内容不是合法 JSON（{exc}）——疑似传输损坏，请重跑本脚本重新下载。", file=sys.stderr)
        return 2

    def _count_articles(o):
        if isinstance(o, dict):
            if isinstance(o.get("检索文章"), list):
                return len(o["检索文章"])
            for v in o.values():
                r = _count_articles(v)
                if r is not None:
                    return r
        return None
    n_articles = _count_articles(data)
    if total_expect is not None and n_articles is not None and n_articles != total_expect:
        problems.append(f"文章数不符（工具报告 {total_expect}，文件实得 {n_articles}）")
    if problems:
        print("错误：文件校验未通过——" + "；".join(problems) +
              "。请重跑本脚本重新下载；仍失败再重检索。", file=sys.stderr)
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
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(body)
    n = n_articles if n_articles is not None else total_expect
    print(f"已下载并校验通过（{len(body)}B · 文章 {n} · sha256 匹配）"
          f"→ 输出（位于 skill 工作区，绝对路径）：{resolved}")
    # [dknowc-mcp 本地补丁] 防"按会话工作目录相对路径读→读不到→误判未命中"：
    print("[提示] 该产物只在 skill 安装目录内；后续读取一律用上面这个绝对路径"
          "（用会话工作目录的相对路径会读不到，绝不能据此判定检索未命中/无结果）。"
          "下一步：unwrap_mcp_raw.py 解包为 merge/render 的原生输入。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
