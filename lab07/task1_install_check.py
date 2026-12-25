# -*- coding: utf-8 -*-
"""任务1  Playwright 安装与浏览器内核检查。

对应实验要求1：完成 Playwright 的安装与配置，下载 Chromium 浏览器内核。
本脚本不重复执行耗时的下载，而是核对当前解释器中的包版本、内核目录、
playwright install --list 输出，并实际启动一次 Chromium 证明内核可用。

安装命令（本次实验实际执行）：
    python -m pip install playwright -i https://pypi.tuna.tsinghua.edu.cn/simple
    $env:PLAYWRIGHT_BROWSERS_PATH = "D:\\ms-playwright"
    $env:PLAYWRIGHT_DOWNLOAD_HOST = "https://npmmirror.com/mirrors/playwright"
    python -m playwright install chromium
"""

from __future__ import annotations

import importlib.metadata as metadata
import os
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from browser_utils import banner, capture_log
from config import BROWSERS_PATH, ensure_dirs


def run() -> str:
    banner("任务1  Playwright 安装与浏览器内核检查")

    pw_version = metadata.version("playwright")
    print(f"Python 解释器   : {sys.executable}")
    print(f"Python 版本     : {sys.version.split()[0]}")
    print(f"playwright 版本 : {pw_version}")

    browsers_dir = Path(BROWSERS_PATH)
    print(f"内核目录        : {browsers_dir}")
    print(f"内核目录存在    : {browsers_dir.exists()}")

    # 1) 列出内核目录中实际下载的组件
    print("\n内核目录内容：")
    if browsers_dir.exists():
        for child in sorted(browsers_dir.iterdir()):
            if child.is_dir() and not child.name.startswith("."):
                print(f"  - {child.name}")

    # 2) 用官方命令复核已安装内核（与任务1 要求“列出已装内核”一致）
    print("\nplaywright install --list 输出：")
    result = subprocess.run(
        [sys.executable, "-m", "playwright", "install", "--list"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    for line in (result.stdout or result.stderr).strip().splitlines():
        print("  " + line)

    # 3) 实际启动一次 Chromium，确认可执行文件存在且能正常拉起
    with sync_playwright() as p:
        exe_path = p.chromium.executable_path
        print(f"\nChromium 可执行文件：{exe_path}")
        print(f"可执行文件存在      ：{Path(exe_path).exists()}")
        browser = p.chromium.launch(headless=True)
        print(f"Chromium 实际版本   ：{browser.version}")
        browser.close()

    print("\n[结论] Playwright 包与 Chromium 内核均已就绪，可执行文件可正常启动。")
    return f"playwright {pw_version} / Chromium {browser.version}"


def main() -> None:
    ensure_dirs()
    with capture_log("run_task1.txt"):
        run()


if __name__ == "__main__":
    main()
