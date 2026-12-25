# -*- coding: utf-8 -*-
"""任务2  启动浏览器并访问页面。

对应实验要求2：启动 Chromium（有头模式）访问百度首页，输出页面标题与
当前 URL，确认“浏览器 Browser — 上下文 BrowserContext — 页面 Page”三层
对象都能正常工作，并保存一张页面截图作为运行证据。
"""

from __future__ import annotations

from playwright.sync_api import sync_playwright

from browser_utils import banner, capture_log, launch_browser
from config import BAIDU_URL, IMAGE_DIR, NAV_TIMEOUT, ensure_dirs


def run() -> str:
    banner("任务2  启动浏览器并访问页面（有头模式）")

    with sync_playwright() as p:
        # headless=False：有头模式，运行时会看到弹出的 Chromium 窗口
        browser = launch_browser(p, headless=False)
        page = browser.new_page()          # 在默认上下文中新建页面
        print(f"浏览器版本：{browser.version}")
        print(f"访问地址  ：{BAIDU_URL}")

        page.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)
        title = page.title()
        url = page.url
        print(f"页面标题：{title}")
        print(f"当前URL ：{url}")
        print(f"页面源码长度：{len(page.content())}")

        shot = IMAGE_DIR / "04_task2_baidu_page.png"
        page.screenshot(path=str(shot))
        print(f"页面截图已保存：{shot.relative_to(IMAGE_DIR.parent)}")
        browser.close()

    print("\n[结论] Browser → BrowserContext → Page 三层对象工作正常。")
    return f"{title} | {url}"


def main() -> None:
    ensure_dirs()
    with capture_log("run_task2.txt"):
        run()


if __name__ == "__main__":
    main()
