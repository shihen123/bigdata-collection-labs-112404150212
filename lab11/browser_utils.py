# -*- coding: utf-8 -*-
"""实验11 公共工具：日志落盘、检测页解析、上下文创建与 CSV 保存。"""

from __future__ import annotations

import contextlib
import csv
import sys
from pathlib import Path
from typing import Iterator, Sequence

from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

from config import (
    CSV_ENCODING,
    LANGUAGES,
    LOCALE,
    OUTPUT_DIR,
    SCREEN,
    TIMEZONE,
    USER_AGENT,
    VIEWPORT,
    ensure_dirs,
)


class Tee:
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
    ensure_dirs()
    path = OUTPUT_DIR / filename
    with open(path, "w", encoding="utf-8") as f:
        old_stdout = sys.stdout
        sys.stdout = Tee(old_stdout, f)
        try:
            yield path
        finally:
            sys.stdout = old_stdout


def save_csv(filename: str, header: Sequence[str], rows: Sequence[Sequence[object]]) -> Path:
    ensure_dirs()
    path = OUTPUT_DIR / filename
    with open(path, "w", newline="", encoding=CSV_ENCODING) as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def banner(title: str) -> None:
    line = "=" * 66
    print(line)
    print(title)
    print(line)


def parse_bot_tables(page) -> list[dict]:
    """解析 bot.sannysoft.com 的检测表。

    表1（第一张表）：两列（检测项、结果），结果单元格 class 含 passed/failed；
    表2（#fp2）：三列（名称、ok/FAIL/WARN、JSON 详情）。
    返回 [{table, test, result, status}, ...]，status 统一为 通过/失败/警告/未知。
    """
    rows: list[dict] = []
    tables = page.locator("table")
    for ti in range(tables.count()):
        table = tables.nth(ti)
        if ti not in (0, 1):
            continue
        trs = table.locator("tr")
        for ri in range(trs.count()):
            tr = trs.nth(ri)
            tds = tr.locator("td")
            n = tds.count()
            if n == 0:
                continue  # 表头
            if ti == 0 and n >= 2:
                test = " ".join(tds.nth(0).inner_text().split())
                result = " ".join(tds.nth(1).inner_text().split())
                cls = tds.nth(1).get_attribute("class") or ""
                status = "失败" if "failed" in cls else ("通过" if "passed" in cls else "未知")
                rows.append({"table": "主检测表", "test": test, "result": result, "status": status})
            elif ti == 1 and n >= 2:
                test = " ".join(tds.nth(0).inner_text().split())
                raw = tds.nth(1).inner_text().strip().lower()
                status = {"ok": "通过", "fail": "失败", "warn": "警告"}.get(raw, raw or "未知")
                result = " ".join(tds.nth(2).inner_text().split())[:120] if n >= 3 else raw
                rows.append({"table": "指纹扫描", "test": test, "result": result, "status": status})
    return rows


def summarize_rows(rows: list[dict]) -> dict:
    """统计两张检测表的通过 / 失败 / 警告数量。"""
    out = {}
    for table in ("主检测表", "指纹扫描"):
        part = [r for r in rows if r["table"] == table]
        out[table] = {
            "total": len(part),
            "通过": sum(1 for r in part if r["status"] == "通过"),
            "失败": sum(1 for r in part if r["status"] == "失败"),
            "警告": sum(1 for r in part if r["status"] == "警告"),
        }
    return out


def print_rows(rows: list[dict], detail_table1: bool = True) -> None:
    """打印主检测表全部行；指纹扫描表打印汇总与未通过项。"""
    main = [r for r in rows if r["table"] == "主检测表"]
    scan = [r for r in rows if r["table"] == "指纹扫描"]
    print(f"【主检测表】共 {len(main)} 项")
    for r in main:
        print(f"  {r['test']:<28} -> {r['result']:<48} [{r['status']}]")
    passed = sum(1 for r in scan if r["status"] == "通过")
    failed = sum(1 for r in scan if r["status"] == "失败")
    warned = sum(1 for r in scan if r["status"] == "警告")
    print(f"【指纹扫描】共 {len(scan)} 项：通过 {passed}，失败 {failed}，警告 {warned}")
    if detail_table1:
        for r in scan:
            if r["status"] != "通过":
                print(f"  {r['test']} -> {r['status']}")
    for label in ("主检测表", "指纹扫描"):
        s = summarize_rows(rows)[label]
        print(f"统计  {label}：通过 {s['通过']} / 失败 {s['失败']} / 警告 {s['警告']}")


def bot_info(page) -> dict:
    """读取当前页面的关键指纹字段。"""
    return page.evaluate(
        """() => ({
            webdriver: navigator.webdriver,
            hasOwnWebdriver: Object.prototype.hasOwnProperty.call(navigator, 'webdriver'),
            userAgent: navigator.userAgent,
            language: navigator.language,
            languages: Array.from(navigator.languages),
            platform: navigator.platform,
            plugins: navigator.plugins.length,
            viewport: `${window.innerWidth}x${window.innerHeight}`,
            screen: `${screen.width}x${screen.height}`,
            dpr: window.devicePixelRatio
        })"""
    )


@contextlib.contextmanager
def bot_session(use_stealth: bool = False, headless: bool = False, **context_kwargs):
    """打开一个访问 bot.sannysoft.com 的会话。

    use_stealth=True 时使用 playwright-stealth 2.x 的 Stealth().use_sync(...)
    包裹 sync_playwright()；上下文参数默认使用统一的中文视口。
    """
    options = {"locale": LOCALE, "viewport": VIEWPORT}
    options.update(context_kwargs)
    if use_stealth:
        stealth = Stealth(navigator_languages_override=LANGUAGES)
        with stealth.use_sync(sync_playwright()) as p:
            browser = p.chromium.launch(headless=headless)
            context = browser.new_context(**options)
            page = context.new_page()
            try:
                yield browser, context, page
            finally:
                browser.close()
    else:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            context = browser.new_context(**options)
            page = context.new_page()
            try:
                yield browser, context, page
            finally:
                browser.close()


def goto_bot(page) -> None:
    """打开检测页并等待两张检测表渲染完成。"""
    page.goto("https://bot.sannysoft.com/", wait_until="domcontentloaded", timeout=90_000)
    page.wait_for_selector("table", timeout=45_000)
    page.wait_for_timeout(3500)
