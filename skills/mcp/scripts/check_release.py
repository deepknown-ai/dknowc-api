#!/usr/bin/env python3
"""深知可信工作台渠道包发布检查（MCP 线专用闸门）。

两条红线（2026-12-10 lead 统一，口径同法律/税务/公文/可信搜索/PPT 五线）：
1. **内部台账编号红线**：`DW-xxxx` 属维护侧台账编号，不得随公开包分发
   （脚本注释、CSS/HTML 注释、SKILL.md 正文都会被平台渲染或随包外发）。
2. **SKILL.md frontmatter 可解析性红线**（审核规则库 v1.7 §4-C6 阻断级）：
   真 YAML 解析成功 + 必填字段非空 + 第 2 行必须是 frontmatter 内容
   （可信搜索 1.8.8 曾因第 2 行插入「当前内核：1.0.6」导致平台解析失败，
   本地三道检查全放过——故固化为阻断项）。

另含本渠道专项：零凭据（无 Key/长随机串/手机号）、无本地产物与工作区残留、
包结构（SKILL.md/attribution.json 必备）、渠道码与版本一致性。

用法：
  python3 scripts/check_release.py --expect-channel baidu --expect-version 1.7.0
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


SKILL_ROOT = Path(__file__).resolve().parent.parent
SKIP_PARTS = {".git"}
BANNED_DIRS = {"outputs", "eval"}
WORKSPACE_DIR = SKILL_ROOT / "official-docs"
ALLOWED_WORKSPACE_FILES = {".gitkeep"}
BANNED_FILES = {"config.ini", "_meta.json", "config.ini.example", "CHANGE_log.md"}
BANNED_ARTIFACT_NAMES = {".DS_Store"}
BANNED_ARTIFACT_SUFFIXES = {".pyc", ".pyo", ".zip"}
REQUIRED_FILES = ("SKILL.md", "attribution.json")

ALLOWED_API_KEY_VALUES = {"", "your_api_key_here", "你的深知可信搜索 API Key", "你的深知搜索 API Key"}
API_KEY_PATTERN = re.compile(r"(?im)^\s*api_key[^\S\r\n]*=[^\S\r\n]*([^\s#;]+)[^\S\r\n]*$")
SECRET_TOKEN_PATTERN = re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b")
OPAQUE_TOKEN_PATTERN = re.compile(r"[A-Za-z0-9_-]{40,}")
INTERNAL_LEDGER_PATTERN = re.compile(r"(?<![A-Za-z0-9])DW-\d{4}(?!\d)")
LEDGER_EXEMPT_PARTS = {"official-docs"}
FULL_PHONE_PATTERN = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
MASKED_PHONE_PATTERN = re.compile(r"1[3-9]\d\*{4}\d{4}")

FRONTMATTER_KEY_RE = re.compile(r"^[A-Za-z0-9_-]+:")
FRONTMATTER_REQUIRED = ("name", "description")


def _is_opaque_secret_token(token: str) -> bool:
    return any(c.isdigit() for c in token) and any(c.isalpha() for c in token)


def _frontmatter_lines(text: str):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i]
    return None


def _parse_frontmatter_stdlib(lines) -> tuple:
    data = {}
    key = None
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):(.*)$", line)
        if match:
            key = match.group(1)
            data[key] = match.group(2).strip()
        elif line[:1] in (" ", "\t") and key:
            continue
        else:
            return None, f"含非 YAML 键值行：{line[:40]}"
    return data, None


def parse_skill_frontmatter(text: str) -> tuple:
    """返回（data, errors）；errors 非空即不合格。"""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, ["文件首行不是 ---"]
    if len(lines) < 2 or not FRONTMATTER_KEY_RE.match(lines[1]):
        return None, ["第 2 行不是 name: 之类的字段（疑似说明段混入 frontmatter）"]
    block = _frontmatter_lines(text)
    if block is None:
        return None, ["frontmatter 未闭合（缺结束 ---）"]
    data = None
    try:
        import yaml  # 有 PyYAML 时用真解析器（最严格）
        data = yaml.safe_load("\n".join(block))
    except ImportError:
        data, err = _parse_frontmatter_stdlib(block)
        if err:
            return None, [err]
    except Exception as exc:
        return None, [f"YAML 解析失败（{(str(exc).splitlines() or [''])[0][:80]}）"]
    if not isinstance(data, dict):
        return None, ["YAML 顶层不是映射"]
    missing = [k for k in FRONTMATTER_REQUIRED
               if not (isinstance(data.get(k), (str, int, float)) and str(data.get(k)).strip())]
    version = data.get("version")
    if version is None:
        meta = data.get("metadata")
        version = meta.get("version") if isinstance(meta, dict) else None
    if not (isinstance(version, (str, int, float)) and str(version).strip()):
        missing.append("version（或 metadata.version）")
    if missing:
        return data, [f"缺必填字段或为空——{'、'.join(missing)}"]
    return data, []


def main() -> int:
    parser = argparse.ArgumentParser(description="深知可信工作台渠道包发布检查")
    parser.add_argument("--expect-channel", help="期望的 attribution.channel（baidu/doubao/workbuddy 等）")
    parser.add_argument("--expect-version", help="期望的 SKILL.md version")
    args = parser.parse_args()

    findings: list[str] = []
    for name in REQUIRED_FILES:
        if not (SKILL_ROOT / name).is_file():
            findings.append(f"包根缺少必备文件 {name}")

    attribution = None
    attr_path = SKILL_ROOT / "attribution.json"
    if attr_path.is_file():
        try:
            attribution = json.loads(attr_path.read_text(encoding="utf-8"))
        except Exception as exc:
            findings.append(f"attribution.json 无法解析：{exc}")
    if attribution is not None:
        channel = attribution.get("channel")
        if not channel:
            findings.append("attribution.json 缺 channel 字段")
        elif args.expect_channel and channel != args.expect_channel:
            findings.append(f"attribution.channel={channel} 与期望渠道 {args.expect_channel} 不一致")
        if attribution.get("source") not in ("dknowc-mcp", None):
            findings.append(f"attribution.source 异常：{attribution.get('source')}")

    skill_md = SKILL_ROOT / "SKILL.md"
    fm_data = None
    if skill_md.is_file():
        text = skill_md.read_text(encoding="utf-8")
        fm_data, errs = parse_skill_frontmatter(text)
        for err in errs:
            findings.append(f"SKILL.md frontmatter 无法解析/第 2 行混入正文：{err}")
        def _clean(value):
            return str(value).strip().strip('"').strip("'") if value is not None else None

        if fm_data and args.expect_version:
            got = _clean(fm_data.get("version") or (fm_data.get("metadata") or {}).get("version"))
            if got != str(args.expect_version):
                findings.append(f"SKILL.md version={got} 与期望版本 {args.expect_version} 不一致")
        if fm_data and _clean(fm_data.get("name")) != "dknowc-mcp":
            findings.append(f"SKILL.md name 异常：{fm_data.get('name')}")

    for path in sorted(SKILL_ROOT.rglob("*")):
        if path.resolve() == Path(__file__).resolve():
            continue
        rel = path.relative_to(SKILL_ROOT)
        if any(part in SKIP_PARTS for part in rel.parts):
            continue
        if path.name in BANNED_ARTIFACT_NAMES or path.suffix in BANNED_ARTIFACT_SUFFIXES:
            findings.append(f"{rel}: 公开包不得包含本地产物或平台不允许的文件")
            continue
        if any(part == "__pycache__" for part in path.parts):
            findings.append(f"{rel}: 公开包不得包含 __pycache__")
            continue
        if any(part in BANNED_DIRS for part in rel.parts):
            findings.append(f"{rel}: 公开包不得包含本地生成输出目录")
            continue
        if path.is_file() and path.name in BANNED_FILES:
            findings.append(f"{rel}: 公开包不得包含真实配置或维护侧变更记录")
            continue
        if path.is_file() and _is_within(path, WORKSPACE_DIR) and path.name not in ALLOWED_WORKSPACE_FILES:
            findings.append(f"{rel}: official-docs/ 工作区不得随包分发")
            continue
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for line_number, line in enumerate(text.splitlines(), 1):
            if INTERNAL_LEDGER_PATTERN.search(line) and not (LEDGER_EXEMPT_PARTS & set(rel.parts)):
                findings.append(f"{rel}:{line_number}: 内部台账编号 "
                                f"{INTERNAL_LEDGER_PATTERN.search(line).group(0)} 不得进入公开包")
            if FULL_PHONE_PATTERN.search(line):
                findings.append(f"{rel}:{line_number}: 发现完整手机号（不得写入对外包）")
            if MASKED_PHONE_PATTERN.search(line):
                findings.append(f"{rel}:{line_number}: 发现脱敏手机号具体示例（请改用 <脱敏手机号> 占位）")
        if path.suffix != ".py":
            for match in API_KEY_PATTERN.finditer(text):
                if match.group(1) not in ALLOWED_API_KEY_VALUES:
                    findings.append(f"{rel}: 发现非占位符 api_key")
        if SECRET_TOKEN_PATTERN.search(text):
            findings.append(f"{rel}: 发现疑似 API Key")
        for line_number, line in enumerate(text.splitlines(), 1):
            for match in OPAQUE_TOKEN_PATTERN.finditer(line):
                token = match.group(0)
                if _is_opaque_secret_token(token):
                    findings.append(f"{rel}:{line_number}: 发现未登记的长随机串（疑似凭据）")

    if findings:
        print("发布检查失败：发现不应进入公开包的内容")
        print("\n".join(findings))
        raise SystemExit(1)
    print(f"发布检查通过：渠道={args.expect_channel or '-'} 版本={args.expect_version or '-'}"
          "（零凭据 / 无内部台账编号 / frontmatter 合法 / 无本地产物）")
    print("[GATE-PASS] check_release 发布检查通过", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
