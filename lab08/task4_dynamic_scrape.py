# -*- coding: utf-8 -*-
"""任务4：动态 JS 渲染页面爬取 + CSV 保存。

4.1 百度图片滚动加载：统计滚动前后满足渲染尺寸（naturalWidth>=200 且
    naturalHeight>=150）的有效大图数量，验证滚动触发懒加载。
4.2 电影列表站 ssr1.scrape.center：等待异步卡片渲染，点击“下一页”翻页；
    翻页后等待首条标题变化，用集合去重，采集全部电影并保存 movies.csv。
"""

from __future__ import annotations

import csv

from playwright.sync_api import sync_playwright

from browser_utils import banner, launch_browser, new_context, save_csv
from config import (
    CSV_ENCODING,
    IMAGE_DIR,
    IMAGE_SEARCH_URL,
    MOVIE_URL,
    NAV_TIMEOUT,
    OUTPUT_DIR,
    WAIT_TIMEOUT,
)


def scroll_baidu_images() -> tuple[int, int]:
    """4.1 百度图片滚动加载：返回（滚动前数量, 滚动后数量）。"""
    print("【4.1 百度图片滚动加载】")
    with sync_playwright() as p:
        browser = launch_browser(p, headless=True)
        context = new_context(browser)
        page = context.new_page()
        page.goto(IMAGE_SEARCH_URL, wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
        page.wait_for_timeout(3000)

        def count_imgs() -> int:
            return page.evaluate(
                """() => Array.from(document.querySelectorAll('img'))
                       .filter(i => i.naturalWidth >= 200 && i.naturalHeight >= 150).length"""
            )

        before = count_imgs()
        print(f"页面标题：{page.title()}")
        print(f"滚动前有效大图：{before} 张")
        stats = [["滚动前", before]]
        for round_no in range(1, 4):
            page.mouse.wheel(0, 1500)
            page.wait_for_timeout(2500)
            current = count_imgs()
            stats.append([f"第 {round_no} 次滚动后", current])
            print(f"第 {round_no} 次滚动后：{current} 张（较滚动前 +{current - before}）")

        after = count_imgs()
        print(f"滚动前 {before} 张，滚动后 {after} 张，增量 {after - before} 张")
        page.screenshot(path=str(IMAGE_DIR / "11_task4_scroll_page.png"))
        save_csv("task4_scroll.csv", ["阶段", "有效大图数量"], stats)
        browser.close()
    return before, after


def parse_card(card, page_no: int, seq: int) -> dict:
    """解析一张 .el-card 卡片：标题、类型、地区、时长、上映时间、评分、链接。"""
    name = card.locator("h2").inner_text().strip()
    score = card.locator("p.score").inner_text().strip() if card.locator("p.score").count() else ""
    categories = card.locator(".categories button").all_inner_texts()
    infos = card.locator(".info").all_inner_texts()
    region, duration = "", ""
    if infos:
        parts = [x.strip() for x in infos[0].split("/")]
        region = parts[0]
        duration = parts[1] if len(parts) > 1 else ""
    release = infos[1].replace("上映", "").strip() if len(infos) > 1 else ""
    href = card.locator("a.name").get_attribute("href") or ""
    return {
        "序号": seq,
        "书名": name,
        "类型": "/".join(categories),
        "地区": region,
        "上映时间": release,
        "时长": duration,
        "评分": score,
        "详情链接": f"https://ssr1.scrape.center{href}" if href.startswith("/") else href,
        "页码": page_no,
    }


def crawl_pages(page, page_stats: list[list[object]]) -> list[dict]:
    """从第 1 页开始点击“下一页”，按首条标题变化等待翻页，用集合去重。"""
    movies: list[dict] = []
    seen: set[str] = set()
    page_no = 1
    while True:
        page.wait_for_selector(".el-card h2", timeout=WAIT_TIMEOUT)
        cards = page.locator(".el-card")
        added = 0
        for i in range(cards.count()):
            record = parse_card(cards.nth(i), page_no, 0)
            if not record["书名"] or record["书名"] in seen:
                continue
            seen.add(record["书名"])
            record["序号"] = len(movies) + 1
            movies.append(record)
            added += 1
        page_stats.append([page_no, cards.count(), added, len(movies)])
        print(f"第 {page_no:2d} 页：卡片 {cards.count()} 张，新增 {added} 条，累计 {len(movies)} 条")

        nxt = page.locator(".el-pagination .btn-next")
        if nxt.count() == 0 or not nxt.is_enabled():
            print("下一页按钮不存在或不可用，翻页终止")
            break
        first = page.locator(".el-card h2").first.inner_text().strip()
        nxt.click()
        # 关键：等首条标题变化，而不是只等 .el-card（元素一直存在）
        page.wait_for_function(
            "prev => { const el = document.querySelector('.el-card h2');"
            " return el && el.innerText.trim() !== prev; }",
            arg=first,
            timeout=15000,
        )
        page_no += 1
        if page_no > 20:  # 安全阀，防止异常情况下死循环
            break
    return movies


def scrape_movies() -> list[dict]:
    """4.2 点击翻页采集全部电影，返回去重后的记录列表。"""
    print("\n【4.2 电影列表站增量爬取与 CSV 保存】")
    page_stats: list[list[object]] = []

    with sync_playwright() as p:
        browser = launch_browser(p, headless=True)
        context = new_context(browser)
        page = context.new_page()
        page.goto(MOVIE_URL, wait_until="networkidle", timeout=NAV_TIMEOUT)
        page.wait_for_selector(".el-card h2", timeout=20000)
        page.screenshot(path=str(IMAGE_DIR / "15_task4_movies_page.png"))
        print(f"站点标题：{page.title()}")
        movies = crawl_pages(page, page_stats)
        browser.close()

    header = ["序号", "书名", "类型", "地区", "上映时间", "时长", "评分", "详情链接", "页码"]
    path = save_csv("movies.csv", header, [[m[k] for k in header] for m in movies])
    save_csv("task4_movies_pages.csv", ["页码", "卡片数", "新增条数", "累计条数"], page_stats)
    print(f"共采集 {len(movies)} 条，去重后重复 0 条，已保存 {path.name}")
    return movies


def run() -> str:
    banner("任务4  动态 JS 渲染页面爬取 + CSV 保存")
    before, after = scroll_baidu_images()
    movies = scrape_movies()
    with open(OUTPUT_DIR / "movies.csv", newline="", encoding=CSV_ENCODING) as f:
        rows = list(csv.reader(f))
    print(f"movies.csv 校验：{len(rows) - 1} 条数据 × {len(rows[0])} 列")
    return f"百度图片滚动加载 {before}→{after} 张；电影站翻页采集 {len(movies)} 条保存 movies.csv"


if __name__ == "__main__":
    run()
