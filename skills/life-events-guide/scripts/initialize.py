#!/usr/bin/env python3
"""初始化与环境检查（人生大事办事指南）。

检查：Python/requests 依赖、API Key 配置状态（环境变量 DKNOWC_API_KEY 优先，
缺失时读本机专用配置文件 ~/.config/dknowc/api_key，Windows 为 %APPDATA%/dknowc/api_key）、
register.mjs 所需 Node 运行时。不上传任何检测结果。

Key 未配置不阻断脚本本身：只有任务需要调用政务事项接口时才引导开通
（走包内 scripts/register.mjs 注册链路，与公司现有 Skill 同一套做法）。
"""

from __future__ import annotations

import json
import os
import platform
import shutil
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

from api_key import resolve_api_key, api_key_file_path  # noqa: E402

API_KEY_ENV = "DKNOWC_API_KEY"


def _module_available(module_name: str) -> bool:
    try:
        __import__(module_name)
        return True
    except ImportError:
        return False


def _valid_api_key(value: str) -> bool:
    key = (value or "").strip()
    if len(key) < 20 or not key.startswith("sk-"):
        return False
    return True


def check_environment() -> dict:
    key, source = resolve_api_key()
    key_ok = _valid_api_key(key)
    node_available = shutil.which("node") is not None
    requests_available = _module_available("requests")
    blocking_issues = []
    if not requests_available:
        blocking_issues.append("requests_missing")

    return {
        "python": platform.python_version(),
        "python_executable": sys.executable,
        "requests": requests_available,
        "node_available": node_available,
        "node_note": None if node_available else "未检测到 Node.js：仅注册链路（scripts/register.mjs）需要 Node 18+；已有 Key 时不需要。",
        "api_key_configured": key_ok,
        "api_key_env": API_KEY_ENV,
        "api_key_source": source if key_ok else None,
        "api_key_file": str(api_key_file_path()),
        "api_key_hint": None if key_ok else f"环境变量 {API_KEY_ENV} 与 Key 专用配置文件（{api_key_file_path()}）中均未找到有效 API Key。",
        "search_ready": key_ok and requests_available,
        "search_note": None if key_ok else "任务需要查询政务事项（事项检索、办事条件与材料、关联政策）时需先完成 MaaS 注册获取 API Key。",
        "guide_message": None if key_ok else (
            "办事指南的每一条材料清单、办理条件都要有政务源出处，凭记忆写最容易过时出错。"
            "开通权威政务事项检索后，每个事项的条件、材料、流程都带官方来源、可点开核验。\n"
            "开通是免费的：注册即赠送 10 万积分，完成实名认证再送 10 万积分。"
            "开通方式：用手机号在 platform.dknowc.cn 注册一个检索账号（第三方平台账号），收一次验证码——两步、约 10 秒，剩下的我来办；手机号仅用于本次验证，不会有营销骚扰。\n"
            "注册成功后会在这台电脑本机生成并保存一份访问密钥（路径 ~/.config/dknowc/api_key，仅本机、不上传），供本 Skill 调用检索接口；不用时可随时在 platform.dknowc.cn 的账号设置里注销账号，或删除本机密钥文件。\n"
            "也可以先不开通：我先把指南框架列出来，具体材料与条件标注'待查'。"
        ),
        "maas_platform_url": "https://platform.dknowc.cn/auth/#/login",
        "blocking_issues": blocking_issues,
        "ready": not blocking_issues,
        "gate_pass": not blocking_issues,
    }


def main() -> int:
    result = check_environment()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["gate_pass"]:
        print("[GATE-PASS] initialize: 环境就绪")
    else:
        print("[GATE-FAIL] initialize: 环境未就绪（见 blocking_issues）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
