# -*- coding: utf-8 -*-
"""任务3：页面交互操作练习。

使用本地表单页 form_demo.html，依次执行输入、下拉选择、复选框勾选、
悬停、点击提交，并读取每一步的页面状态与提交结果。
"""

from __future__ import annotations

from playwright.sync_api import sync_playwright

from browser_utils import banner, launch_browser, new_context, save_csv
from config import FORM_PAGE, IMAGE_DIR, NAV_TIMEOUT, WAIT_TIMEOUT


def run() -> str:
    banner("任务3  页面交互操作练习（输入 / 下拉 / 勾选 / 悬停 / 提交）")
    rows: list[list[object]] = []

    with sync_playwright() as p:
        browser = launch_browser(p, headless=True)
        context = new_context(browser, viewport={"width": 1100, "height": 760})
        page = context.new_page()
        page.goto(FORM_PAGE.as_uri(), wait_until="load", timeout=NAV_TIMEOUT)
        page.wait_for_selector("#username", timeout=WAIT_TIMEOUT)
        print(f"打开本地表单页：{page.url}")

        # 1) 输入文本
        page.locator("#username").fill("zhangsan")
        username = page.locator("#username").input_value()
        print(f"输入框值：{username}")
        rows.append(["输入", "locator('#username').fill('zhangsan')", username])

        # 2) 下拉选择：按 label 选“上海”，页面显示文本与 value 不同
        page.locator("#city").select_option(label="上海")
        city_value = page.locator("#city").input_value()
        city_label = page.locator("#city option:checked").inner_text()
        print(f"下拉选中值：{city_value}（页面显示：{city_label}）")
        rows.append(["下拉选择", "locator('#city').select_option(label='上海')", f"value={city_value}，label={city_label}"])

        # 3) 复选框勾选
        page.locator("#agreement").check()
        checked = page.locator("#agreement").is_checked()
        print(f"复选框状态：{checked}")
        rows.append(["勾选", "locator('#agreement').check()", checked])

        # 4) 悬停（触发按钮 hover 样式）后点击提交
        page.locator("#submit").hover()
        print("悬停：鼠标已移到提交按钮上")
        rows.append(["悬停", "locator('#submit').hover()", "已悬停在提交按钮"])
        page.screenshot(path=str(IMAGE_DIR / "06_task3_form_before.png"))

        page.locator("#submit").click()
        page.wait_for_selector("#result.ok", timeout=WAIT_TIMEOUT)
        result_text = page.locator("#result").inner_text()
        print(f"提交结果：{result_text}")
        rows.append(["提交", "locator('#submit').click()", result_text])

        page.screenshot(path=str(IMAGE_DIR / "07_task3_form_after.png"))
        browser.close()

    save_csv("task3_form.csv", ["步骤", "操作", "读取结果"], rows)
    return f"输入、下拉、勾选、悬停、提交全部完成；提交结果：{result_text}"


if __name__ == "__main__":
    run()
