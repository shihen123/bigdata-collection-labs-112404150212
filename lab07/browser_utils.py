# -*- coding: utf-8 -*-
"""实验7 公共工具：浏览器启动、上下文创建、控制台日志落盘。

所有任务脚本共用这里的 launch_browser() / new_context()，保证浏览器内核
路径、语言、视口等参数一致；capture_log() 把真实控制台输出同时写入
output/run_*.txt，供报告截图与复核使用。
"""

from __future__ import annotations

import contextlib
import sys
from pathlib import Path
from typing import Iterator

from config import (
    BAIDU_URL,
    IMAGE_DIR,
    LOCALE,
    NAV_TIMEOUT,
    OUTPUT_DIR,
    VIEWPORT,
    ensure_dirs,
)


class Tee:
    """把写到标准输出的内容同时复制到日志文件。"""

    def __init__(self, *streams):
        self.streams = streams

    def write(self, data: str) -> int:
        for stream in self.streams:
            stream.write(data)
        return len(data)

    def flush(self) -> None:
        for stream in self.streams:
            stream.flush()


@contextlib.contextmanager
def capture_log(filename: str) -> Iterator[Path]:
    """在 with 块内把 print() 输出同步写入 output/<filename>。"""
    ensure_dirs()
    path = OUTPUT_DIR / filename
    with open(path, "w", encoding="utf-8") as f:
        old_stdout = sys.stdout
        sys.stdout = Tee(old_stdout, f)
        try:
            yield path
        finally:
            sys.stdout = old_stdout


def launch_browser(p, headless: bool = True):
    """启动 Chromium；headless=False 时显示浏览器窗口（有头模式）。"""
    return p.chromium.launch(headless=headless)


def new_context(browser, **kwargs):
    """创建带中文语言与统一视口的 BrowserContext。"""
    options = {"locale": LOCALE, "viewport": VIEWPORT}
    options.update(kwargs)
    return browser.new_context(**options)


def goto_baidu(page):
    """访问百度首页并返回页面标题与当前 URL。"""
    page.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)
    return page.title(), page.url


def banner(title: str) -> None:
    """打印统一格式的任务分隔标题。"""
    line = "=" * 66
    print(line)
    print(title)
    print(line)
