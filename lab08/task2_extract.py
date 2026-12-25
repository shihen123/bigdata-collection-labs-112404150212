# -*- coding: utf-8 -*-
"""任务2：内容提取专项练习。

以百度首页为例，练习三类提取方法：
  文本：inner_text / text_content
  属性：get_attribute
  批量：all_text_contents / evaluate_all
"""

from __future__ import annotations

from playwright.sync_api import sync_playwright

from browser_utils import banner, launch_browser, new_context, save_csv
from config import BAIDU_URL, NAV_TIMEOUT, WAIT_TIMEOUT


def run() -> str:
    banner("任务2  内容提取专项练习（文本 / 属性 / 批量）")
    rows: list[list[object]] = []

    with sync_playwright() as p:
        browser = launch_browser(p, headless=True)
        context = new_context(browser)
        page = context.new_page()
        page.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)
        page.wait_for_selector("#kw", state="attached", timeout=WAIT_TIMEOUT)

        # 1) 文本提取：inner_text 取渲染后的可见文本
        btn = page.get_by_role("button", name="百度一下")
        btn_text = btn.inner_text()
        print(f"按钮文本（inner_text）：{btn_text}")
        rows.append(["按钮文本", "get_by_role(...).inner_text()", btn_text,
                     "取渲染后的可见文本，空白会被规整"])

        # inner_text 与 text_content 对比：后者会包含隐藏节点文本
        kw = page.locator("#kw")
        inner, content = kw.inner_text(), kw.text_content()
        print(f"输入框 inner_text：{inner!r}；text_content：{content!r}")
        rows.append(["输入框文本", "inner_text() / text_content()",
                     f"{inner!r} / {content!r}",
                     "输入框无文本节点，二者均为空，值应使用 input_value()"])

        # 2) 属性提取：get_attribute 读取 placeholder 与 name
        placeholder = kw.get_attribute("placeholder")
        print(f"输入框 placeholder：{placeholder}")
        rows.append(["输入框属性", "get_attribute('placeholder')", placeholder,
                     "属性不存在时返回 None，使用前应判空"])

        name_attr = kw.get_attribute("name")
        print(f"输入框 name 属性：{name_attr}")
        rows.append(["输入框属性", "get_attribute('name')", name_attr, "取 name 属性值"])

        # 3) 批量提取：all_text_contents 取多个元素的文本列表
        nav_texts = page.locator("#s-top-left a").all_text_contents()
        print(f"导航链接数量：{len(nav_texts)}")
        print("导航文本：")
        for i in range(0, len(nav_texts), 7):
            print("  " + "、".join(nav_texts[i:i + 7]))
        preview = "、".join(nav_texts[:6]) + " …"
        rows.append(["导航文本", "locator('#s-top-left a').all_text_contents()",
                     f"共 {len(nav_texts)} 条：{preview}", "按文档顺序批量返回文本"])

        # 4) 批量提取：evaluate_all 在页面内用 JS 映射多个属性
        hrefs = page.locator("a[href]").evaluate_all("els => els.map(e => e.href)")
        print(f"链接数量（evaluate_all）：{len(hrefs)}")
        print(f"前 3 个链接：{hrefs[:3]}")
        rows.append(["链接地址",
                     "locator('a[href]').evaluate_all('els => els.map(e => e.href)')",
                     f"共 {len(hrefs)} 条，前 3 个：{hrefs[:3]}",
                     "适合一次取多个属性并自定义返回结构"])

        browser.close()

    save_csv("task2_extract.csv", ["提取项", "使用的方法", "提取结果", "说明"], rows)
    save_csv("task2_nav_links.csv", ["序号", "链接文本"],
             [[i, t] for i, t in enumerate(nav_texts, 1)])
    save_csv("task2_hrefs.csv", ["序号", "href"], [[i, h] for i, h in enumerate(hrefs, 1)])
    return (f"完成文本/属性/批量提取：按钮文本「{btn_text}」，"
            f"导航 {len(nav_texts)} 条，链接 {len(hrefs)} 条")


if __name__ == "__main__":
    run()
