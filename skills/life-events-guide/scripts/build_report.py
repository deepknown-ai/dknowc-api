#!/usr/bin/env python3
"""装配通用 JSON 并调用溯源渲染内核（人生大事办事指南）。

输入（均为 run 目录内文件名或绝对路径）：
  --materials-file  材料清单 JSON（数组，每条：标题[必]、原文[必]、源网址[建议]、
                    发布机构、发布日期、发文字号、来源性质 official/unofficial、
                    文章Id[建议，取自 gov_api query 的 articleId；A4 证据身份用]、
                    编号[可选，缺省按顺序 1..N]）
  --answer-file     指南正文（关键结论带 [n] 角标）
  --question        用户原始问题（多行用 --question-file）
  --self-check-file 五项自检 JSON（fact_basis/binding/consistency/freshness/no_gap，
                    值写 "通过" 或 "未通过：原因"）

行为：
  1. 装配 input.json（question + materials，通用 JSON 契约）；
  2. 硬校验：正文角标 [n] 必须能在材料清单找到对应编号——出现游离角标即拒绝渲染
     （不合规不生成，与渲染内核同一口径，本脚本先拦一道并给出更明确的提示）；
  3. 五项自检齐全性校验（缺项直接拒绝，避免内核 exit 15 才暴露）；
  4. 调用 scripts/render_trace_html.py（内核，逐字节单源维护，勿改）产出单文件 HTML。

成功判据 = 退出码 0 且输出含 [GATE-PASS]。
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
RUN_PATHS_DIR = SCRIPTS_DIR
sys.path.insert(0, str(RUN_PATHS_DIR))

from run_paths import resolve_input_path, resolve_run_dir, RunPathError  # noqa: E402

SELF_CHECK_KEYS = ("fact_basis", "binding", "consistency", "freshness", "no_gap")
JSON_SUFFIXES = (".json",)
TEXT_SUFFIXES = (".txt", ".md", "")


def _load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _fail(code: int, message: str) -> int:
    print(json.dumps({"ret": -1, "error": "build_report_failed", "message": message}, ensure_ascii=False, indent=2))
    return code


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="strict")


def main() -> int:
    parser = argparse.ArgumentParser(description="装配通用 JSON 并渲染溯源核验报告")
    parser.add_argument("--run", required=True, help="本次运行目录（不得写到 run 目录之外；Skill 安装目录之外）")
    parser.add_argument("--materials-file", required=True, help="材料清单 JSON（run 目录内文件名或绝对路径）")
    parser.add_argument("--answer-file", required=True, help="指南正文（带 [n] 角标；run 目录内文件名或绝对路径）")
    parser.add_argument("--question", default="", help="用户原始问题")
    parser.add_argument("--question-file", help="用户原始问题全文文件（多行问题必须用本参数）")
    parser.add_argument("--self-check-file", required=True, help="五项自检 JSON")
    parser.add_argument("--title", help="报告标题（缺省用问题）")
    args = parser.parse_args()

    try:
        run_dir = resolve_run_dir(args.run)
        run_dir.mkdir(parents=True, exist_ok=True)
    except (RunPathError, OSError) as e:
        return _fail(1, f"run 目录不可用：{e}")

    try:
        materials_path = resolve_input_path(args.materials_file, run_dir, JSON_SUFFIXES)
        materials = _load_json(materials_path)
    except (RunPathError, OSError, json.JSONDecodeError) as e:
        return _fail(1, f"材料清单读取失败：{e}")
    if not isinstance(materials, list) or not materials:
        return _fail(1, "材料清单必须是非空数组。")

    try:
        answer_path = resolve_input_path(args.answer_file, run_dir, TEXT_SUFFIXES)
        answer = _read_text(answer_path)
    except (RunPathError, OSError) as e:
        return _fail(1, f"答案正文读取失败：{e}")

    # ---- 1.0.1 质量闸：内部字段硬禁；篇幅/角标/结论先行只给 warning（阈值读 config.writing）----
    writing_cfg = {}
    try:
        _cfg = json.loads((SCRIPTS_DIR.parent / "config" / "trace_report.config.json").read_text(encoding="utf-8"))
        writing_cfg = _cfg.get("writing") or {}
    except Exception:
        writing_cfg = {}
    banned = writing_cfg.get("banned_tokens") or ["文章Id", "事项性质", "层级"]
    hit_banned = [w for w in banned if w in answer]
    if hit_banned:
        return _fail(1, f"1.0.1 质量闸：正文出现内部字段 {hit_banned}（正文不得写 文章Id/层级/事项性质；总览只留 事项/去哪办/多久）。请改写后重跑。")
    _chars = len(re.sub(r"\s+", "", answer))
    _badges = len(re.findall(r"\[(\d+)\]", answer))
    _warn_chars = int(writing_cfg.get("warn_chars") or 3000)
    _max_chars = int(writing_cfg.get("max_chars") or 6000)
    _badge_warn = int(writing_cfg.get("badge_warn") or 40)
    warnings = []
    if _chars > _max_chars:
        warnings.append(f"正文 {_chars} 字 > {_max_chars}：1.0.1 结论化写法建议 ≤{_warn_chars} 字，请压缩后再交付（本次不阻断渲染）")
    elif _chars > _warn_chars:
        warnings.append(f"正文 {_chars} 字 > {_warn_chars}：1.0.1 目标 ≤{_warn_chars} 字，建议压缩")
    if _badges > _badge_warn:
        warnings.append(f"角标 {_badges} 个 > {_badge_warn}：1.0.1 目标 10–20，建议收敛引用")
    if "先说结论" not in answer:
        warnings.append("正文未见「先说结论」段：1.0.1 要求 4 行结论（谁办/带什么/去哪/多久，每行带角标）")
    for _w in warnings:
        print(f"[WARN] {_w}", file=sys.stderr)

    question = args.question
    if args.question_file:
        try:
            q_path = resolve_input_path(args.question_file, run_dir, TEXT_SUFFIXES)
            question = _read_text(q_path)
        except (RunPathError, OSError) as e:
            return _fail(1, f"问题文件读取失败：{e}")

    try:
        sc_path = resolve_input_path(args.self_check_file, run_dir, JSON_SUFFIXES)
        self_check = _load_json(sc_path)
    except (RunPathError, OSError, json.JSONDecodeError) as e:
        return _fail(1, f"自检文件读取失败：{e}")
    if not isinstance(self_check, dict):
        return _fail(1, "自检文件必须是 JSON 对象。")
    missing = [k for k in SELF_CHECK_KEYS if not str(self_check.get(k) or "").strip()]
    if missing:
        return _fail(1, f"五项自检缺项：{missing}（内核要求五项齐全，缺任一项不出报告）。")

    # 材料规范化 + 编号分配
    normalized = []
    numbers = set()
    for idx, m in enumerate(materials, start=1):
        if not isinstance(m, dict):
            return _fail(1, f"第 {idx} 条材料不是对象。")
        title = str(m.get("标题") or m.get("title") or "").strip()
        excerpt = str(m.get("原文") or m.get("excerpt") or "").strip()
        if not title:
            return _fail(1, f"第 {idx} 条材料缺标题。")
        if not excerpt:
            return _fail(1, f"第 {idx} 条材料（{title}）缺原文摘录：无摘录的材料不得作为正文依据，请改列为参考材料或补摘录。")
        num = m.get("编号") or m.get("number") or idx
        num = int(num)
        if num in numbers:
            return _fail(1, f"材料编号重复：{num}。")
        numbers.add(num)
        article_id = str(
            m.get("文章Id") or m.get("articleId") or m.get("article_id") or ""
        ).strip()
        normalized.append({
            "编号": num,
            "文章Id": article_id,   # A4：证据身份用文章Id，缺省留空由内核回退
            "标题": title,
            "原文": excerpt,
            "源网址": str(m.get("源网址") or m.get("sourceUrl") or m.get("原文链接") or "").strip(),
            "发布机构": str(m.get("发布机构") or m.get("发布机关") or m.get("issuer") or "").strip(),
            "发布日期": str(m.get("发布日期") or m.get("publishDate") or "").strip(),
            "发文字号": str(m.get("发文字号") or m.get("文号") or "").strip(),
            "来源性质": str(m.get("来源性质") or m.get("source_kind") or "official").strip().lower(),
        })

    # 角标硬校验：正文中每个 [n] 必须对应材料编号（写答案时边写边标，禁止游离角标）
    cited = {int(n) for n in re.findall(r"\[(\d+)\]", answer)}
    dangling = sorted(cited - numbers)
    if dangling:
        return _fail(4, f"正文存在没有对应材料的角标：{dangling} —— 每个角标必须一一对应材料编号，修正后再渲染（不合规不生成）。")

    input_payload = {
        "question": question,
        "title": args.title or None,
        "materials": normalized,
    }
    input_path = run_dir / "input.json"
    input_path.write_text(json.dumps(input_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    sc_out = run_dir / "self_check.json"
    sc_out.write_text(json.dumps(self_check, ensure_ascii=False, indent=2), encoding="utf-8")

    renderer = SCRIPTS_DIR / "render_trace_html.py"
    cmd = [
        sys.executable, str(renderer), str(input_path),
        "--run", str(run_dir),
        "--answer-file", str(answer_path),
        "--self-check-file", str(sc_out),
        "--config", str(SCRIPTS_DIR.parent / "config" / "trace_report.config.json"),
    ]
    if question:
        cmd += ["--question", question]
    if args.question_file:
        cmd += ["--question-file", str(q_path)]
    if args.title:
        cmd += ["--title", args.title]

    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.stdout:
        print(proc.stdout, end="")
    if proc.stderr:
        print(proc.stderr, file=sys.stderr, end="")
    if proc.returncode != 0:
        return _fail(proc.returncode or 1, f"渲染内核退出码 {proc.returncode}：见上方输出；按口径整改后重跑。")

    # C3：渲染后从报告里读 #citation-map，落盘引用对照（不再自己推导编号映射）
    map_path = None
    out_html = None
    try:
        for line in proc.stdout.splitlines():
            m_out = re.search(r"(/[^\s]+\.html)", line)
            if m_out and Path(m_out.group(1)).exists():
                out_html = Path(m_out.group(1)); break
        if out_html is None:
            cands = sorted(run_dir.glob("outputs/*.html"), key=lambda x: x.stat().st_mtime, reverse=True)
            out_html = cands[0] if cands else None
        if out_html and out_html.exists():
            html_text = out_html.read_text(encoding="utf-8", errors="replace")
            cm = re.search(r'<script type="application/json" id="citation-map">(.*?)</script>', html_text, re.S)
            if cm:
                payload = json.loads(cm.group(1))
                map_path = run_dir / f"引用对照_{out_html.stem}_kernel-map.json"
                map_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as e:  # 映射缺失不阻断出报告，但要在输出里显式暴露
        print(json.dumps({"ret": 0, "warning": f"citation-map 读取失败：{e}"}, ensure_ascii=False))

    print(json.dumps({
        "ret": 1,
        "input_json": str(input_path),
        "self_check": str(sc_out),
        "report_html": str(out_html) if out_html else None,
        "citation_map": str(map_path) if map_path else None,
        "materials_count": len(normalized),
        "article_ids": [m["文章Id"] for m in normalized if m.get("文章Id")],
        "citations": sorted(cited),
        "writing_chars": _chars,
        "writing_badges": _badges,
        "warnings": warnings,
    }, ensure_ascii=False, indent=2))
    print("[GATE-PASS] build_report: 通用 JSON 装配完成，HTML 报告已生成（见 run 目录）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
