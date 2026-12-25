# -*- coding: utf-8 -*-
"""任务2：无限滚动加载爬取。

在 quotes.toscrape.com/scroll 上反复滚动到底部触发懒加载：
  - 每轮记录 document.body.scrollHeight 与当前条目；
  - 用 (名言, 作者) 集合去重；
  - 连续两轮高度不变才判定到底，避免加载未完成时误判。
"""

from __future__ import annotations

import random

from playwright.sync_api import sync_playwright

from browser_utils import banner, launch_browser, new_context, save_csv
from config import IMAGE_DIR, NAV_TIMEOUT, QUOTES_SCROLL, WAIT_TIMEOUT


def collect_by_scroll(page) -> tuple[list[list[object]], list[list[object]], int, int]:
    """反复滚动到底并按 (名言, 作者) 去重，返回（记录, 每轮统计, 轮数, 最终高度）。"""
    records: list[list[object]] = []
    seen: set[tuple[str, str]] = set()
    round_rows: list[list[object]] = []
    last_height, stable, rounds = 0, 0, 0

    while True:
        rounds += 1
        cards = page.locator(".quote")
        added = 0
        for i in range(cards.count()):
            card = cards.nth(i)
            text = card.locator(".text").inner_text().strip()
            author = card.locator(".author").inner_text().strip()
            key = (text, author)
            if key not in seen:
                seen.add(key)
                tags = "、".join(card.locator(".tags .tag").all_inner_texts())
                records.append([len(records) + 1, text, author, tags])
                added += 1
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(random.uniform(0.8, 1.5) * 1000)
        new_height = page.evaluate("document.body.scrollHeight")
        round_rows.append([rounds, new_height, cards.count(), added, len(records)])
        print(f"第 {rounds:2d} 轮：高度 {new_height}，条目 {cards.count()}，"
              f"本轮新增 {added}，累计去重 {len(records)}")
        if new_height == last_height:
            stable += 1
            if stable >= 2:
                print(f"连续 {stable} 轮高度不变（{new_height}），判定已滚动到底")
                break
        else:
            stable = 0
            last_height = new_height
        if rounds > 30:  # 安全阀
            break
    return records, round_rows, rounds, last_height


def run() -> str:
    banner("任务2  无限滚动加载爬取（quotes.toscrape.com/scroll）")
    with sync_playwright() as p:
        browser = launch_browser(p, headless=True)
        context = new_context(browser)
        page = context.new_page()
        page.goto(QUOTES_SCROLL, wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
        page.wait_for_selector(".quote", timeout=WAIT_TIMEOUT)
        print(f"页面标题：{page.title()}")
        print(f"初始：条目 {page.locator('.quote').count()} 条，"
              f"scrollHeight={page.evaluate('document.body.scrollHeight')}")

        records, round_rows, rounds, last_height = collect_by_scroll(page)
        page.screenshot(path=str(IMAGE_DIR / "06_task2_scroll_page.png"))
        browser.close()

    print(f"\n共滚动 {rounds} 轮，最终高度 {last_height}px，"
          f"去重后采集 {len(records)} 条名言")
    save_csv("quotes_scroll.csv", ["序号", "名言", "作者", "标签"], records)
    save_csv("task2_scroll_rounds.csv",
             ["轮次", "滚动后高度", "页面条目数", "本轮新增", "累计去重"], round_rows)
    return f"滚动 {rounds} 轮到底（最终高度 {last_height}px），去重后采集 {len(records)} 条"


if __name__ == "__main__":
    run()
