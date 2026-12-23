#!/usr/bin/env python3
"""把本次任务产出物复制到用户可见的工作目录（WorkBuddy、豆包等宿主环境）。

产出物默认生成在 skill 安装目录的 official-docs/output/，宿主只向用户展示其
工作区目录中的文件，导致用户看不到交付物。本脚本自动探测宿主工作区，把本次
任务的文件复制过去并输出用户可见路径。

探测分两步：先识别宿主身份（detect_host），再定位该宿主的工作区。

宿主识别：沿父进程链向上读取祖先进程路径（豆包为 DoubaoWork.app、WorkBuddy 为
WorkBuddy.app），环境变量与当前目录作为兜底；识别不出时返回 unknown。

工作区定位（2026-10-28 平台反馈两轮修订后的定稿口径：**锚点优先 + 任务归属核实**）。
目标只有两个可信来源，按序：
  1. --dest 显式指定（用户明确的本次任务目标；同样不得指向 skill 安装目录——
     显式参数不豁免该约束，安装目录排除检查应用于**所有**目标来源）
  2. 锚点 anchor：进程 cwd 所在的**本宿主会话工作区**——进程在哪个会话工作区
     运行就交付到哪，这是"属于本次任务"的最可靠证据（WorkBuddy 时间戳工作区 /
     豆包 chats 会话目录）
**环境变量不再独立作为交付目标**：继承的宿主变量可能指向旧会话，"位于宿主目录
树内"不能证明"属于本次任务"；锚点缺失时宁要 --dest 也不送错会话。
锚点定位不到：need_dest=true（列候选，绝不自动挑选）；宿主未知：不复制，
交付物保留在 skill 输出目录。

任务文件与并发（2026-10-28 平台反馈③）：
  - 源文件必须显式传入（本次任务的产物清单）；不再自动选取 output 目录里
    "唯一的近期文件"——它可能是其他任务留下的产物。
  - 复制用 O_CREAT|O_EXCL 原子占用目标文件名后再写入：两个并发任务同时到达
    时只有一个能占住名字，另一个自动改用"名字 (2)"；失败只清理本次创建的文件。
  - 同名已存在：内容相同跳过（skipped=identical），内容不同自动改名，绝不覆盖。

任何情况下都不会把文件复制到 skill 安装目录自身（含显式 --dest 指向内部时拒绝）。

用法：
  python3 scripts/deliver_outputs.py --run <本次任务 run 目录> <文件1> [文件2 ...] [--dest <目录>]
  python3 scripts/deliver_outputs.py --probe [--run <本次任务 run 目录>]   # 只输出环境证据，不复制文件

交付源口径（2026-12-10 起与内核 1.0.6 对齐）：检索链产物由 render_trace_html.py --run 生成在会话
run 目录内，交付源只认该目录；公文链因脚本强制 official-docs/output 目录布局，保留为**显式兼容例外**
（结果里标 legacy_source=true，不隐藏）。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from run_paths import RunPathError, resolve_run_dir

SKILL_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = SKILL_ROOT / "official-docs" / "output"
# 只交付面向用户的最终产物；带角标的正文 Markdown 是内部中间文件
ALLOWED_DELIVERY_SUFFIXES = (".html", ".htm", ".docx")

# WorkBuddy 任务工作区目录名：YYYY-MM-DD-HH-MM-SS
WORKBUDDY_DIR_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2}$")

# 豆包宿主工作区：~/DoubaoWork/chats/<日期>/<会话>/
DOUBAO_CHATS_DIR = Path.home() / "DoubaoWork" / "chats"

# 宿主身份关键词（小写匹配，用于祖先进程可执行路径）
HOST_PROCESS_MARKERS = {
    "doubao": ("doubaowork", "doubao"),
    "workbuddy": ("workbuddy",),
}

# 宿主注入的工作区环境变量：只认这些明确命名的变量，不扫描整个环境——
# PWD/OLDPWD 等含路径的变量会因上一次 cd 的位置造成误判。
HOST_ENV_VARS = (
    "WORKBUDDY_WORKSPACE",
    "WORKBUDDY_WORKDIR",
    "WORKBUDDY_PROJECT_DIR",
    "WORKBUDDY_HOME",
    # WorkBuddy 实际注入的权威环境标识是 CODEBUDDY_HOST
    # （值如 workbuddy-desktop）与 WORKBUDDY_PRODUCT_NAME（值 WorkBuddy）——
    # 此前只查 WORKBUDDY_* 前缀，在 WorkBuddy 下必然识别失败、每次任务都要 --dest。
    "CODEBUDDY_HOST",
    "WORKBUDDY_PRODUCT_NAME",
    "DOUBAO_WORKSPACE",
    "DOUBAO_WORKDIR",
    "DOUBAO_CHAT_DIR",
    "DOUBAO_SESSION_DIR",
    "DOUBAO_HOME",
)


def ancestor_executable_paths(max_depth: int = 10) -> list[str]:
    """沿父进程链向上收集各进程的可执行文件路径，用于识别宿主 App。

    只取可执行路径、不取命令行参数：agent 执行的命令文本里可能出现宿主名
    （例如调试命令里带 ~/WorkBuddy 路径），用整条命令行做关键词匹配会被污染。
    本脚本曾因探测代码自身含 "workbuddy" 字面量，把
    Cherry Studio 环境误判为 WorkBuddy。

    豆包桌面版的进程路径含 DoubaoWork.app，WorkBuddy 含 WorkBuddy.app；
    宿主沙箱可能截断进程树，取到多少算多少。
    """
    paths: list[str] = []
    pid = os.getppid()
    for _ in range(max_depth):
        if pid <= 1:
            break
        try:
            proc = subprocess.run(
                ["ps", "-o", "ppid=,comm=", "-p", str(pid)],
                capture_output=True, text=True, timeout=3,
            )
        except (OSError, subprocess.SubprocessError):
            break
        line = proc.stdout.strip()
        if not line:
            break
        parts = line.split(None, 1)
        if len(parts) < 2:
            break
        ppid_text, executable = parts
        paths.append(executable)
        try:
            pid = int(ppid_text)
        except ValueError:
            break
    return paths


def detect_host() -> tuple[str, str, list[str]]:
    """识别当前宿主环境及判定依据。

    返回（宿主标识 workbuddy/doubao/unknown, 依据, 祖先进程可执行路径链）。
    依据优先级：可执行路径链 → 宿主环境变量 → 当前目录。识别不出时返回 unknown，
    此时不猜测宿主、不使用任何宿主工作区兜底。
    """
    executables = ancestor_executable_paths()
    executable_blob = " ".join(executables).lower()
    for host, markers in HOST_PROCESS_MARKERS.items():
        if any(marker in executable_blob for marker in markers):
            return host, "ancestor-executable", executables

    for key in HOST_ENV_VARS:
        value = os.environ.get(key, "").strip()
        if value:
            if key == "CODEBUDDY_HOST":
                # CODEBUDDY_HOST 的值是权威宿主标识（如 workbuddy-desktop）；值不含
                # workbuddy 时不据此判定，继续看其他变量
                if "workbuddy" in value.lower():
                    return "workbuddy", f"env:{key}={value}", executables
                continue
            host = "doubao" if "doubao" in key.lower() else "workbuddy"
            return host, f"env:{key}", executables

    cwd = Path.cwd().resolve()
    doubao_root = DOUBAO_CHATS_DIR.parent
    if cwd == doubao_root or doubao_root in cwd.parents:
        return "doubao", "cwd", executables
    if cwd_workbuddy_workspace() is not None:
        return "workbuddy", "cwd", executables

    return "unknown", "none", executables


def cwd_doubao_chat() -> Path | None:
    """当前目录所在的豆包会话目录；不在会话目录内返回 None。

    路径形如 ~/DoubaoWork/chats/<日期>/<会话>（会话目录下可能还有子目录）。
    """
    root = DOUBAO_CHATS_DIR.resolve()
    if not root.is_dir():
        return None
    cwd = Path.cwd().resolve()
    for candidate in (cwd, *cwd.parents):
        try:
            parts = candidate.relative_to(root).parts
        except ValueError:
            continue
        # 相对 chats 的前两段即 <日期>/<会话>
        if len(parts) >= 2:
            chat = root / parts[0] / parts[1]
            return chat if chat.is_dir() else None
    return None


def doubao_chat_dir() -> tuple[Path | None, list[str]]:
    """豆包宿主当前会话目录：只认"当前目录所在的会话"，不做任何猜测。

    进程在哪运行就交付到哪（与 WorkBuddy 分支同理、并发最可靠）。
    定位不到时返回 (None, 最近活跃候选名单)——候选仅供 --dest 参考，
    **绝不自动挑选**（2026-10-28 豆包平台安全反馈：按 mtime 选"最近活跃会话"
    可能把本次产物交付到其他并发会话）。
    """
    cwd_chat = cwd_doubao_chat()
    if cwd_chat is not None:
        return cwd_chat, []

    if not DOUBAO_CHATS_DIR.is_dir():
        return None, []
    chats = [
        chat
        for day in DOUBAO_CHATS_DIR.iterdir()
        if day.is_dir()
        for chat in day.iterdir()
        if chat.is_dir() and not chat.name.startswith(".")
    ]
    if not chats:
        return None, []
    # 候选仅按 mtime 排序用于展示，帮助 --dest 挑选；不作为自动交付目标
    chats.sort(key=lambda d: d.stat().st_mtime, reverse=True)
    names = [f"{chat.parent.name}/{chat.name}" for chat in chats[:5]]
    return None, names


def workbuddy_workspaces() -> list[Path]:
    """返回 ~/WorkBuddy/ 下全部时间戳工作区，按目录名从新到旧排序。

    目录名形如 2026-08-29-16-28-53，字典序即时间序（新工作区刚创建、
    尚无文件写入时 mtime 不可靠，按目录名排序最可靠）。
    """
    root = Path.home() / "WorkBuddy"
    if not root.is_dir():
        return []
    candidates = [
        d for d in root.iterdir()
        if d.is_dir() and WORKBUDDY_DIR_PATTERN.match(d.name)
    ]
    return sorted(candidates, key=lambda d: d.name, reverse=True)


def cwd_workbuddy_workspace() -> Path | None:
    """当前目录所在的 WorkBuddy 时间戳工作区；不在任何工作区内返回 None。

    多会话并发时"最新时间戳工作区"可能是别的会话，而进程当前目录是
    宿主为本任务设定的工作位置，优先以其为准。
    """
    root = (Path.home() / "WorkBuddy").resolve()
    cwd = Path.cwd().resolve()
    for parent in (cwd, *cwd.parents):
        if parent.parent == root and WORKBUDDY_DIR_PATTERN.match(parent.name):
            return parent
    return None


def in_skill_tree(path: Path) -> bool:
    """路径是否等于 skill 目录或位于其内部。"""
    return path == SKILL_ROOT or SKILL_ROOT in path.parents


def normalize_host_dest(dest: Path) -> Path:
    """宿主工作区目录归一：目标是 WorkBuddy 时间戳工作区根目录时改用其 outputs/。

    宿主只展示工作区 outputs/ 下的文件。模型按规则传
    `--dest <工作区目录>` 后产物落在工作区根目录、用户看不到，模型只好手工 cp
    到 outputs/——而规则明令禁止手工复制。此处直接归一，消除这个死循环。
    """
    if dest.name and WORKBUDDY_DIR_PATTERN.match(dest.name):
        return dest / "outputs"
    return dest


def detect_dest(explicit_dest: str | None, host: str) -> tuple[Path | None, bool, str, bool, list[str]]:
    """探测交付目标目录：显式 --dest 或 cwd 锚点，二者之外一律停止（R2 反馈三）。

    返回（目标目录或 None, 是否宿主环境, 探测来源说明, 是否需要用户补 --dest, 候选工作区名单）。

    任务归属核实（2026-10-28 平台反馈第三处）：环境变量不再独立作为目标——
    继承的 DOUBAO_*/WORKBUDDY_* 变量可能指向旧会话，"位于宿主目录树内"不能证明
    "属于本次任务"；锚点（进程 cwd 所在的本宿主会话工作区）是唯一自动可信的
    归属证据，锚点缺失即 need_dest。安装目录排除检查应用于所有目标来源。
    """
    if explicit_dest:
        raw = Path(explicit_dest).expanduser().resolve()
        dest = normalize_host_dest(raw)
        # 显式 --dest 不豁免"不得向 skill 安装目录交付"（安装目录排除统一应用）
        if in_skill_tree(raw) or in_skill_tree(dest):
            return None, True, "dest-in-skill-tree", True, []
        return dest, True, "explicit", False, []

    if host == "workbuddy":
        # 锚点：当前目录就在某个 WorkBuddy 工作区内——进程在哪运行就交付到哪
        cwd_ws = cwd_workbuddy_workspace()
        if cwd_ws is not None:
            dest = cwd_ws / "outputs"
            if not in_skill_tree(dest):
                return dest, True, f"workbuddy-cwd:{cwd_ws.name}", False, []
        # 锚点缺失：不猜测"最新时间戳工作区"，列候选要求 --dest 显式指定
        workspaces = workbuddy_workspaces()
        return None, False, "workbuddy-unresolved", True, [d.name for d in workspaces[:5]]

    if host == "doubao":
        # 锚点：当前目录所在的豆包会话目录
        chat, doubao_candidates = doubao_chat_dir()
        if chat is not None:
            dest = chat / "outputs" if (chat / "outputs").is_dir() else chat
            if not in_skill_tree(dest):
                return dest, True, f"doubao-chat:{chat.parent.name}/{chat.name}", False, []
        return None, False, "doubao-unresolved", True, doubao_candidates

    # 宿主身份未知：不复制、不要求 --dest，交付物保留在 skill 输出目录
    return None, False, "unknown", False, []


def file_digest(path: Path) -> str:
    """文件内容摘要，用于判断同名文件是否为同一份。"""
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def copy_without_overwrite(src: Path, dest: Path) -> dict:
    """复制文件到目标目录：原子占用目标名，绝不覆盖已有文件，无检查-复制竞态。

    先用 O_CREAT|O_EXCL 原子占住候选文件名，再向占住的文件流式写入——两个并发
    任务同时到达同一名字时只有一个能占住，另一个自动改用"名字 (2)"（2026-10-28
    豆包平台反馈③-5）。写入失败只清理**本次创建**的文件。
    内容相同 → 跳过（skipped=identical）；内容不同 → 换名另存（renamed=true）。
    """
    candidates = [dest / src.name] + [
        dest / f"{src.stem} ({index}){src.suffix}" for index in range(2, 100)
    ]
    first = candidates[0]
    # 首选名已存在且内容相同 → 无需复制（is_symlink 单独判定：断链软链接的
    # exists() 为假，且不顺着链接写；同名目标是目录时视为占用、走换名分支）
    if (first.is_symlink() or first.exists()) and first.is_file() and not first.is_symlink():
        try:
            identical = (
                first.stat().st_size == src.stat().st_size
                and file_digest(first) == file_digest(src)
            )
        except OSError:
            identical = False
        if identical:
            return {
                "copied": True, "source": str(src), "delivered": str(first),
                "delivered_display": str(first), "skipped": "identical",
            }

    claimed: Path | None = None
    fd: int | None = None
    for candidate in candidates:
        if candidate.is_symlink() or candidate.exists():
            continue
        try:
            fd = os.open(candidate, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        except FileExistsError:
            continue  # 并发任务刚占住此名：换下一个
        except OSError as exc:
            return {"copied": False, "source": str(src),
                    "error": f"无法创建目标文件（{exc}）"}
        claimed = candidate
        break
    if claimed is None:
        return {"copied": False, "source": str(src),
                "error": "同名文件过多，无法生成不冲突的文件名"}
    try:
        with os.fdopen(fd, "wb") as out, src.open("rb") as inp:
            shutil.copyfileobj(inp, out, 1024 * 1024)
        fd = None  # fdopen 已接管并关闭
        try:
            stat = src.stat()
            os.utime(claimed, (stat.st_atime, stat.st_mtime))
        except OSError:
            pass
    except OSError as exc:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
        # 磁盘满等：只清理本次占住创建的半成品，不碰其他任务的文件
        try:
            if claimed.is_file() and not claimed.is_symlink():
                claimed.unlink()
        except OSError:
            pass
        return {"copied": False, "source": str(src), "error": str(exc)}
    return {
        "copied": True, "source": str(src), "delivered": str(claimed),
        "delivered_display": str(claimed), "renamed": claimed.name != src.name,
    }


def collect_files(args_files: list[str], run_dir: Path) -> list[Path]:
    """收集本次任务的交付源文件：必须显式传入，不做任何自动选取。

    不再自动挑选 output 目录里"唯一的近期文件"——它可能是其他并行任务留下的
    产物（2026-10-28 平台反馈③-4）。相对路径按 run 目录解析（找不到再回退 skill 根，
    兼容旧命令）；是否允许作为交付源由 main() 统一校验。
    """
    files = []
    for name in args_files:
        p = Path(name).expanduser()
        if p.is_absolute():
            files.append(p.resolve())
            continue
        candidate = (run_dir / p).resolve()
        if candidate.is_file():
            files.append(candidate)
        elif (SKILL_ROOT / p).is_file():
            files.append((SKILL_ROOT / p).resolve())
        else:
            files.append(p.resolve())
    return files


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="复制本次任务产出物到本次任务的宿主会话工作区（cwd 锚点定位，不猜测、不使用环境变量）")
    parser.add_argument("files", nargs="*",
                        help="本次任务的产出物路径（必传，逐个列出；不做自动选取，避免交付其他任务的产物）")
    parser.add_argument("--run",
                        help="本次任务的会话 run 目录（也可用环境变量 DKNOWC_RUN_DIR）；检索链产物必须在该目录内")
    parser.add_argument("--dest", help="宿主工作区目录（探测失败或需要明确指定时使用）")
    parser.add_argument("--probe", action="store_true", help="只输出宿主识别证据，不复制文件")
    args = parser.parse_args()

    # --run：检索链交付源根；不传时看环境变量，两者都没有则报错（不再把 official-docs/output 当默认源）
    run_value = args.run or os.environ.get("DKNOWC_RUN_DIR", "")
    run_dir = None
    run_error = None
    if run_value:
        try:
            run_dir = resolve_run_dir(run_value)
        except RunPathError as exc:
            run_error = str(exc)
    elif not args.probe:
        run_error = "缺少 --run 参数"

    if run_error and not args.probe:
        print(json.dumps({
            "host_env": False, "host": "unknown", "need_run": True,
            "run_dir": None,
            "note": (f"{run_error}。请用 --run <本次任务 run 目录> 或环境变量 DKNOWC_RUN_DIR 指定后重跑；"
                     "检索链报告由 render_trace_html.py --run 生成在该目录内。"),
            "files": [{"copied": False, "error": "缺少有效的 run 目录"}],
        }, ensure_ascii=False, indent=2))
        return 2

    host, host_evidence, ancestor_executables = detect_host()

    if args.probe:
        chat, chat_candidates = doubao_chat_dir()
        cwd = Path.cwd().resolve()
        cwd_workspace = cwd_workbuddy_workspace()
        print(json.dumps({
            "probe": True,
            "run_dir": str(run_dir) if run_dir is not None else None,
            "host": host,
            "host_evidence": host_evidence,
            "ancestor_executables": ancestor_executables,
            "cwd": str(cwd),
            "cwd_in_skill_tree": in_skill_tree(cwd),
            "cwd_workbuddy_workspace": cwd_workspace.name if cwd_workspace else None,
            "workbuddy_workspaces": [d.name for d in workbuddy_workspaces()[:5]],
            "doubao_chats_dir": str(DOUBAO_CHATS_DIR),
            "doubao_chat_active": str(chat) if chat else None,
            "doubao_chat_candidates": chat_candidates,
        }, ensure_ascii=False, indent=2))
        return 0

    dest, host_env, dest_source, need_dest, candidates = detect_dest(args.dest, host)
    files = collect_files(args.files, run_dir)

    results = []
    if need_dest:
        if dest_source == "dest-in-skill-tree":
            note = ("--dest 指向了 skill 安装目录——不得向安装目录交付（显式参数不豁免该约束）。"
                    "请改用本次任务的宿主工作区目录重跑本脚本。")
        else:
            hint = f"（候选：{'、'.join(candidates)}）" if candidates else ""
            note = (f"已识别宿主为 {host}，但未能定位本次任务的工作区{hint}。已停止自动复制——"
                    "不写入其他宿主的工作区，也不写进 skill 目录。"
                    "请用 --dest <本次任务的工作区目录> 重新运行本脚本。")
    elif dest_source == "unknown":
        # 宿主未知（非 WorkBuddy、非豆包）：交付物保留在 skill 输出目录，不复制
        # （不做宿主猜测，用户可自行从 skill output 取文件）
        note = (f"未识别宿主环境（非 WorkBuddy / 豆包），交付物保留在 skill 输出目录 {OUTPUT_DIR}，"
                "不复制到其他位置。")
    elif not files:
        note = (f"未传入产出物路径。请显式传入本次任务的产出物（检索链位于 {run_dir}/，"
                f"公文链位于 {OUTPUT_DIR}/）后重跑；本脚本不自动选取文件，以免把其他任务的产物当作本次交付。")
        results.append({"copied": False, "error": "未传入产出物路径（本脚本不自动选取文件）"})
    else:
        try:
            dest.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            # 目标路径被同名文件占用、权限不足等：给出结构化错误，不抛 traceback
            print(json.dumps({
                "host_env": False, "host": host, "host_evidence": host_evidence,
                "need_dest": True, "dest_source": "dest-unusable",
                "dest": str(dest), "skill_output_dir": str(OUTPUT_DIR),
                "note": (f"无法使用交付目录 {dest}（{exc}）。请确认 --dest 指向一个可用目录后重跑；"
                         "在复制成功前不要向用户交付 skill 内部路径。"),
                "files": [{"copied": False, "error": str(exc)}],
            }, ensure_ascii=False, indent=2))
            return 1
        for src in files:
            if not src.is_file():
                results.append({"copied": False, "source": str(src), "error": "文件不存在"})
                continue
            if src.suffix.lower() not in ALLOWED_DELIVERY_SUFFIXES:
                results.append({
                    "copied": False, "source": str(src),
                    "error": ("内部中间文件不交付：只允许 .html / .docx。"
                              "带角标的正文 Markdown 仅用于装配溯源 JSON，"
                              "不得作为交付物展示或复制。"),
                })
                continue
            resolved = src.resolve()
            source_root = None
            try:
                resolved.relative_to(run_dir)
                source_root = "run"
            except ValueError:
                try:
                    resolved.relative_to(OUTPUT_DIR.resolve())
                    source_root = "legacy-output"
                except ValueError:
                    source_root = None
            if source_root is None:
                results.append({
                    "copied": False, "source": str(src),
                    "error": (f"交付源文件必须位于会话 run 目录 {run_dir}/ 内（检索链），"
                              f"或公文链产物目录 {OUTPUT_DIR}/（显式兼容例外）。"
                              "不得从宿主会话目录或 skill 其它目录直接交付。"),
                })
                continue
            item = copy_without_overwrite(src, dest)
            item["source_root"] = source_root
            if source_root == "legacy-output":
                item["legacy_source"] = True
            results.append(item)
        # note 按实际结果生成：交付失败时不得再写"已复制到宿主工作区"
        # （模型最可能转述的就是这句自然语言）
        failed = [r for r in results if not r.get("copied")]
        if host_env and not failed:
            note = (f"宿主环境（{host} / {dest_source}）：产出物已复制到宿主工作区，向用户展示 delivered 路径。"
                    "同名文件不会被覆盖：内容相同自动跳过（skipped=identical），内容不同自动改名（renamed=true）。"
                    "如该目录不是当前任务工作区，请用 --dest 指定正确目录重跑。")
        elif host_env:
            note = (f"交付未完成：{len(failed)}/{len(results)} 个文件复制失败。"
                    f"失败原因见 files[].error。**不得向用户声称已交付**；"
                    "请按原因处理后重跑（目录不可写、磁盘空间等）。")
        else:
            note = ""

    payload = {
        "host_env": host_env,
        "run_dir": str(run_dir) if run_dir is not None else None,
        "legacy_source_used": any(r.get("legacy_source") for r in results),
        "host": host,
        "host_evidence": host_evidence,
        "need_dest": need_dest,
        "dest_source": dest_source,
        "dest": str(dest) if dest is not None else None,
        "skill_output_dir": str(OUTPUT_DIR),
        "note": note,
        "files": results,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    ok = bool(results) and all(r.get("copied") for r in results)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
