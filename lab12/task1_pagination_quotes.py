# -*- coding: utf-8 -*-
"""任务1：分页翻页爬取（点击“下一页” + URL 地址规律）。

在 quotes.toscrape.com 上分别用两种方式翻页：
  方式一：点击 li.next a，按钮不存在（count()==0）时终止；
  方式二：按 /page/N/ 地址规律访问 1~10 页。
最后核对两种方式采集的 100 条名言是否一致。
"""

from __future__ import annotations

from playwright.sync_api import sync_playwright

from browser_utils import banner, launch_browser, new_context, save_csv
from config import IMAGE_DIR, NAV_TIMEOUT, QUOTES_BASE, WAIT_TIMEOUT


def read_page(page, page_no: int) -> list[list[object]]:
    """读取当前页全部 .quote 卡片，返回 [页码, 序号, 名言, 作者, 标签]。"""
    records = []
    cards = page.locator(".quote")
    for i in range(cards.count()):
        card = cards.nth(i)
        text = card.locator(".text").inner_text().strip()
        author = card.locator(".author").inner_text().strip()
        tags = card.locator(".tags .tag").all_inner_texts()
        records.append([page_no, i + 1, text, author, "、".join(tags)])
    return records


def crawl_by_click(page) -> list[list[object]]:
    """方式一：点击“下一页”直到 li.next a 不存在。"""
    print("\n【方式一：点击 Next 翻页】")
    page.goto(f"{QUOTES_BASE}/", wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
    page.wait_for_selector(".quote", timeout=WAIT_TIMEOUT)
    records: list[list[object]] = []
    page_no = 1
    while True:
        page_records = read_page(page, page_no)
        records.extend(page_records)
        print(f"第 {page_no:2d} 页：{len(page_records)} 条，累计 {len(records)} 条")
        nxt = page.locator("li.next a")
        if nxt.count() == 0:
            print(f"第 {page_no} 页后 li.next a 数量为 0，翻页终止")
            break
        nxt.first.click()
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_selector(".quote", timeout=WAIT_TIMEOUT)
        page_no += 1
        if page_no > 20:  # 安全阀
            break
    return records


def crawl_by_url(page) -> tuple[list[list[object]], list[list[object]]]:
    """方式二：按 /page/N/ 地址规律访问第 1~10 页。"""
    print("\n【方式二：URL 地址规律翻页 /page/N/】")
    records: list[list[object]] = []
    page_rows: list[list[object]] = []
    for n in range(1, 11):
        page.goto(f"{QUOTES_BASE}/page/{n}/", wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
        page.wait_for_selector(".quote", timeout=WAIT_TIMEOUT)
        page_records = read_page(page, n)
        records.extend(page_records)
        page_rows.append([n, len(page_records), len(records)])
        print(f"第 {n:2d} 页（/page/{n}/）：{len(page_records)} 条，累计 {len(records)} 条")
    return records, page_rows


def run() -> str:
    banner("任务1  分页翻页爬取（点击 Next 与 URL 规律）")
    with sync_playwright() as p:
        browser = launch_browser(p, headless=True)
        context = new_context(browser)
        page = context.new_page()

        click_records = crawl_by_click(page)
        url_records, page_rows = crawl_by_url(page)

        # 回到第 1 页保存真实页面截图
        page.goto(f"{QUOTES_BASE}/", wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
        page.wait_for_selector(".quote", timeout=WAIT_TIMEOUT)
        page.screenshot(path=str(IMAGE_DIR / "03_task1_quotes_page.png"))
        browser.close()

    click_keys = {(r[2], r[3]) for r in click_records}
    url_keys = {(r[2], r[3]) for r in url_records}
    same = click_keys == url_keys
    print(f"\n点击翻页：{len(click_records)} 条（去重 {len(click_keys)} 条）；"
          f"URL 规律：{len(url_records)} 条（去重 {len(url_keys)} 条）")
    print(f"两种方式结果集合一致：{same}")

    save_csv("quotes_next.csv", ["页码", "页内序号", "名言", "作者", "标签"], click_records)
    save_csv("task1_url_pattern.csv", ["页码", "本页条数", "累计条数"], page_rows)
    save_csv(
        "task1_compare.csv",
        ["翻页方式", "页数", "采集条数", "去重后条数", "与另一方式一致"],
        [
            ["点击 Next", 10, len(click_records), len(click_keys), same],
            ["URL 地址规律 /page/N/", 10, len(url_records), len(url_keys), same],
        ],
    )
    return (f"点击翻页与 URL 规律各 10 页 100 条，去重后 100 条，"
            f"两种方式结果一致={same}")


if __name__ == "__main__":
    run()
