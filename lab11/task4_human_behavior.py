# -*- coding: utf-8 -*-
"""任务4：随机延时、人类行为模拟与综合隐身实践。

实现 random_delay / human_mouse_move / human_scroll / human_type；
使用 Stealth(zh-CN, webgl_vendor=False, chrome_runtime=True) + 手动指纹
+ 随机延时组合访问检测页，验证通过后提取名言数据保存为 CSV。
"""

from __future__ import annotations

import random
import time
from contextlib import contextmanager

from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

from browser_utils import (
    banner,
    bot_info,
    parse_bot_tables,
    save_csv,
    summarize_rows,
)
from config import (
    BAIDU_URL,
    BOT_URL,
    EXTRA_HEADERS,
    IMAGE_DIR,
    LANGUAGES,
    LOCALE,
    NAV_TIMEOUT,
    QUOTES_URL,
    SCREEN,
    TIMEZONE,
    USER_AGENT,
    VIEWPORT,
)


def random_delay(page, lo: float = 1.0, hi: float = 3.0, label: str = "") -> None:
    """在 [lo, hi] 秒内取随机等待时间。"""
    ms = random.uniform(lo, hi) * 1000
    print(f"  [延时] {label} {ms / 1000:.2f}s")
    page.wait_for_timeout(ms)


def human_mouse_move(page) -> None:
    """在视口内随机移动鼠标，steps 取 15~30 模拟加减速轨迹。"""
    x, y = random.randint(100, 900), random.randint(100, 600)
    steps = random.randint(15, 30)
    page.mouse.move(x, y, steps=steps)
    print(f"  [鼠标] 移动到 ({x}, {y})，分 {steps} 步")


def human_scroll(page, times: int = 3) -> None:
    """分段随机滚动，每次间隔 300~900ms。"""
    for _ in range(times):
        delta = random.randint(200, 600)
        page.mouse.wheel(0, delta)
        page.wait_for_timeout(random.randint(300, 900))
        print(f"  [滚动] 向下滚动 {delta}px")


def human_type(locator, text: str) -> None:
    """点击输入框后逐字符输入，字符间隔随机 80~160ms。"""
    locator.click()
    delay = random.uniform(80, 160)
    locator.press_sequentially(text, delay=delay)
    print(f"  [输入] 逐字符输入「{text}」，字符间隔约 {delay:.0f}ms")


@contextmanager
def combined_session():
    """Stealth + 手动指纹 + 有头模式，返回已配置好的页面对象。"""
    stealth = Stealth(
        navigator_languages_override=LANGUAGES,
        webgl_vendor=False,
        chrome_runtime=True,
    )
    with stealth.use_sync(sync_playwright()) as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent=USER_AGENT,
            locale=LOCALE,
            viewport=VIEWPORT,
            screen=SCREEN,
            timezone_id=TIMEZONE,
            extra_http_headers=EXTRA_HEADERS,
        )
        page = context.new_page()
        try:
            yield page
        finally:
            browser.close()


def run() -> str:
    banner("任务4  随机延时与人类行为模拟 + 综合隐身实践")
    start = time.perf_counter()
    with combined_session() as page:
        # 1) 综合配置访问检测页
        print("【4.1 综合隐身配置访问 bot.sannysoft.com】")
        page.goto(BOT_URL, wait_until="commit", timeout=NAV_TIMEOUT)
        page.wait_for_selector("table", timeout=45000)
        page.wait_for_timeout(3500)
        random_delay(page, 1.0, 2.0, "检测页加载后")
        human_mouse_move(page)
        human_scroll(page, 2)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(400)

        info = bot_info(page)
        rows = parse_bot_tables(page)
        stats = summarize_rows(rows)
        print(f"navigator.webdriver：{info['webdriver']}；"
              f"hasOwnProperty('webdriver')：{info['hasOwnWebdriver']}")
        print(f"languages：{info['languages']}；视口：{info['viewport']}；屏幕：{info['screen']}")
        print(f"User-Agent：{info['userAgent']}")
        print(f"主检测表：通过 {stats['主检测表']['通过']} / 失败 {stats['主检测表']['失败']} "
              f"/ 警告 {stats['主检测表']['警告']}")
        for r in rows:
            if r["table"] == "主检测表" and r["status"] != "通过":
                print(f"  失败项：{r['test']} -> {r['result']}")
        print(f"指纹扫描：通过 {stats['指纹扫描']['通过']} / 失败 {stats['指纹扫描']['失败']} "
              f"/ 警告 {stats['指纹扫描']['警告']}")
        page.locator("table").first.screenshot(
            path=str(IMAGE_DIR / "12_task4_bot_combined.png")
        )
        save_csv(
            "task4_detection.csv",
            ["检测表", "检测项", "结果", "状态"],
            [[r["table"], r["test"], r["result"], r["status"]] for r in rows],
        )

        # 2) 综合配置下访问公开数据站并提取数据
        print("\n【4.2 综合配置下访问 quotes.toscrape.com 并提取数据】")
        page.goto(QUOTES_URL, wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
        page.wait_for_selector(".quote", timeout=30000)
        random_delay(page, 1.0, 2.0, "名言页加载后")
        human_mouse_move(page)
        human_scroll(page, 2)

        quotes = page.locator(".quote")
        records: list[list[object]] = []
        for i in range(quotes.count()):
            item = quotes.nth(i)
            text = item.locator(".text").inner_text().strip()
            author = item.locator(".author").inner_text().strip()
            tags = item.locator(".tags .tag").all_inner_texts()
            records.append([len(records) + 1, text, author, "、".join(tags)])
        print(f"提取名言 {len(records)} 条：")
        for rec in records[:3]:
            print(f"  {rec[0]}. {rec[2]} —— {rec[1][:42]}…")
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(300)
        page.screenshot(path=str(IMAGE_DIR / "15_task4_quotes_page.png"))
        save_csv("task4_quotes.csv", ["序号", "名言", "作者", "标签"], records)

        # 3) 人类行为模拟：逐字符输入（百度首页可见输入框 #chat-textarea）
        print("\n【4.3 人类行为模拟：human_type 逐字符输入】")
        page.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)
        page.wait_for_selector("#chat-textarea", timeout=30000)
        random_delay(page, 1.0, 2.0, "百度首页加载后")
        human_mouse_move(page)
        human_type(page.locator("#chat-textarea"), "大数据采集")
        typed = page.locator("#chat-textarea").input_value()
        print(f"输入框当前值：{typed}")

    elapsed = time.perf_counter() - start
    passed = (info["webdriver"] is False
              and stats["主检测表"]["失败"] == 0
              and stats["指纹扫描"]["失败"] == 0)
    print(f"\n综合隐身判定：{'通过' if passed else '未通过'}；"
          f"主检测表失败 {stats['主检测表']['失败']} 项，"
          f"指纹扫描失败 {stats['指纹扫描']['失败']} 项")
    print(f"共提取名言数据 {len(records)} 条，human_type 输入结果：{typed}；综合流程耗时 {elapsed:.1f}s")
    return (f"综合隐身{'通过' if passed else '未通过'}（webdriver={info['webdriver']}，"
            f"主检测失败 {stats['主检测表']['失败']} 项）；提取名言 {len(records)} 条，"
            f"human_type 输入「{typed}」")


if __name__ == "__main__":
    run()
