# -*- coding: utf-8 -*-
"""任务4：综合项目实践 —— 带登录态分页采集新书列表。

链路：Stealth 隐身 + storage_state 复用登录态 + 分页 55 页 + 字段对齐
+ 随机延时 + CSV 落盘。表格 13 列：按位置取字段，字段与表头逐列对应。
"""

from __future__ import annotations

import random

from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

from browser_utils import banner, save_csv
from config import (
    IMAGE_DIR,
    LANGUAGES,
    LOCALE,
    NAV_TIMEOUT,
    STATE_FILE,
    TEACHING_BASE,
    VIEWPORT,
    WAIT_TIMEOUT,
)


def cell(row, n: int) -> str:
    """取一行表格第 n 列（从 1 开始）的文本。"""
    return row.locator(f"td:nth-child({n})").inner_text().strip()


def parse_rows(page, page_no: int) -> list[list[object]]:
    """按表头列序解析当前页表格：2书名 3国籍 4作者 5出版年月 6出版社
    7价格 8装帧 9评分 10评价人数 11豆瓣链接 12入库时间。"""
    records: list[list[object]] = []
    rows = page.locator("table tbody tr")
    for i in range(rows.count()):
        r = rows.nth(i)
        link = r.locator("td:nth-child(11) a").get_attribute("href") or ""
        records.append([
            cell(r, 2), cell(r, 3), cell(r, 4), cell(r, 5), cell(r, 6),
            cell(r, 7), cell(r, 8), cell(r, 9), cell(r, 10), link,
            cell(r, 12), page_no,
        ])
    return records


def read_total_pages(page) -> int:
    """从分页栏读取最大页码，站点改版/数据增长时无需写死页数。"""
    nums = page.evaluate(
        """() => Array.from(document.querySelectorAll('.pagination a.page-link'))
                .map(a => parseInt((a.textContent || '').trim(), 10))
                .filter(n => Number.isFinite(n))"""
    )
    return max(nums) if nums else 1


def crawl_books(page) -> tuple[list[list[object]], list[list[object]], int]:
    """带登录态逐页采集，返回（全部记录, 每页统计, 总页数）。"""
    all_data: list[list[object]] = []
    page_stats: list[list[object]] = []
    seen: set[tuple[str, str]] = set()

    page.goto(f"{TEACHING_BASE}/?page=1", wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
    if "/login" in page.url:
        raise RuntimeError("登录态失效：请先运行 task3_login_cookie.py 重新登录保存")
    page.wait_for_selector("table tbody tr", timeout=WAIT_TIMEOUT)
    total_pages = read_total_pages(page)
    print(f"登录态有效，分页栏显示总页数：{total_pages}")
    page.screenshot(path=str(IMAGE_DIR / "14_task4_books_page.png"))

    for page_no in range(1, total_pages + 1):
        page.goto(f"{TEACHING_BASE}/?page={page_no}", wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
        if "/login" in page.url:
            print(f"第 {page_no} 页登录态失效，已重定向到登录页，停止采集")
            break
        page.wait_for_selector("table tbody tr", timeout=WAIT_TIMEOUT)
        records = parse_rows(page, page_no)
        added = 0
        for rec in records:
            key = (rec[0], rec[10])
            if key in seen:
                continue
            seen.add(key)
            all_data.append([len(all_data) + 1] + rec)
            added += 1
        page_stats.append([page_no, len(records), added, len(all_data)])
        if page_no % 5 == 0 or page_no == total_pages:
            print(f"已完成 {page_no:2d}/{total_pages} 页，本页 {len(records)} 条，"
                  f"累计 {len(all_data)} 条")
        # 随机延时 0.8~1.5s，降低请求频率特征
        page.wait_for_timeout(random.uniform(0.8, 1.5) * 1000)
    return all_data, page_stats, total_pages


def run() -> str:
    banner("任务4  综合项目实践：Stealth + 登录态复用 + 分页采集新书列表")
    if not STATE_FILE.exists():
        raise RuntimeError("未找到登录态文件，请先运行任务3生成 output/login_state.json")

    stealth = Stealth(navigator_languages_override=LANGUAGES)
    with stealth.use_sync(sync_playwright()) as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            storage_state=str(STATE_FILE), locale=LOCALE, viewport=VIEWPORT
        )
        page = context.new_page()
        try:
            all_data, page_stats, total_pages = crawl_books(page)
        finally:
            browser.close()

    header = ["序号", "书名", "国籍", "作者", "出版年月", "出版社", "价格",
              "装帧", "评分", "评价人数", "豆瓣链接", "入库时间", "来源页码"]
    path = save_csv("books.csv", header, all_data)
    save_csv("task4_pages.csv", ["页码", "本页条数", "新增条数", "累计条数"], page_stats)
    print(f"\n共采集 {len(all_data)} 条新书记录（{total_pages} 页），"
          f"保存为 {path.name}（{len(header)} 列）")
    return (f"带登录态分页采集 {total_pages} 页，去重后 {len(all_data)} 条、"
            f"{len(header)} 列保存 books.csv")


if __name__ == "__main__":
    run()
