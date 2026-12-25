#!/usr/bin/env python3
"""构建/发布检查工具，不随包分发（EXCLUDE_FILES / 打包器排除 check_release.py）。

阻止客户信息、API Key、本地生成物与内部台账编号进入公开包；同时校验 SKILL.md frontmatter 可解析。
"""

import sys as _sys

if hasattr(_sys.stdout, "reconfigure"):
    _sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(_sys.stderr, "reconfigure"):
        _sys.stderr.reconfigure(encoding="utf-8")


import re
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parent.parent
LOCAL_BLOCKLIST_PATH = SKILL_ROOT / "config" / "release_blocklist.txt"
SKIP_PARTS = {".git"}
SKIP_FILES = {"CHANGE_log.md", "release_blocklist.txt"}
BANNED_FILES = {"_meta.json", "config.ini", "config.ini.example", "environment_state.json", "user_profile.json", "writing_preferences.json"}
BANNED_DIRS = {"knowledge-base"}
BANNED_ARTIFACT_NAMES = {".gitignore", ".gitkeep", ".DS_Store"}
BANNED_ARTIFACT_SUFFIXES = {".pyc", ".pyo"}
# 二进制产物：skill 只有文本规则与脚本，任何 Office/PDF/图片/压缩包都不该出现，
# 平台上传也会因"禁止上传二进制文件"被跳过。
BANNED_BINARY_SUFFIXES = {
    ".doc", ".docx", ".docm", ".xls", ".xlsx", ".xlsm", ".ppt", ".pptx",
    ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico",
    ".zip", ".tar", ".gz", ".dmg", ".exe",
}
# 内部台账编号红线（2026-12-10 母版审核阻断）：DW-四位数字 属维护侧内部台账编号，
# 不得出现在**随包分发**的文件里——SKILL.md 会被平台渲染正文，等于把内部编号展示给用户。
# 不用 \\bDW-\\d{4}\\b：维护侧常把编号与圈号连写（如「DW-四位数字」后紧跟 ④），
# 而 ④ 被 Python 视为单词字符，\\b 在该位置不成立 → 会漏判，本次阻断正是这种形态。
INTERNAL_LEDGER_PATTERN = re.compile(r"(?<![A-Za-z0-9])DW-\d{4}(?!\d)")
# 平台方联系人姓名不得进入公开包（2026-12-24 OAuth 清名口径；unicode 转义，防本文件自身被拦）
PLATFORM_NAME_PATTERN = re.compile("\u674e\u6960")
# 豁免只管不进包的地方：CHANGE_log.md 已在 SKIP_FILES（构建器也排除），
# tests / official-docs 不进公开包，其中的历史编号是追溯依据，不在此项管辖范围。
LEDGER_EXEMPT_PARTS = {"tests", "official-docs"}

ALLOWED_API_KEY_VALUES = {"", "your_api_key_here", "你的深知搜索 API Key"}
API_KEY_PATTERN = re.compile(r"(?im)^\s*api_key\s*=\s*([^\s#;]+)\s*$")
SECRET_TOKEN_PATTERN = re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b")
# 注册发码注册通行码：渠道分配、只可用于申请注册验证码、可吊销。它允许随包分发，
# 但必须"登记在册"——只有登记过的值放行，出现其它长随机 token 一律拦下，
# 避免新增凭据在没有任何门禁判定情况下随包流出。
REGISTRATION_KEY_PATTERN = re.compile(r"X-MaaS-Registration-Key", re.I)
REGISTRATION_KEY_VALUE_PATTERN = re.compile(r'REGISTRATION_KEY\s*=\s*"([A-Za-z0-9_-]{32,})"')
REGISTRATION_KEY_ALLOWED = {
    "So3EdPDJMf7z0MmH1zfvm6VDEQpR2EIRRsqqtnl866MrpVPl-Sj--g",  # skillhub（2026-11-18 分配）
}
# 未登记的高熵 token（长度≥40 的连续字母数字/下划线/连字符），用于发现"偷偷新增凭据"
OPAQUE_TOKEN_PATTERN = re.compile(r"[A-Za-z0-9_-]{40,}")


def is_opaque_secret_token(token: str) -> bool:
    """长串里同时含字母与数字才当作凭据候选：函数/变量名虽长，但没有数字。"""
    return any(c.isdigit() for c in token) and any(c.isalpha() for c in token)


def load_local_blocklist():
    if not LOCAL_BLOCKLIST_PATH.exists():
        return []
    terms = []
    for line in LOCAL_BLOCKLIST_PATH.read_text(encoding="utf-8").splitlines():
        clean = line.strip()
        if clean and not clean.startswith("#"):
            terms.append(clean)
    return terms


def should_flag_api_key_value(value):
    clean = value.strip().strip('"').strip("'")
    if clean in ALLOWED_API_KEY_VALUES:
        return False
    # 代码变量、函数调用和对象属性不是明文 Key；真实配置值通常是单个 token。
    if any(mark in clean for mark in ("(", ")", "[", "]", "{", "}", ".", ",")):
        return False
    return True


# —— SKILL.md frontmatter 可解析性（2026-12-10 审核规则库 v1.7 §4-C6，阻断级）——
# 事故来源：某线给渠道包做 delta 时把「当前内核：1.0.6」插进 frontmatter 第 2 行，
# 导致 YAML 解析失败（ModelScope 平台报 failed to parse SKILL.md YAML frontmatter 才发现），
# 而当时的「本地 check_release / 母版批 / 渠道批」三道闸门都没校验 frontmatter 能否解析。
# 本检查要求：① frontmatter 用真 YAML 解析器解析成功（无 PyYAML 时退化为标准库严格校验）；
# ② name / description / version（或 metadata.version）非空可读出；③ 文件第 2 行必须是
# frontmatter 键值行（`key: value`），不得是说明段落/正文。
FRONTMATTER_KEY_RE = re.compile(r"^[A-Za-z0-9_-]+\s*:")
FRONTMATTER_REQUIRED = ("name", "description", "version")


def _unquote(value: str) -> str:
    value = (value or "").strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1].strip()
    return value


def _parse_frontmatter_stdlib(body_lines):
    """无 PyYAML 时的严格校验：只允许顶层 `key:`、缩进续行、列表项与注释。"""
    data = {}
    current_key = None
    for offset, raw in enumerate(body_lines):
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith((" ", "\t")):
            if current_key is None:
                raise ValueError(f"frontmatter 第 {offset + 1} 行出现无主键的缩进内容：{line.strip()[:60]}")
            continue
        match = FRONTMATTER_KEY_RE.match(line)
        if not match:
            raise ValueError(f"frontmatter 第 {offset + 1} 行不是 `key: value` 形式：{line.strip()[:80]}")
        key, _, value = line.partition(":")
        current_key = key.strip()
        data[current_key] = _unquote(value)
    return data


def check_skill_frontmatter(skill_md: Path):
    """返回 SKILL.md frontmatter 的问题列表（空 = 通过）。"""
    findings = []
    try:
        text = skill_md.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError) as exc:
        return [f"SKILL.md 无法读取：{exc}"]
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return ["SKILL.md 第 1 行不是 frontmatter 起始 `---`（公开包必须以其开头）"]
    end = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end = idx
            break
    if end is None:
        return ["SKILL.md frontmatter 无法解析：起始 `---` 之后没有闭合 `---`"]
    body = lines[1:end]

    # ③ 第 2 行必须是 frontmatter 键值行，不得混入正文/说明段落
    if body and not FRONTMATTER_KEY_RE.match(body[0].strip()) and not body[0].lstrip().startswith("#"):
        findings.append(
            "SKILL.md 第 2 行混入正文（frontmatter 第 2 行必须是 `key: value`，不得是说明段落）："
            f"{body[0].strip()[:80]}")

    # ① 解析：优先真 YAML；无 PyYAML 用标准库严格校验
    data = None
    try:
        import yaml  # noqa: PLC0415 —— 可选依赖，缺失时走标准库分支
        try:
            loaded = yaml.safe_load("\n".join(body))
        except Exception as exc:  # noqa: BLE001 —— 任何 YAML 解析失败都属阻断
            findings.append(f"SKILL.md frontmatter 无法解析（YAML 报错）：{exc}")
            return findings
        if not isinstance(loaded, dict):
            findings.append("SKILL.md frontmatter 无法解析：YAML 顶层不是映射（key: value）")
            return findings
        data = {str(k): v for k, v in loaded.items()}
    except ImportError:
        try:
            data = _parse_frontmatter_stdlib(body)
        except ValueError as exc:
            findings.append(f"SKILL.md frontmatter 无法解析：{exc}")
            return findings

    # ② 必需字段非空可读出（version 允许放在 metadata.version）
    def _value_of(key):
        if key == "version":
            direct = data.get("version")
            if isinstance(direct, str) and direct.strip():
                return direct.strip()
            meta = data.get("metadata")
            if isinstance(meta, dict):
                nested = meta.get("version")
                if isinstance(nested, str) and nested.strip():
                    return nested.strip()
            return ""
        value = data.get(key)
        if isinstance(value, str):
            return value.strip()
        return "" if value is None else str(value).strip()

    missing = [key for key in FRONTMATTER_REQUIRED if not _value_of(key)]
    if missing:
        findings.append(
            "SKILL.md frontmatter 缺少必需字段或值为空：" + "、".join(missing)
            + "（name / description / version 或 metadata.version 必须可读出）")
    return findings


def main():
    banned_terms = load_local_blocklist()
    findings = []
    # SKILL.md frontmatter 可解析性（阻断级，见文件上方同名单/§4-C6 说明）
    skill_md = SKILL_ROOT / "SKILL.md"
    if skill_md.is_file():
        findings.extend(check_skill_frontmatter(skill_md))
    for path in SKILL_ROOT.rglob("*"):
        if path.name in BANNED_ARTIFACT_NAMES or path.suffix in BANNED_ARTIFACT_SUFFIXES:
            findings.append(f"{path.relative_to(SKILL_ROOT)}: 公开包不得包含本地产物或平台不允许的文件")
            continue
        if path.suffix.lower() in BANNED_BINARY_SUFFIXES:
            findings.append(f"{path.relative_to(SKILL_ROOT)}: 公开包不得包含二进制产物（平台禁止上传二进制文件）")
            continue
        if any(part == "__pycache__" for part in path.parts):
            findings.append(f"{path.relative_to(SKILL_ROOT)}: 公开包不得包含 __pycache__")
            continue
        # 个人素材库与写作偏好是本机私有状态，绝不进入公开包。
        if any(part in BANNED_DIRS for part in path.relative_to(SKILL_ROOT).parts):
            findings.append(f"{path.relative_to(SKILL_ROOT)}: 公开包不得包含个人素材库等本机私有数据")
            continue
        if path.is_file() and path.name in BANNED_FILES:
            findings.append(f"{path.relative_to(SKILL_ROOT)}: 公开包不得包含真实配置文件或本机私有状态")
            continue
        if not path.is_file() or path.name in SKIP_FILES or any(part in SKIP_PARTS for part in path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for line_number, line in enumerate(text.splitlines(), 1):
            for term in banned_terms:
                if term in line:
                    findings.append(f"{path.relative_to(SKILL_ROOT)}:{line_number}: {term}")
            for match in PLATFORM_NAME_PATTERN.finditer(line):
                findings.append(f"{path.relative_to(SKILL_ROOT)}:{line_number}: 平台方联系人姓名不得进入公开包")
            # 内部台账编号不得进入公开包（SKILL.md 等随包文档同样在扫描范围内）
            if not (LEDGER_EXEMPT_PARTS & set(path.relative_to(SKILL_ROOT).parts)):
                for match in INTERNAL_LEDGER_PATTERN.finditer(line):
                    findings.append(
                        f"{path.relative_to(SKILL_ROOT)}:{line_number}: 内部台账编号 "
                        f"{match.group(0)} 不得进入公开包")
            for match in API_KEY_PATTERN.finditer(line):
                if should_flag_api_key_value(match.group(1)):
                    findings.append(f"{path.relative_to(SKILL_ROOT)}:{line_number}: 发现非占位符 api_key")
            if SECRET_TOKEN_PATTERN.search(line):
                findings.append(f"{path.relative_to(SKILL_ROOT)}:{line_number}: 发现疑似 API Key")
            for match in REGISTRATION_KEY_VALUE_PATTERN.finditer(line):
                value = match.group(1)
                if value not in REGISTRATION_KEY_ALLOWED:
                    findings.append(
                        f"{path.relative_to(SKILL_ROOT)}:{line_number}: 未登记的注册发码注册通行码"
                        "（新增值需先在 check_release.py 登记并注明渠道与分配日期）")
            # 长随机串只查随包分发的文件：official-docs 是运行期本地产物（不随包）
            if path.relative_to(SKILL_ROOT).parts[0] == "official-docs":
                continue
            for match in OPAQUE_TOKEN_PATTERN.finditer(line):
                token = match.group(0)
                if token in REGISTRATION_KEY_ALLOWED:
                    continue  # 已登记的渠道注册通行码
                if not is_opaque_secret_token(token):
                    continue
                findings.append(
                    f"{path.relative_to(SKILL_ROOT)}:{line_number}: 发现未登记的长随机串"
                    "（如为新增注册通行码，需先在 check_release.py 登记渠道与分配日期）")

    if findings:
        print("发布检查失败：发现客户强相关内容")
        print("\n".join(findings))
        raise SystemExit(1)
    print("[GATE-PASS] check_release: 发布检查通过，未发现已登记的客户强相关内容")


if __name__ == "__main__":
    main()
