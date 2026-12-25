# -*- coding: utf-8 -*-
"""任务3：登录操作与 Cookie 保存、复用与无 Cookie 对照。

三个阶段：
  一、登录保存：填写教学平台账号密码提交，成功后用 context.storage_state() 存盘；
  二、复用访问：新建上下文加载 state 文件，直接进入登录态；
  三、对照验证：不加载 state 访问首页，应被重定向回 /login。
"""

from __future__ import annotations

import json

from playwright.sync_api import sync_playwright

from browser_utils import banner, save_csv
from config import (
    IMAGE_DIR,
    LAB_PASS,
    LAB_USER,
    LOCALE,
    NAV_TIMEOUT,
    STATE_FILE,
    TEACHING_BASE,
    VIEWPORT,
    ensure_dirs,
)


def login_and_save() -> None:
    """阶段一：有头模式登录并保存 storage_state（不打印 Cookie 值）。"""
    print("\n【阶段一：登录并保存登录态】")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(locale=LOCALE, viewport=VIEWPORT)
        page = context.new_page()
        page.goto(f"{TEACHING_BASE}/login", wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
        print(f"登录页标题：{page.title()}；URL：{page.url}")
        page.screenshot(path=str(IMAGE_DIR / "09_task3_login_page.png"))

        page.locator("[name=username]").fill(LAB_USER)
        page.locator("[name=password]").fill(LAB_PASS)
        with page.expect_navigation(timeout=20000):
            page.locator("button[type=submit]").click()
        if page.locator("text=退出登录").count() == 0:
            raise RuntimeError("登录失败：页面未出现「退出登录」")
        print(f"登录成功：URL={page.url}；出现「退出登录」=True")
        page.screenshot(path=str(IMAGE_DIR / "10_task3_logged_home.png"))

        context.storage_state(path=str(STATE_FILE))
        state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        names = ", ".join(f"{c['name']}(domain={c['domain']})" for c in state["cookies"])
        print(f"已保存 {STATE_FILE.relative_to(STATE_FILE.parent.parent)}："
              f"包含 Cookie {len(state['cookies'])} 条 [{names}]、"
              f"localStorage 来源 {len(state.get('origins', []))} 个")
        browser.close()


def reuse_and_verify() -> tuple[bool, str]:
    """阶段二：加载 state 文件访问首页，不应再要求登录。"""
    print("\n【阶段二：复用登录态免登录访问】")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            storage_state=str(STATE_FILE), locale=LOCALE, viewport=VIEWPORT
        )
        page = context.new_page()
        page.goto(f"{TEACHING_BASE}/", wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
        logged_in = page.locator("text=退出登录").count() > 0
        welcome = page.evaluate(
            "() => (document.body.innerText.match(/欢迎用户[^\\n]*/) || [''])[0]"
        ) if logged_in else ""
        print(f"访问 {TEACHING_BASE}/ 后 URL：{page.url}")
        print(f"是否已登录（出现「退出登录」）：{logged_in}；页面提示：{welcome.strip()}")
        browser.close()
    return logged_in, page.url


def no_cookie_control() -> tuple[bool, str]:
    """阶段三：不带 Cookie 的空白上下文访问首页，应被重定向。"""
    print("\n【阶段三：无 Cookie 对照验证】")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(locale=LOCALE, viewport=VIEWPORT)
        page = context.new_page()
        page.goto(f"{TEACHING_BASE}/", wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
        logged_in = page.locator("text=退出登录").count() > 0
        print(f"访问 {TEACHING_BASE}/ 后 URL：{page.url}")
        print(f"是否登录：{logged_in}；被重定向到登录页：{'/login' in page.url}")
        browser.close()
    return logged_in, page.url


def run() -> str:
    banner("任务3  登录操作与 Cookie 保存 / 复用 / 无 Cookie 对照")
    ensure_dirs()
    login_and_save()
    reuse_ok, reuse_url = reuse_and_verify()
    control_ok, control_url = no_cookie_control()

    rows = [
        ["阶段一 登录保存", True, TEACHING_BASE + "/", "提交后出现「退出登录」，storage_state 已存盘"],
        ["阶段二 复用访问", reuse_ok, reuse_url, "加载 state 文件后直接进入首页并显示「退出登录」"],
        ["阶段三 无 Cookie 对照", control_ok, control_url, "空白上下文访问首页被重定向回 /login"],
    ]
    save_csv("task3_compare.csv", ["阶段", "是否登录", "最终URL", "判定依据"], rows)
    print(f"\n三阶段验证：登录保存=True；复用登录={reuse_ok}；无 Cookie 被重定向={'/login' in control_url}")
    return (f"登录态保存成功；复用登录={reuse_ok}；无 Cookie 访问被重定向={('/login' in control_url)}")


if __name__ == "__main__":
    run()
