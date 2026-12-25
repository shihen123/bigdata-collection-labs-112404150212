# -*- coding: utf-8 -*-
"""任务5  浏览器上下文隔离机制验证。

对应实验要求5：创建两个相互独立的 BrowserContext，在上下文1 中通过
document.cookie 写入 user=zhangsan，再检查上下文2 能否读到该 Cookie。
同时记录百度页面自行写入的 BIDUPSID，说明“ctx2 的 Cookie 列表不为空”
并不代表隔离失败，判断依据应是手动写入的 user Cookie 是否跨上下文泄漏。
"""

from __future__ import annotations

import csv

from playwright.sync_api import sync_playwright

from browser_utils import banner, capture_log, launch_browser
from config import BAIDU_URL, CSV_ENCODING, NAV_TIMEOUT, OUTPUT_DIR, ensure_dirs

USER_COOKIE_JS = "() => { document.cookie = 'user=zhangsan; path=/'; }"


def cookie_map(context) -> dict:
    """把上下文中的 Cookie 转成 {name: value}。"""
    return {c["name"]: c["value"] for c in context.cookies()}


def bidupsid(context) -> str:
    """取百度匿名标识 Cookie BIDUPSID 的值（可能不存在）。"""
    for c in context.cookies():
        if c["name"] == "BIDUPSID":
            return c["value"]
    return ""


def has_user_in_document(page) -> bool:
    """页面内 document.cookie 是否包含 user=zhangsan。"""
    return "user=zhangsan" in page.evaluate("document.cookie")


def check_contexts(ctx1, ctx2, page1, page1b, page2) -> tuple[bool, bool]:
    """对比两个上下文的 Cookie，打印检查结果并写入 CSV。"""
    c1, c2 = cookie_map(ctx1), cookie_map(ctx2)
    user1, user2 = "user" in c1, "user" in c2
    print("\n上下文 Cookie 检查：")
    print(f"  ctx1 是否有 user：{user1}  （值：{c1.get('user', '无')}）")
    print(f"  ctx2 是否有 user：{user2}")
    print(f"  ctx1 的 BIDUPSID：{bidupsid(ctx1)}")
    print(f"  ctx2 的 BIDUPSID：{bidupsid(ctx2)}")
    print(f"  ctx1 Cookie 数量：{len(c1)}，ctx2 Cookie 数量：{len(c2)}")
    print(f"  ctx1 / page1b document.cookie 含 user：{has_user_in_document(page1b)}")
    print(f"  ctx2 / page2  document.cookie 含 user：{has_user_in_document(page2)}")

    rows = [
        {
            "上下文": "ctx1", "页面": "page1（写入 user）",
            "Cookie数量": len(c1), "是否含user": user1, "user值": c1.get("user", ""),
            "BIDUPSID": bidupsid(ctx1), "document.cookie含user": has_user_in_document(page1),
        },
        {
            "上下文": "ctx1", "页面": "page1b（同上下文新页面）",
            "Cookie数量": len(c1), "是否含user": user1, "user值": c1.get("user", ""),
            "BIDUPSID": bidupsid(ctx1), "document.cookie含user": has_user_in_document(page1b),
        },
        {
            "上下文": "ctx2", "页面": "page2（另一上下文）",
            "Cookie数量": len(c2), "是否含user": user2, "user值": c2.get("user", ""),
            "BIDUPSID": bidupsid(ctx2), "document.cookie含user": has_user_in_document(page2),
        },
    ]
    out_csv = OUTPUT_DIR / "task5_cookies.csv"
    with open(out_csv, "w", newline="", encoding=CSV_ENCODING) as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Cookie 检查结果已保存：{out_csv.name}")
    return user1, user2


def run() -> str:
    banner("任务5  浏览器上下文隔离机制验证")

    with sync_playwright() as p:
        browser = launch_browser(p, headless=True)

        # 两个独立的上下文，相当于两个互不共享 Cookie / localStorage / 缓存的隐身会话
        ctx1 = browser.new_context()
        ctx2 = browser.new_context()

        page1 = ctx1.new_page()
        page1.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)
        page1.evaluate(USER_COOKIE_JS)
        print("ctx1 / page1 已写入 Cookie：user=zhangsan")
        print(f"ctx1 / page1 document.cookie 含 user：{has_user_in_document(page1)}")

        # 同一上下文内再开一个页面，验证 Cookie 在上下文内部共享
        page1b = ctx1.new_page()
        page1b.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)

        page2 = ctx2.new_page()
        page2.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)

        user1, user2 = check_contexts(ctx1, ctx2, page1, page1b, page2)

        print("\n隔离结论：")
        print("  1) ctx1 中手动写入的 user Cookie 在 ctx1 内部可见（page1、page1b 均可读到）；")
        print("  2) ctx2 中读不到 user Cookie，说明两个上下文之间 Cookie 互不可见；")
        print("  3) ctx2 仍带有百度自行写入的 BIDUPSID 等匿名 Cookie，且与 ctx1 的值不同，")
        print("     因此不能以“Cookie 列表是否为空”判断隔离，而应检查手动写入的 user。")

        if not (user1 and not user2):
            raise RuntimeError("上下文隔离验证失败：user Cookie 出现了跨上下文泄漏")
        if bidupsid(ctx1) == bidupsid(ctx2):
            print("  [提示] 两个上下文的 BIDUPSID 相同，请检查站点是否复用了标识。")

        ctx1.close()
        ctx2.close()
        browser.close()

    return f"ctx1 有 user={user1}，ctx2 有 user={user2}（隔离生效）"


def main() -> None:
    ensure_dirs()
    with capture_log("run_task5.txt"):
        run()


if __name__ == "__main__":
    main()
