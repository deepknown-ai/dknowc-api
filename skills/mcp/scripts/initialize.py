#!/usr/bin/env python3
"""深知可信工作台配套 Skill 初始化检查（渠道中性 · initialize 契约 v2 · MCP 适配）。

本 Skill **不接触任何业务密钥**：授权与检索请求统一经宿主「深知可信工作台」连接器完成，
本 Skill 不获取、暂存或保存任何业务密钥，不要求用户提供密钥、密码或验证码。

因此，5 线统一 13 键契约中与密钥/检索就绪相关的 9 键
（api_key_configured / api_key_source / api_key_env / api_key_hint / search_ready /
search_blocking_issues / search_note / guide_message / maas_platform_url）**不适用**
——硬套会误导模型向用户索要密钥，违背「零凭据」红线（判断依据见 SKILL.md「初始化」节）。
适用子集：ready / blocking_issues / python_executable / python_docx / connector_hint / gate_pass。

适用契约：
- G-0：脚本成功执行（exit 0）即向 stderr 打 `[GATE-PASS] initialize: 执行完成`；
  标记只表示**执行完成**，就绪看 stdout JSON（stdout 保持纯 JSON）。
- G-1：未知参数 / 位置参数 → stderr 报错 + exit 2，不输出 JSON、不打标记。
- G-2：连接器就绪度只作提示（connector_hint），不进 blocking_issues、不影响 ready。
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

MARKER = "[GATE-PASS] initialize: 执行完成"
KNOWN_FLAGS: set[str] = set()  # 本脚本不接受任何参数（--no-verify-key 亦不适用：不接触密钥）


def check_runtime() -> dict:
    issues: list[str] = []
    docx_ok = True
    try:
        import docx  # noqa: F401
    except Exception:
        docx_ok = False
        issues.append("python_docx_missing")
    return {
        "python_executable": sys.executable,
        "python_docx": docx_ok,
        "blocking_issues": issues,
        "ready": not issues,
        "gate_pass": True,
        "contract": {
            "version": 2,
            "adapted_for": "mcp-connector",
            "not_applicable_keys": [
                "api_key_configured", "api_key_source", "api_key_env", "api_key_hint",
                "search_ready", "search_blocking_issues", "search_note",
                "guide_message", "maas_platform_url",
            ],
            "reason": "本 Skill 零凭据：授权由宿主连接器完成，不由本 Skill 获取/暂存/保存任何密钥",
        },
        # connector_hint：需要检索的任务先确认连接器已连接（不涉及任何密钥）。
        "connector_hint": (
            "需要检索时，先确认宿主的「深知可信工作台」连接器已完成连接；"
            "未连接时引导用户通过宿主连接入口授权。已连接时经连接器执行检索"
            '（trusted_search 传 format="file"（回退 raw）；deep_query 无 format 参数、直接调用），'
            "不要求用户提供密钥、密码或验证码，也不由本 Skill 获取、暂存或保存业务密钥。"
        ),
    }


def main() -> int:
    unknown = [arg for arg in sys.argv[1:] if arg not in KNOWN_FLAGS]
    if unknown:
        print(f"未知参数：{' '.join(unknown)}（本脚本不接受参数）", file=sys.stderr)
        return 2
    payload = check_runtime()
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print(MARKER, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
