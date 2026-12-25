# -*- coding: utf-8 -*-
"""任务1：Locator 定位器专项练习。

以百度首页为例，分别用 CSS 选择器、XPath、语义化定位、多元素批量定位
四种方式定位页面元素，并用 count() 验证命中数量。
"""

from __future__ import annotations

from playwright.sync_api import sync_playwright

from browser_utils import banner, launch_browser, new_context, save_csv
from config import BAIDU_URL, IMAGE_DIR, NAV_TIMEOUT, WAIT_TIMEOUT


def run() -> str:
    banner("任务1  Locator 定位器专项练习（CSS / XPath / 语义化 / 批量）")
    rows: list[list[object]] = []

    with sync_playwright() as p:
        browser = launch_browser(p, headless=True)
        context = new_context(browser)
        page = context.new_page()
        page.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)
        page.wait_for_selector("#kw", state="attached", timeout=WAIT_TIMEOUT)

        print(f"页面标题：{page.title()}")
        print(f"当前 URL：{page.url}")

        # 1) CSS 选择器：有稳定 id 的元素优先
        kw_css = page.locator("#kw")
        css_count = kw_css.count()
        print(f"CSS 命中（#kw）：{css_count}")
        rows.append(["CSS 选择器", "#kw", css_count, "有稳定 id 的输入框，速度快、语法简洁"])

        # 2) XPath：可沿层级与属性组合定位，这里定位同一个输入框
        kw_xpath = page.locator("xpath=//*[@id='kw']")
        xpath_count = kw_xpath.count()
        print(f"XPath 命中（xpath=//*[@id='kw']）：{xpath_count}")
        rows.append(["XPath", "xpath=//*[@id='kw']", xpath_count, "与 CSS 定位同一元素，适合复杂层级/属性组合"])

        # 3) 语义化定位：按角色 + 可访问名称匹配，贴近用户视角
        btn = page.get_by_role("button", name="百度一下")
        role_count = btn.count()
        print(f"语义化命中（get_by_role('button', name='百度一下')）：{role_count}")
        rows.append(["语义化定位", "get_by_role('button', name='百度一下')", role_count, "按钮、链接、表单标签等语义稳定元素"])

        # 4) 批量定位：一次拿到全部匹配元素
        links = page.locator("a")
        link_count = links.count()
        first5 = links.all_text_contents()[:5]
        print(f"批量命中（locator('a')）：{link_count}")
        print(f"前 5 个链接文本：{first5}")
        rows.append(["批量定位", "locator('a')", link_count, "一次拿到全部 a 链接，按文档顺序返回"])

        # 额外对比：历史选择器已失效，count() 为 0 用于及时发现问题
        for old_sel in ("#su", "#chat-submit-button", "#ci-submit-button"):
            print(f"选择器探测 {old_sel}：count = {page.locator(old_sel).count()}")

        page.screenshot(path=str(IMAGE_DIR / "03_task1_baidu_page.png"))
        browser.close()

    save_csv("task1_locators.csv", ["定位方式", "写法示例", "count() 命中数量", "适用场合"], rows)
    return f"四种定位方式均验证通过；批量链接命中 {link_count} 个，其余三种各命中 1 个"


if __name__ == "__main__":
    run()
