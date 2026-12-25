# -*- coding: utf-8 -*-
"""实验8 公共工具：日志落盘、浏览器/上下文创建、CSV 保存。"""

from __future__ import annotations

import contextlib
import csv
import sys
from pathlib import Path
from typing import Iterator, Sequence

from config import (
    CSV_ENCODING,
    LOCALE,
    OUTPUT_DIR,
    VIEWPORT,
    ensure_dirs,
)


class Tee:
    """把标准输出同时写入控制台与日志文件。"""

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
    """启动 Chromium。调试时可传 headless=False 观察页面。"""
    return p.chromium.launch(headless=headless)


def new_context(browser, **kwargs):
    """创建带中文语言与统一视口的 BrowserContext。"""
    options = {"locale": LOCALE, "viewport": VIEWPORT}
    options.update(kwargs)
    return browser.new_context(**options)


def save_csv(filename: str, header: Sequence[str], rows: Sequence[Sequence[object]]) -> Path:
    """按 utf-8-sig 保存 CSV 到 output/，返回文件路径。"""
    ensure_dirs()
    path = OUTPUT_DIR / filename
    with open(path, "w", newline="", encoding=CSV_ENCODING) as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def banner(title: str) -> None:
    """打印统一格式的分隔标题。"""
    line = "=" * 66
    print(line)
    print(title)
    print(line)
