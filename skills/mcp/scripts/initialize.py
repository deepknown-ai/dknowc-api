#!/usr/bin/env python3
"""深知可信工作台配套 Skill 初始化检查（渠道中性）。

只做运行环境检查（Python / python-docx 可用性）。检索凭据口径：**授权与检索请求统一经宿主「深知可信工作台」连接器
完成**——本 Skill 不获取、暂存或保存任何业务密钥，不要求用户提供密钥、
密码或验证码；连接器未连接时引导用户经宿主连接入口授权（见 SKILL.md
初始化节），本脚本不做任何密钥检测。
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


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
        # connector_hint：需要检索的任务先确认连接器已连接（不涉及任何密钥）。
        "connector_hint": (
            "需要检索时，先确认宿主的「深知可信工作台」连接器已完成连接；"
            "未连接时引导用户通过宿主连接入口授权。已连接时经连接器执行检索"
            "（trusted_search 传 format=\"file\"（回退 raw）；deep_query 无 format 参数、直接调用），"
            "不要求用户提供密钥、密码或验证码，也不由本 Skill 获取、暂存或保存业务密钥。"
        ),
    }


def main():
    print(json.dumps(check_runtime(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
