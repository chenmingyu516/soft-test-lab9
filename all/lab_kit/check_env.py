#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""软件测试实验 0：环境自检（学生本机运行，不占课时）

用法:
    python check_env.py            # 全部检查
    python check_env.py --no-ui    # 跳过 Playwright 检查（实验 8 之前用）

输出: 每行 [PASS]/[FAIL]/[SKIP] 项目 - 版本/详情 -> 修复提示
最后打印汇总，全部 PASS 才算环境就绪。
"""
from __future__ import annotations

import argparse
import importlib
import os
import platform
import shutil
import socket
import subprocess
import sys
import tempfile

MIN_PY = (3, 9)
results = []


def add(status, name, detail, fix=""):
    results.append((status, name, detail, fix))
    line = f"[{status}] {name} - {detail}"
    if status == "FAIL" and fix:
        line += f"\n        修复: {fix}"
    print(line)


def check_python():
    v = sys.version_info
    ver = f"{v.major}.{v.minor}.{v.micro} ({platform.system()} {platform.machine()})"
    if v[:2] < MIN_PY:
        add("FAIL", "Python 版本", ver, "安装 Python 3.9+，Windows 安装时勾选 Add Python to PATH")
    else:
        add("PASS", "Python 版本", ver)


def check_exe(name, fix):
    p = shutil.which(name)
    if p:
        add("PASS", f"命令 {name}", p)
    else:
        add("FAIL", f"命令 {name}", "未找到", fix)
    return p


def check_module(mod, hint_name=None, optional_why=""):
    hint_name = hint_name or mod
    try:
        importlib.import_module(mod)
        try:
            from importlib.metadata import version as _v
            ver = _v(mod)
        except Exception:  # noqa: BLE001
            ver = "ok"
        add("PASS", f"依赖 {hint_name}", str(ver))
        return True
    except Exception as e:  # noqa: BLE001
        if optional_why:
            add("SKIP", f"依赖 {hint_name}", f"未安装（{optional_why} 需要）",
                f"{sys.executable} -m pip install {mod}")
        else:
            add("FAIL", f"依赖 {hint_name}", f"导入失败: {e.__class__.__name__}",
                f"{sys.executable} -m pip install {mod}")
        return False


def check_disk(min_gb=2.0):
    try:
        base = tempfile.gettempdir()
        free = shutil.disk_usage(base).free / (1024 ** 3)
        if free < min_gb:
            add("FAIL", "磁盘空间", f"剩余 {free:.1f} GB", f"清理出至少 {min_gb} GB（压测 CSV 与截图会占空间；实验 8 优先用本机 Chrome/Edge，通常不需下载浏览器）")
        else:
            add("PASS", "磁盘空间", f"剩余 {free:.1f} GB")
    except Exception as e:  # noqa: BLE001
        add("SKIP", "磁盘空间", str(e))


def check_loopback_port(port, label, fix):
    """本机回环端口可用性：实验 5/6/8 要用它起被测服务。"""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        s.bind(("127.0.0.1", port))
        add("PASS", f"本地端口 {port}（{label}）", "可绑定")
    except OSError as e:
        add("FAIL", f"本地端口 {port}（{label}）", f"被占用或受限: {e}", fix)
    finally:
        s.close()


def check_playwright():
    try:
        import playwright  # noqa: F401
    except Exception:
        add("SKIP", "Playwright", "未安装（实验 8 需要）", f"{sys.executable} -m pip install playwright")
        return
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = None
            for ch in ("chrome", "msedge", None):
                try:
                    b = p.chromium.launch(headless=True) if ch is None else p.chromium.launch(headless=True, channel=ch)
                    add("PASS", "可用浏览器", f"{ch or '内置 chromium'} {b.version}")
                    break
                except Exception:  # noqa: BLE001
                    continue
            if b is None:
                raise RuntimeError("chrome/msedge/内置 chromium 都启动失败")
    except Exception as e:  # noqa: BLE001
        msg = str(e).splitlines()[0][:120]
        add("FAIL", "Playwright Chromium", msg,
            f"{sys.executable} -m playwright install chromium   （网络不通时联系任课教师/助教取离线包，走网盘/实验室拷贝）")


def check_git_identity():
    try:
        name = subprocess.run(["git", "config", "user.name"], capture_output=True, text=True).stdout.strip()
        mail = subprocess.run(["git", "config", "user.email"], capture_output=True, text=True).stdout.strip()
        if name and mail:
            add("PASS", "Git 身份", f"{name} <{mail}>")
        else:
            add("FAIL", "Git 身份", "未设置", 'git config --global user.name "你的姓名"  &&  git config --global user.email "你的邮箱"')
    except Exception as e:  # noqa: BLE001
        add("SKIP", "Git 身份", str(e))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-ui", action="store_true", help="跳过 Playwright 检查")
    ap.add_argument("--port", type=int, default=None,
                    help="只检查这一个端口（默认检查 5050/5001/8010 三个）")
    args = ap.parse_args()

    print(f"工作目录: {os.getcwd()}")
    print(f"解释器:   {sys.executable}")
    print("-" * 68)

    check_python()
    check_exe("git", "安装 Git for Windows / 或 macOS 执行 xcode-select --install")
    check_module("pytest")
    check_module("coverage")
    check_module("pytest_cov", "pytest-cov")  # 实验 1/3 的 --cov 依赖它，缺了必 FAIL
    check_module("flask", optional_why="实验 5")
    check_module("requests")
    check_disk()
    if args.port:
        check_loopback_port(args.port, "自定义",
                            f"关掉占用 {args.port} 的程序；或改 lab5/app/api.py 的 port 与 tests 里的 BASE 后同步修改")
    else:
        check_loopback_port(5050, "实验 5",
                            "关掉占用 5050 的程序（macOS 的 AirPlay 接收器会占 5000，与本实验无关）；"
                            "确实要换端口，必须同时改 lab5/app/api.py 的 port 和 lab5/tests/test_api.py 的 BASE")
        check_loopback_port(5001, "实验 6",
                            "关掉占用 5001 的程序；实验 6 的 load.py 顶部 HOST/PORT 与 server.py 必须一致")
        check_loopback_port(8010, "实验 8",
                            "关掉占用 8010 的程序；lab8/server.py 与 test_ui.py 都写死 8010，换端口要两处一起改")
    check_git_identity()
    if not args.no_ui:
        check_playwright()

    print("-" * 68)
    fails = [r for r in results if r[0] == "FAIL"]
    skips = [r for r in results if r[0] == "SKIP"]
    print(f"汇总: PASS {len(results) - len(fails) - len(skips)} / FAIL {len(fails)} / SKIP {len(skips)}")
    if fails:
        print("\n未通过项（逐条修复后重新运行本脚本）:")
        for _, name, detail, fix in fails:
            print(f"  - {name}: {detail}")
            if fix:
                print(f"    {fix}")
        print("\n把上面这段完整输出贴给教师，不要只贴最后一行。")
        return 1
    print("\n环境就绪。请把本段输出提交到实验 0 的作业入口。")
    print("提醒：实验 8（选修）需要本机 Chrome/Edge，或可联网下载 Chromium（约 150MB）；"
          "现在确认好，别到当天才发现。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
